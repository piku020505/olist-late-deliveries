# What late deliveries really cost a marketplace

[![What late deliveries cost a marketplace](docs/cover.png)](https://piku020505.github.io/olist-late-deliveries/)

A strategy and ops case on Olist, a Brazilian marketplace (96,470 delivered orders, 2016 to 2018). It asks three questions: how much late deliveries hurt, where they come from, and which fix to fund first.

**Short answer:** Late orders are 7% of deliveries but produce 32% of all 1 and 2 star reviews. The delay happens with the carrier, not the seller: a median of 26 days in transit for late orders against 7 for on-time ones. Most of it came in two waves, and Rio de Janeiro took the worst of both. Fund a peak-season carrier plan first, enforce seller handover deadlines alongside it, and don't pad delivery promises across the board.

[![Play](https://img.shields.io/badge/%E2%96%B6%20PLAY-Parcel_Panic-ffd23f?style=for-the-badge)](https://piku020505.github.io/olist-late-deliveries/) [![Memo](https://img.shields.io/badge/Read_the_memo-1d1530?style=for-the-badge)](memo.md) [![All cases](https://img.shields.io/badge/All_case_files-ffb300?style=for-the-badge)](https://case-files-pravin.vercel.app/)

**▶ [Play Parcel Panic](https://piku020505.github.io/olist-late-deliveries/)**: a 3D sorting hub on a map of Brazil. Watch 20 months of real orders roll out in trucks, see late ones turn into a mountain of 1★ reviews, then pull one lever and replay. Every number in it comes from the analysis in this repo. The full chart explorer is [here](https://piku020505.github.io/olist-late-deliveries/evidence.html).

[![Parcel Panic gameplay](docs/preview.gif)](https://piku020505.github.io/olist-late-deliveries/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![matplotlib](https://img.shields.io/badge/matplotlib-11557c) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![GitHub Pages](https://img.shields.io/badge/GitHub_Pages-222?logo=githubpages&logoColor=white)

![Bad reviews by arrival](charts/1-bad-reviews-by-arrival.png)

## Findings

| | |
|---|---|
| Orders that arrived after the promised date | 6,534 (6.8%) |
| 1 or 2 star review rate, late vs on time | 62% vs 9% |
| Share of all 1 and 2 star reviews that come from late orders | 32% |
| 180-day repeat rate, late first order vs on time | 2.6% vs 3.2% (not statistically clear) |
| Median carrier transit, late vs on time | 26.2 vs 6.9 days |
| Late orders where the seller missed the handover deadline | 28% |
| Share of all late orders from the São Paulo → Rio route | 17.6% |
| Rio de Janeiro late rate, orders placed in March 2018 | 34% |

![Late by month](charts/2-late-by-month.png)

## Fixes, sized on the actual orders

| Fix | Late orders avoided | Note |
|---|---|---|
| Plan carrier capacity for peak months | 2,232 (34%) | Worst three months held to the typical month's 4.4% |
| Make sellers hand over by the deadline | 1,345 (21%) | Cheap, doesn't depend on carriers |
| Fix the São Paulo → Rio lane | 599 (9%) | Mostly a peak-season problem |
| Pad promise dates on slow routes | 1,357 (21%) | Not recommended: needs 6.7 extra promised days on average |

The fixes overlap, so the numbers shouldn't be added up. The memo explains each assumption.

![Fix options](charts/3-fixes.png)

## How it's built

| Path | What it does |
|---|---|
| `src/analysis.py` | Joins orders, items, sellers, customers and reviews. Defines "late". Measures the review and repeat effects, splits delivery time into stages, finds where lateness comes from and sizes the fixes |
| `src/charts.py` | The three charts above |
| `src/build_page.py`, `src/game_template.html`, `src/page_template.html` | The interactive page in `docs/` |
| `outputs/` | Every table the memo quotes, as CSV |

```bash
pip install -r requirements.txt
# download the Olist CSVs from Kaggle (olistbr/brazilian-ecommerce) into data/
python src/analysis.py data/
python src/charts.py
python src/build_page.py data/
```

## Limits

- Orders that never arrived (about 3%) are left out.
- The data shows when the waves happened but not why. That needs carrier-side data.
- There's no checkout data, so the conversion cost of longer promise dates can't be measured.

## What I'd do next

1. **Get carrier-side data.** The data shows when the two waves happened but not why. Pickup scans and hub dwell times would show whether it was capacity, a single carrier or a specific hub.
2. **Build the early warning.** A weekly late rate by destination state, backtested on the 2018 wave, to see how many weeks earlier Rio would have been flagged.
3. **Test a proactive "running late" message.** Send it when an order passes its promise date, hold out a control group, and compare the 1 and 2 star review rate.
4. **Measure the cost of longer promises.** With checkout data, I'd check how much conversion drops when the promised date moves out, before anyone pads delivery estimates.

## Other cases in this series

All four, played as games: **[Case Files](https://case-files-pravin.vercel.app/)**

- [Where to open one delivery kitchen in Bangalore](https://github.com/piku020505/bangalore-kitchen-gap) (Founder's office)
- [Turning early grocery orders into a weekly habit](https://github.com/piku020505/instacart-habits) (Growth & CRM)
- [From app reviews to a roadmap: NoiseFit](https://github.com/piku020505/noisefit-review-roadmap) (Product)
