"""What late deliveries cost a marketplace, where they come from, and which fix to fund first.

Data: Olist Brazilian e-commerce public dataset (about 99k orders, Sep 2016 - Oct 2018).
Run:  python src/analysis.py data/
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
MIN_ROUTE_ORDERS = 300
REPEAT_WINDOW = 180  # days to watch for a second order
DELIVERY_WORDS = r"(?:entreg|atras|prazo|chegou|chegar|receb|correio|demor|transportadora)"
STATE_NAMES = {"AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
               "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
               "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará",
               "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro",
               "RN": "Rio Grande do Norte", "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul",
               "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins"}


def load(folder):
    f = Path(folder)
    dates = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
             "order_delivered_customer_date", "order_estimated_delivery_date"]
    orders = pd.read_csv(f / "olist_orders_dataset.csv", parse_dates=dates)
    customers = pd.read_csv(f / "olist_customers_dataset.csv")
    reviews = pd.read_csv(f / "olist_order_reviews_dataset.csv")
    items = pd.read_csv(f / "olist_order_items_dataset.csv", parse_dates=["shipping_limit_date"])
    sellers = pd.read_csv(f / "olist_sellers_dataset.csv")

    d = orders[(orders["order_status"] == "delivered") & orders["order_delivered_customer_date"].notna()].copy()
    # Late = arrived on a later calendar day than the date promised at checkout.
    d["days_vs_promise"] = (d["order_delivered_customer_date"].dt.normalize()
                            - d["order_estimated_delivery_date"]).dt.days
    d["late"] = d["days_vs_promise"] > 0
    # One review per order: keep the latest answer.
    rv = (reviews.sort_values("review_answer_timestamp")
          .drop_duplicates("order_id", keep="last")[["order_id", "review_score", "review_comment_message"]])
    d = d.merge(rv, on="order_id", how="left")
    d = d.merge(customers[["customer_id", "customer_unique_id", "customer_state"]], on="customer_id")
    per_order = (items.groupby("order_id")
                 .agg(shipping_limit=("shipping_limit_date", "max"), seller_id=("seller_id", "first"),
                      sellers=("seller_id", "nunique"), item_value=("price", "sum"),
                      freight=("freight_value", "sum")).reset_index())
    d = d.merge(per_order, on="order_id", how="left")
    d = d.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")
    d["seller_missed_handover"] = d["order_delivered_carrier_date"] > d["shipping_limit"]
    day = 86400
    d["handling_days"] = (d["order_delivered_carrier_date"] - d["order_approved_at"]).dt.total_seconds() / day
    d["transit_days"] = (d["order_delivered_customer_date"] - d["order_delivered_carrier_date"]).dt.total_seconds() / day
    d["promised_days"] = (d["order_estimated_delivery_date"] - d["order_purchase_timestamp"]).dt.total_seconds() / day
    d["actual_days"] = (d["order_delivered_customer_date"] - d["order_purchase_timestamp"]).dt.total_seconds() / day
    d["month"] = d["order_purchase_timestamp"].dt.to_period("M").astype(str)
    d["route"] = d["seller_state"] + " → " + d["customer_state"]
    d["bad_review"] = d["review_score"] <= 2
    return d


def prop_ci(k, n, z=1.96):
    p = k / n
    se = np.sqrt(p * (1 - p) / n)
    return p, p - z * se, p + z * se


def reviews_cost(d):
    rated = d[d["review_score"].notna()]
    buckets = pd.cut(rated["days_vs_promise"], [-1000, -15, -8, -1, 0, 3, 7, 14, 1000],
                     labels=["15+ days early", "8-14 days early", "1-7 days early", "On the day",
                             "1-3 days late", "4-7 days late", "8-14 days late", "15+ days late"])
    by_bucket = (rated.groupby(buckets, observed=True)
                 .agg(orders=("order_id", "size"), avg_score=("review_score", "mean"),
                      bad_review_pct=("bad_review", lambda s: 100 * s.mean()))
                 .reset_index().rename(columns={"days_vs_promise": "arrival"}))
    bad = rated[rated["bad_review"]]
    neg_text = bad["review_comment_message"].dropna().str.lower()
    mentions = neg_text.str.contains(DELIVERY_WORDS, regex=True)
    late_g = rated.groupby("late")
    return by_bucket, {
        "late_avg_score": late_g["review_score"].mean()[True],
        "ontime_avg_score": late_g["review_score"].mean()[False],
        "late_bad_pct": 100 * late_g["bad_review"].mean()[True],
        "ontime_bad_pct": 100 * late_g["bad_review"].mean()[False],
        "bad_reviews": int(len(bad)),
        "bad_reviews_from_late_pct": 100 * bad["late"].mean(),
        "bad_reviews_with_text": int(len(neg_text)),
        "bad_text_mentions_delivery_pct": 100 * mentions.mean(),
    }


def repeat_cost(d):
    """Does a late first order make a customer less likely to order again?"""
    d = d.sort_values("order_purchase_timestamp")
    g = d.groupby("customer_unique_id")["order_purchase_timestamp"]
    first = d.groupby("customer_unique_id").head(1).copy()
    second = g.apply(lambda s: s.iloc[1] if len(s) > 1 else pd.NaT)
    first["second_order"] = first["customer_unique_id"].map(second)
    cutoff = d["order_purchase_timestamp"].max() - pd.Timedelta(days=REPEAT_WINDOW)
    f = first[first["order_purchase_timestamp"] <= cutoff].copy()
    f["repeat"] = (f["second_order"] - f["order_purchase_timestamp"]).dt.days <= REPEAT_WINDOW
    rows = []
    for late, s in f.groupby("late"):
        p, lo, hi = prop_ci(s["repeat"].sum(), len(s))
        rows.append({"first_order": "Late" if late else "On time", "customers": len(s),
                     "repeat_pct": 100 * p, "low_pct": 100 * lo, "high_pct": 100 * hi})
    a, b = f[f["late"]]["repeat"], f[~f["late"]]["repeat"]
    diff = a.mean() - b.mean()
    se = np.sqrt(a.mean() * (1 - a.mean()) / len(a) + b.mean() * (1 - b.mean()) / len(b))
    return pd.DataFrame(rows), {"repeat_diff_pp": 100 * diff, "repeat_diff_low_pp": 100 * (diff - 1.96 * se),
                                "repeat_diff_high_pp": 100 * (diff + 1.96 * se)}


def where_late_comes_from(d):
    late = d[d["late"]]
    stages = (d.groupby("late")[["handling_days", "transit_days", "promised_days", "actual_days"]]
              .median().reset_index())
    stages["late"] = stages["late"].map({True: "Late orders", False: "On-time orders"})
    handover = (d.groupby("seller_missed_handover")
                .agg(orders=("order_id", "size"), late_pct=("late", lambda s: 100 * s.mean()))
                .reset_index())
    months = (d.groupby("month").agg(orders=("order_id", "size"), late=("late", "sum")).reset_index())
    months["late_pct"] = 100 * months["late"] / months["orders"]
    months = months[months["orders"] >= 500]
    rj = d.assign(dest=np.where(d["customer_state"] == "RJ", "rio", "rest"))
    split = rj.groupby(["month", "dest"])["late"].mean().unstack() * 100
    months = months.merge(split.rename(columns={"rio": "late_pct_rio", "rest": "late_pct_rest"}),
                          left_on="month", right_index=True)
    routes = (d.dropna(subset=["route"]).groupby(["route", "seller_state", "customer_state"])
              .agg(orders=("order_id", "size"), late=("late", "sum"),
                   bad_reviews=("bad_review", "sum"),
                   median_promised=("promised_days", "median"),
                   median_actual=("actual_days", "median")).reset_index())
    routes["late_pct"] = 100 * routes["late"] / routes["orders"]
    routes["share_of_all_late_pct"] = 100 * routes["late"] / len(late)
    states = (d.groupby("customer_state")
              .agg(orders=("order_id", "size"), late=("late", "sum")).reset_index())
    states["late_pct"] = 100 * states["late"] / states["orders"]
    states["share_of_all_late_pct"] = 100 * states["late"] / len(late)
    states["state_name"] = states["customer_state"].map(STATE_NAMES)
    sellers = (d.groupby("seller_id").agg(orders=("order_id", "size"), late=("late", "sum")).reset_index()
               .sort_values("late", ascending=False))
    sellers["cum_share_of_late_pct"] = 100 * sellers["late"].cumsum() / sellers["late"].sum()
    sellers["late_pct"] = 100 * sellers["late"] / sellers["orders"]
    info = {
        "late_orders_with_missed_handover_pct": 100 * late["seller_missed_handover"].mean(),
        "sellers_total": int(len(sellers)),
        "sellers_for_half_of_late": int((sellers["cum_share_of_late_pct"] < 50).sum() + 1),
    }
    return stages, handover, months, routes, states, sellers, info


def fixes(d, months, routes):
    """Size three fixes on the historical orders.

    'Bad reviews avoided' assumes an order that stops being late gets reviewed
    like an on-time order. That's an upper bound: some of those customers would
    still be unhappy for other reasons.
    """
    rated = d[d["review_score"].notna()]
    gap = rated[rated["late"]]["bad_review"].mean() - rated[~rated["late"]]["bad_review"].mean()
    out = []

    # 1. Sellers hand over on time. Orders with a missed handover are late far more often;
    #    if they were late at the rate of on-time handovers, this many fewer late orders.
    mh = d[d["seller_missed_handover"]]
    ok_rate = d[~d["seller_missed_handover"]]["late"].mean()
    avoided = mh["late"].sum() - ok_rate * len(mh)
    out.append({"fix": "Make sellers hand over by the deadline",
                "what_changes": f"{len(mh):,} orders were handed to the carrier after the seller's deadline; "
                                f"{100 * mh['late'].mean():.0f}% of them arrived late vs {100 * ok_rate:.0f}% otherwise",
                "late_orders_avoided": avoided})

    # 2. The São Paulo -> Rio lane. If it ran at the network late rate, this many fewer late orders.
    net = d["late"].mean()
    lane = d[d["route"] == "SP → RJ"]
    out.append({"fix": "Fix the São Paulo → Rio lane",
                "what_changes": f"{len(lane):,} orders, {100 * lane['late'].mean():.1f}% late; brought down to the "
                                f"network rate of {100 * net:.1f}%",
                "late_orders_avoided": lane["late"].sum() - net * len(lane)})

    # 2b. The obvious alternative: pad promise dates on every route that runs above the network
    #     late rate, just enough to reach it. Kept to show its cost in extra promised days.
    big = routes[(routes["orders"] >= MIN_ROUTE_ORDERS) & (routes["late_pct"] > 100 * net)]
    avoided2, extra_days = 0.0, []
    for _, r in big.iterrows():
        sub = d[d["route"] == r["route"]]
        for k in range(1, 31):
            if (sub["days_vs_promise"] - k > 0).mean() <= net:
                break
        avoided2 += sub["late"].sum() - (sub["days_vs_promise"] - k > 0).sum()
        extra_days.append({"route": r["route"], "orders": int(r["orders"]), "late_pct": r["late_pct"],
                           "extra_days_needed": k, "median_promised": r["median_promised"]})
    extra = pd.DataFrame(extra_days)
    wavg = (extra["extra_days_needed"] * extra["orders"]).sum() / extra["orders"].sum()
    out.append({"fix": "Pad promise dates on slow routes (not recommended)",
                "what_changes": f"{len(big)} routes with {int(big['orders'].sum()):,} orders; needs "
                                f"{wavg:.1f} extra promised days on average, {int(extra.set_index('route').loc['SP → RJ', 'extra_days_needed'])} on São Paulo → Rio",
                "late_orders_avoided": avoided2})

    # 3. Peak months: bring the three worst months down to the median month's late rate.
    med = months["late_pct"].median() / 100
    worst = months.sort_values("late_pct", ascending=False).head(3)
    avoided3 = (worst["late"] - med * worst["orders"]).sum()
    out.append({"fix": "Plan carrier capacity for peak months",
                "what_changes": "The three worst months (" + ", ".join(worst["month"]) +
                                f") brought down to the typical month's late rate of {100 * med:.1f}%",
                "late_orders_avoided": avoided3})

    f = pd.DataFrame(out)
    f["share_of_late_pct"] = 100 * f["late_orders_avoided"] / d["late"].sum()
    f["bad_reviews_avoided_up_to"] = f["late_orders_avoided"] * gap
    return f, extra


def main(folder):
    OUT.mkdir(exist_ok=True)
    d = load(folder)
    by_bucket, rev = reviews_cost(d)
    rep, rep_info = repeat_cost(d)
    stages, handover, months, routes, states, sellers, src = where_late_comes_from(d)
    fx, route_pad = fixes(d, months, routes)

    by_bucket.to_csv(OUT / "reviews_by_arrival.csv", index=False, float_format="%.3f")
    rep.to_csv(OUT / "repeat_by_first_order.csv", index=False, float_format="%.3f")
    stages.to_csv(OUT / "stage_medians.csv", index=False, float_format="%.2f")
    handover.to_csv(OUT / "handover.csv", index=False, float_format="%.3f")
    months.to_csv(OUT / "late_by_month.csv", index=False, float_format="%.3f")
    routes.sort_values("late", ascending=False).to_csv(OUT / "routes.csv", index=False, float_format="%.3f")
    states.sort_values("late", ascending=False).to_csv(OUT / "states.csv", index=False, float_format="%.3f")
    sellers.to_csv(OUT / "sellers.csv", index=False, float_format="%.3f")
    fx.to_csv(OUT / "fixes.csv", index=False, float_format="%.1f")
    route_pad.to_csv(OUT / "route_padding.csv", index=False, float_format="%.2f")

    summary = {
        "delivered_orders": int(len(d)),
        "first_purchase": str(d["order_purchase_timestamp"].min().date()),
        "last_purchase": str(d["order_purchase_timestamp"].max().date()),
        "late_orders": int(d["late"].sum()),
        "late_pct": 100 * d["late"].mean(),
        "late_item_value_brl": float(d.loc[d["late"], "item_value"].sum()),
        "median_promised_days": float(d["promised_days"].median()),
        "median_actual_days": float(d["actual_days"].median()),
        **rev, **rep_info, **src,
    }
    summary = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in summary.items()}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    pd.set_option("display.width", 220)
    print(json.dumps(summary, indent=2))
    for t in [by_bucket, rep, stages, handover, fx, route_pad]:
        print(t.round(2).to_string(index=False))
    print(states.sort_values("late", ascending=False).head(8).round(1).to_string(index=False))
    print(routes.sort_values("late", ascending=False).head(10).round(1).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data")
