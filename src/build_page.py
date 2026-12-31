"""Builds the GitHub Pages site from outputs/: docs/index.html (the case page),
docs/evidence.html (the full chart explorer) and docs/game.html (the older 3D version). Run after analysis.py and reviews.py."""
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
        "cells": z[["catchment", "cuisine", "outlets", "rated", "good", "votes", "median_cost",
                    "votes_per_good_option"]].round(1).to_dict("records"),
        "themes": t.to_dict("records"),
    }
    blob = json.dumps(data, separators=(",", ":"))
    (ROOT / "docs").mkdir(exist_ok=True)
    for src, dst in (("site_template.html", "index.html"), ("game_template.html", "game.html"),
                     ("page_template.html", "evidence.html")):
        html = (ROOT / "src" / src).read_text().replace("/*DATA*/null", blob)
        (ROOT / "docs" / dst).write_text(html)
        print("wrote docs/" + dst, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
