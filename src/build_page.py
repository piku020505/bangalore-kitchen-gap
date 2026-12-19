"""Builds docs/index.html (the GitHub Pages explorer) from outputs/. Run after analysis.py and reviews.py."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    m = pd.read_csv(OUT / "cuisine_demand_vs_quality.csv")
    z = pd.read_csv(OUT / "catchment_cuisine_gaps.csv")
    t = pd.read_csv(OUT / "complaint_themes.csv")
    s = json.loads((OUT / "summary.json").read_text())
    data = {
        "summary": s,
        "cuisines": m.round(2).to_dict("records"),
        "cells": z[["catchment", "cuisine", "outlets", "good", "votes", "median_cost",
                    "votes_per_good_option"]].round(1).to_dict("records"),
        "themes": t.to_dict("records"),
    }
    html = (ROOT / "src" / "page_template.html").read_text()
    html = html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(html)
    print("wrote docs/index.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
