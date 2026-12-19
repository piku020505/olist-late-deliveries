# Memo: what late deliveries cost Olist, and what to fix first

**To:** COO / founder's office
**Question:** How much are late deliveries hurting the marketplace, where do they come from, and which fix should we fund first?
**Data:** Olist's public dataset of Brazilian marketplace orders, 96,470 of them delivered between Sep 2016 and Aug 2018, with the delivery timestamps, the date promised at checkout, the seller, the customer's state and the review the customer left.

## The short version

1. **Late orders are 7% of deliveries but drive a third of all bad reviews.** 6,534 orders arrived after the promised date. 62% of them got a 1 or 2 star review, against 9% of orders that arrived on time. Late orders account for 32% of all 1 and 2 star reviews on the platform.
2. **The damage shows up in reviews, not in repeat buying.** 2.6% of customers whose first order was late came back within 180 days, against 3.2% of those whose first order was on time. That gap is small and not statistically clear (95% range −1.0 to 0.0 points). Repeat buying on Olist is low across the board, so the reviews future buyers read are where lateness really costs.
3. **This is a peak-season carrier problem, not a seller problem.** Late orders spend a median of 26 days in transit, against 7 days for on-time ones. Seller handling time barely differs (3.1 days against 1.8). Most of the lateness came in two waves, Nov 2017 to Jan 2018 and Feb to Mar 2018, and Rio de Janeiro was hit hardest: 34% of Rio orders placed in March 2018 arrived late.

**Recommendation: fund a peak-season carrier plan first, starting with the São Paulo → Rio lane, and enforce seller handover deadlines alongside it.** Don't pad delivery promises across the board.

![Bad reviews by arrival](charts/1-bad-reviews-by-arrival.png)

## Where the lateness comes from

| | On-time orders | Late orders |
|---|---|---|
| Seller handling (approved → handed to carrier), median | 1.8 days | 3.1 days |
| Carrier transit (handed over → delivered), median | 6.9 days | 26.2 days |
| Promised at checkout, median | 23.3 days | 22.5 days |

- **Transit is the big gap.** The promise is about the same for both groups, so late orders weren't over-promised. They got stuck with the carrier.
- **Sellers matter, but less.** 8,711 orders were handed to the carrier after the seller's shipping deadline, and 21% of those arrived late, against 5% of the rest. They still make up only 28% of all late orders.
- **It isn't a few bad sellers.** The 98 sellers behind half of all late orders also handle 42% of all orders, so late orders roughly follow volume.
- **One lane stands out.** São Paulo → Rio de Janeiro carries 8,158 orders, and 14.1% of them were late. That one route accounts for 17.6% of all late orders. Outside the two waves, Rio runs at about the same late rate as everywhere else.

![Late by month](charts/2-late-by-month.png)

## Fix options, sized on the actual orders

Each fix is sized on its own as the number of late orders that would not have been late. The fixes overlap (a peak-month order to Rio with a late handover counts in three of them), so don't add them up. For bad reviews avoided, I assume an order that stops being late gets reviewed like an on-time one. That makes those numbers an upper bound.

| Fix | What it assumes | Late orders avoided | Bad reviews avoided, up to |
|---|---|---|---|
| **Plan carrier capacity for peak months** | The three worst months (Mar 2018, Feb 2018, Nov 2017) run at the typical month's late rate of 4.4% | 2,232 (34%) | 1,186 |
| **Make sellers hand over by the deadline** | Orders with a missed handover are late at the same rate as the others | 1,345 (21%) | 715 |
| **Fix the São Paulo → Rio lane** | The lane runs at the network late rate of 6.8% | 599 (9%) | 319 |
| Pad promise dates on slow routes *(not recommended)* | Each of the 18 above-average routes gets just enough extra days to hit the network rate | 1,357 (21%) | 721 |

**Why not pad the promise dates?** It looks as good as the seller fix on paper, but it needs 6.7 extra promised days on average, and 10 extra days on São Paulo → Rio, which already promises 24. A longer promise at checkout probably costs conversions. This dataset has no checkout data, so it can't show how many, but that's a cost the other fixes don't carry.

![Fix options](charts/3-fixes.png)

## What I'd do in the next quarter

1. **Peak playbook.** Before November, agree surge capacity and a backup carrier for the São Paulo → Rio and São Paulo → Northeast lanes. Track the weekly late rate by destination state, so a lane that starts breaking gets caught in days rather than at month-end.
2. **Handover deadline enforcement.** Flag sellers who miss the deadline more than a set share of the time, and nudge them first. Ranking-based penalties can come later. This is cheap and doesn't depend on carriers.
3. **Reply fast to late-order reviews.** About two thirds of the written 1 and 2 star reviews mention delivery (entrega, atraso, prazo and so on). A proactive message when an order slips past its promise date costs little and goes straight at the biggest source of bad reviews.

## Limits

- "Late" means arriving on a later calendar day than the promised date. Orders that were never delivered (about 3% of all orders) are left out, so the real damage is somewhat higher.
- The dataset doesn't say why the two waves happened. Answering that needs carrier-side data.
- The keyword match on review text is rough. "Entrega" also appears in neutral sentences, so the two-thirds figure is an approximation.
- The data covers 2016 to 2018 and one company. The method (stage-by-stage delivery times, review impact, fixes sized on real orders) is what carries over to an Indian marketplace or quick-commerce app.
