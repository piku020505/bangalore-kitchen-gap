"""Where should a new delivery-only kitchen open in Bangalore, and what should it sell?

Reads the Zomato Bangalore listings (Kaggle: absin7/zomato-bangalore-dataset),
and writes every table the memo and the explorer use into outputs/.

Run:  python src/analysis.py data/zomato.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
GOOD = 4.0          # a rating of 4.0 or more counts as a "good option"
TOP_CUISINES = 30   # cuisines with enough outlets to compare
CHAIN_MIN = 3       # a name with this many outlets or more is treated as a chain
BANDS = [0, 299, 499, 799, 100_000]
BAND_LABELS = ["under 300", "300-499", "500-799", "800+"]
OVERLAP = 0.6       # zones sharing this much of their delivery list are one catchment
# Shortlist rule for "people want it, few do it well":
MIN_UPLIFT = 40     # % more ratings than comparable outlets, with AND without chains
MAX_P = 0.05        # in both models
MAX_GOOD_SHARE = 30 # % of outlets rated 4.0+
MIN_OUTLETS = 10    # a catchment cell needs this many outlets to be ranked
CATCHMENT_NAMES = {
    frozenset({"Brigade Road", "Church Street", "Lavelle Road", "MG Road", "Residency Road"}): "Central (MG Road area)",
    frozenset({"Koramangala 4th Block", "Koramangala 5th Block",
               "Koramangala 6th Block", "Koramangala 7th Block"}): "Koramangala",
    frozenset({"Bellandur", "Sarjapur Road"}): "Bellandur + Sarjapur Road",
    frozenset({"Kalyan Nagar", "Kammanahalli"}): "Kalyan Nagar + Kammanahalli",
    frozenset({"Indiranagar", "Old Airport Road"}): "Indiranagar + Old Airport Road",
}


def slug(c):
    return "c_" + "".join(ch if ch.isalnum() else "_" for ch in c)


def load(path):
    cols = ["name", "address", "online_order", "rate", "votes", "location",
            "rest_type", "cuisines", "approx_cost(for two people)",
            "listed_in(type)", "listed_in(city)"]
    df = pd.read_csv(path, usecols=cols)
    df["rating"] = pd.to_numeric(df["rate"].astype(str).str.replace("/5", "").str.strip(),
                                 errors="coerce")
    df["cost"] = pd.to_numeric(df["approx_cost(for two people)"].astype(str)
                               .str.replace(",", ""), errors="coerce")
    df["cuisine_list"] = (df["cuisines"].fillna("").str.split(",")
                          .apply(lambda l: [x.strip() for x in l if x.strip()]))
    df["band"] = pd.cut(df["cost"], BANDS, labels=BAND_LABELS)
    fmt = df["rest_type"].fillna("Other").str.split(",").str[0].str.strip()
    df["format"] = fmt
    return df


def delivery_tables(df):
    """Two views of the same data.

    zone_rows: one row per restaurant per delivery zone it shows up in
               (Zomato's 'Delivery' tab for each of the 30 listing areas).
    outlets:   one row per restaurant (name + address) that appears in any
               delivery tab. This is what the demand model uses.
    """
    d = df[df["listed_in(type)"] == "Delivery"].copy()
    d["zone"] = d["listed_in(city)"]
    zone_rows = d.drop_duplicates(["name", "address", "zone"])
    keys = zone_rows[["name", "address"]].drop_duplicates()
    outlets = (df.drop_duplicates(["name", "address"])
               .merge(keys, on=["name", "address"]))
    common = outlets["format"].value_counts().head(8).index
    outlets["format_grp"] = outlets["format"].where(outlets["format"].isin(common), "Other")
    zone_rows = zone_rows.merge(outlets[["name", "address", "format_grp"]],
                                on=["name", "address"], how="left")
    return zone_rows, outlets


def cuisine_model(outlets, cuisines, exclude_chains=False):
    """log(votes+1) ~ neighbourhood + price band + format + one flag per cuisine.

    The cuisine coefficient answers: compared with outlets in the same
    neighbourhood, price band and format, how many more ratings do outlets
    that serve this cuisine collect? Ratings are used as the demand signal
    because Zomato has no public order counts.
    """
    u = outlets.dropna(subset=["band"]).copy()
    if exclude_chains:
        counts = u["name"].value_counts()
        u = u[u["name"].map(counts) < CHAIN_MIN]
    for c in cuisines:
        u[slug(c)] = u["cuisine_list"].apply(lambda l, c=c: c in l).astype(int)
    u["log_votes"] = np.log1p(u["votes"])
    flags = [slug(c) for c in cuisines]
    formula = "log_votes ~ C(location) + C(band) + C(format_grp) + " + " + ".join(flags)
    m = smf.ols(formula, data=u).fit(cov_type="HC1")
    ci = m.conf_int()
    rows = []
    for c, f in zip(cuisines, flags):
        sub = u[u[f] == 1]
        rated = sub["rating"].notna().sum()
        rows.append({
            "cuisine": c,
            "outlets": int(len(sub)),
            "demand_uplift_pct": (np.exp(m.params[f]) - 1) * 100,
            "uplift_low_pct": (np.exp(ci.loc[f, 0]) - 1) * 100,
            "uplift_high_pct": (np.exp(ci.loc[f, 1]) - 1) * 100,
            "p_value": m.pvalues[f],
            "rated_outlets": int(rated),
            "good_outlets": int((sub["rating"] >= GOOD).sum()),
            "good_share_pct": 100 * (sub["rating"] >= GOOD).sum() / rated if rated else np.nan,
            "median_cost_for_two": sub["cost"].median(),
        })
    return pd.DataFrame(rows), m, len(u)


def catchments(zone_rows):
    """Zomato's 30 listing areas overlap a lot (82% of the outlets that deliver
    to Kalyan Nagar also deliver to Kammanahalli). Areas whose delivery lists
    overlap by OVERLAP or more (Jaccard) are merged so nothing is counted twice."""
    sets = {z: set(map(tuple, g[["name", "address"]].values))
            for z, g in zone_rows.groupby("zone")}
    zones = sorted(sets)
    parent = {z: z for z in zones}

    def find(z):
        while parent[z] != z:
            z = parent[z]
        return z
    pairs = []
    for i, a in enumerate(zones):
        for b in zones[i + 1:]:
            j = len(sets[a] & sets[b]) / len(sets[a] | sets[b])
            pairs.append({"zone_a": a, "zone_b": b, "overlap": j})
            if j >= OVERLAP:
                parent[find(a)] = find(b)
    groups = {}
    for z in zones:
        groups.setdefault(find(z), []).append(z)
    mapping = {}
    for members in groups.values():
        name = CATCHMENT_NAMES.get(frozenset(members), " + ".join(sorted(members)))
        for z in members:
            mapping[z] = name
    return mapping, pd.DataFrame(pairs)


def zone_table(zone_rows, cuisines):
    """Per delivery zone and cuisine: how many outlets deliver there, how many
    are rated 4.0+, and how many ratings those outlets have collected."""
    zone_rows = zone_rows.drop_duplicates(["name", "address", "zone"])
    e = zone_rows.explode("cuisine_list").rename(columns={"cuisine_list": "cuisine"})
    e = e[e["cuisine"].isin(cuisines)]
    g = (e.groupby(["zone", "cuisine"])
         .agg(outlets=("name", "size"),
              rated=("rating", "count"),
              good=("rating", lambda s: int((s >= GOOD).sum())),
              votes=("votes", "sum"),
              median_cost=("cost", "median"))
         .reset_index())
    tot = zone_rows.groupby("zone").agg(zone_outlets=("name", "size"),
                                        zone_votes=("votes", "sum")).reset_index()
    g = g.merge(tot, on="zone")
    g["good_share_pct"] = 100 * g["good"] / g["rated"].where(g["rated"] > 0)
    # Ratings collected per good option: high means plenty of people order
    # this cuisine here, but few of the places they can order from are good.
    g["votes_per_good_option"] = g["votes"] / (g["good"] + 1)
    g["share_of_zone_votes_pct"] = 100 * g["votes"] / g["zone_votes"]
    return g


def format_check(outlets):
    """Do delivery-only outlets hold up against quick-service places?"""
    u = outlets.copy()
    u["kind"] = np.select(
        [u["rest_type"].isin(["Delivery", "Takeaway, Delivery"]),
         u["rest_type"] == "Quick Bites",
         u["rest_type"] == "Casual Dining"],
        ["Delivery-only", "Quick Bites", "Casual Dining"], "Other")
    u = u[u["kind"] != "Other"]
    out = (u.groupby("kind")
           .agg(outlets=("name", "size"),
                median_votes=("votes", "median"),
                median_rating=("rating", "median"),
                new_listings=("rate", lambda s: int((s.astype(str).str.strip() == "NEW").sum())),
                median_cost_for_two=("cost", "median"))
           .reset_index())
    rated = u[u["rating"].notna()]
    good = rated.groupby("kind")["rating"].apply(lambda s: 100 * (s >= GOOD).mean())
    out["good_share_pct"] = out["kind"].map(good)
    return out


def main(path):
    OUT.mkdir(exist_ok=True)
    df = load(path)
    zone_rows, outlets = delivery_tables(df)
    cuisines = (outlets.explode("cuisine_list")["cuisine_list"]
                .value_counts().head(TOP_CUISINES).index.tolist())

    model, fit, n_model = cuisine_model(outlets, cuisines)
    model_nc, _, n_nc = cuisine_model(outlets, cuisines, exclude_chains=True)
    model = model.merge(model_nc[["cuisine", "demand_uplift_pct", "p_value"]]
                        .rename(columns={"demand_uplift_pct": "uplift_no_chains_pct",
                                         "p_value": "p_no_chains"}), on="cuisine")
    model = model.sort_values("demand_uplift_pct", ascending=False)
    model.to_csv(OUT / "cuisine_demand_vs_quality.csv", index=False, float_format="%.3f")

    mapping, overlap = catchments(zone_rows)
    overlap.to_csv(OUT / "zone_overlap.csv", index=False, float_format="%.3f")
    catch = zone_rows.assign(zone=zone_rows["zone"].map(mapping))
    zones = zone_table(catch, cuisines)
    zones = zones.rename(columns={"zone": "catchment", "zone_outlets": "catchment_outlets",
                                  "zone_votes": "catchment_votes",
                                  "share_of_zone_votes_pct": "share_of_catchment_votes_pct"})
    zones.to_csv(OUT / "catchment_cuisine_gaps.csv", index=False, float_format="%.3f")
    pd.Series(mapping, name="catchment").rename_axis("zomato_area").to_csv(OUT / "catchments.csv")

    gap = model[(model["demand_uplift_pct"] >= MIN_UPLIFT) & (model["uplift_no_chains_pct"] >= MIN_UPLIFT)
                & (model["p_value"] < MAX_P) & (model["p_no_chains"] < MAX_P)
                & (model["good_share_pct"] < MAX_GOOD_SHARE)]["cuisine"].tolist()
    cells = zones[zones["cuisine"].isin(gap) & (zones["outlets"] >= MIN_OUTLETS)]
    cells = cells.sort_values("votes_per_good_option", ascending=False)
    cells.to_csv(OUT / "shortlist_cells.csv", index=False, float_format="%.3f")

    fmt = format_check(outlets)
    fmt.to_csv(OUT / "delivery_only_check.csv", index=False, float_format="%.3f")

    rated = outlets["rating"].notna()
    summary = {
        "rows_in_file": int(len(df)),
        "unique_restaurants": int(df.drop_duplicates(["name", "address"]).shape[0]),
        "delivery_outlets": int(len(outlets)),
        "delivery_zones": int(zone_rows["zone"].nunique()),
        "zone_listings": int(len(zone_rows)),
        "outlets_in_model": int(n_model),
        "outlets_in_model_no_chains": int(n_nc),
        "model_r2": round(fit.rsquared, 3),
        "city_good_share_pct": round(100 * (outlets.loc[rated, "rating"] >= GOOD).mean(), 1),
        "good_threshold": GOOD,
        "catchments": int(len(set(mapping.values()))),
        "gap_cuisines": gap,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    pd.set_option("display.width", 200)
    print(model.round(1).to_string(index=False))
    print(fmt.round(1).to_string(index=False))
    print(cells.head(15).round(1).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "zomato.csv")
