"""Builds the Pages site from outputs/ plus a month x state table: docs/index.html (the 3D
marketplace game and story) and docs/evidence.html (the full chart explorer). Run after analysis.py."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import STATE_NAMES, load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main(folder):
    d = load(folder)
    ms = (d.groupby(["month", "customer_state"]).agg(o=("order_id", "size"), l=("late", "sum")).reset_index())
    keep = pd.read_csv(OUT / "late_by_month.csv")["month"].tolist()
    ms = ms[ms["month"].isin(keep)]
    lane = d[d["route"] == "SP → RJ"]
    data = {
        "summary": json.loads((OUT / "summary.json").read_text()),
        "buckets": pd.read_csv(OUT / "reviews_by_arrival.csv").round(2).to_dict("records"),
        "months": keep,
        "monthState": ms.values.tolist(),
        "states": {k: v for k, v in STATE_NAMES.items() if k in set(ms["customer_state"])},
        "stateTotals": pd.read_csv(OUT / "states.csv")[["customer_state", "orders", "late", "late_pct"]].round(2).to_dict("records"),
        "peak_target": float(pd.read_csv(OUT / "late_by_month.csv")["late_pct"].median()),
        "lane": {"orders": int(len(lane)), "late": int(lane["late"].sum())},
        "net_late_pct": 100 * float(d["late"].mean()),
        "handover": {"missed_orders": int(d["seller_missed_handover"].sum()),
                     "missed_late_pct": 100 * float(d.loc[d["seller_missed_handover"], "late"].mean()),
                     "ok_late_pct": 100 * float(d.loc[~d["seller_missed_handover"], "late"].mean())},
        "fixes": pd.read_csv(OUT / "fixes.csv").round(1).to_dict("records"),
        "stages": pd.read_csv(OUT / "stage_medians.csv").round(1).to_dict("records"),
        "repeat": pd.read_csv(OUT / "repeat_by_first_order.csv").round(2).to_dict("records"),
        "seller_sp_pct": round(100 * float((d["seller_state"] == "SP").mean()), 1),
    }
    blob = json.dumps(data, separators=(",", ":"))
    brazil = (ROOT / "src" / "brazil_outline.json").read_text()
    (ROOT / "docs").mkdir(exist_ok=True)
    for src, dst in (("game_template.html", "index.html"), ("page_template.html", "evidence.html")):
        html = (ROOT / "src" / src).read_text().replace("/*DATA*/null", blob).replace("/*BRAZIL*/null", brazil)
        (ROOT / "docs" / dst).write_text(html)
        print("wrote docs/" + dst, len(html) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data")
