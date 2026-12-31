"""Builds docs/index.html (the case page) from outputs/. Doesn't need the raw data."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def rows(name, digits):
    return pd.read_csv(OUT / name).round(digits).to_dict("records")


data = {
    "summary": json.loads((OUT / "summary.json").read_text()),
    "buckets": rows("reviews_by_arrival.csv", 2),
    "months": rows("late_by_month.csv", 2),
    "stages": rows("stage_medians.csv", 1),
    "fixes": rows("fixes.csv", 1),
}
html = (ROOT / "src" / "site_template.html").read_text()
(ROOT / "docs" / "index.html").write_text(html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))))
print("wrote docs/index.html")
