"""What do unhappy customers of Kerala and roll outlets complain about?

Reads the review text that ships with the Zomato file, keeps reviews rated
2.5 or below, and tags each one with simple keyword themes. A review can
carry several themes. Run: python src/reviews.py data/zomato.csv
"""
import ast
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "Taste / bland / stale": r"\b(?:taste|tasteless|bland|stale|not fresh|flavou?r|salty|spoilt|spoiled|smell)",
    "Portion / quantity": r"\b(?:quantity|portion|small|less amount|very less|tiny)\b",
    "Price / value": r"\b(?:price|pricey|expensive|overpriced|over priced|value for money|costly|worth)\b",
    "Late or cold delivery": r"\b(?:late|delay|delayed|cold|took .{0,15}(?:hour|min)|waited|waiting)\b",
    "Wrong or missing items": r"\b(?:wrong|missing|instead of|didn.?t receive|not received|forgot)\b",
    "Hygiene": r"\b(?:hygien|dirty|hair|insect|cockroach|fly|flies|unclean|sick|stomach)",
    "Staff / service": r"\b(?:rude|staff|service|waiter|attitude|manager)\b",
    "Oily / greasy": r"\b(?:oily|oil|greasy)\b",
}


def parse(cell):
    try:
        out = ast.literal_eval(cell)
    except (ValueError, SyntaxError):
        return []
    rows = []
    for rating, text in out:
        m = re.search(r"([\d.]+)", str(rating))
        if m:
            rows.append((float(m.group(1)), re.sub(r"^RATED\s*", "", str(text)).strip()))
    return rows


def main(path):
    df = pd.read_csv(path, usecols=["name", "address", "cuisines", "reviews_list"])
    out = []
    for cuisine in ["Kerala", "Rolls"]:
        sub = df[df["cuisines"].fillna("").str.contains(rf"\b{cuisine}\b")]
        reviews = [(n, a, r, t) for n, a, cell in sub[["name", "address", "reviews_list"]].values
                   for r, t in parse(cell)]
        rv = pd.DataFrame(reviews, columns=["name", "address", "rating", "text"]).drop_duplicates(["name", "text"])
        neg = rv[rv["rating"] <= 2.5]
        low = neg["text"].str.lower()
        for theme, pat in THEMES.items():
            hits = low.str.contains(pat, regex=True)
            out.append({"cuisine": cuisine, "theme": theme, "negative_reviews": len(neg),
                        "mentions": int(hits.sum()), "share_pct": round(100 * hits.mean(), 1),
                        "all_reviews": len(rv), "restaurants": rv["name"].nunique()})
    res = pd.DataFrame(out).sort_values(["cuisine", "share_pct"], ascending=[True, False])
    res.to_csv(ROOT / "outputs" / "complaint_themes.csv", index=False)
    print(res.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "zomato.csv")
