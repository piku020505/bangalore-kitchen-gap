# Memo: where to open one delivery-only kitchen in Bangalore

**To:** founder
**Question:** If we can open one delivery-only kitchen, which area should it serve and what should it sell?
**Data:** Zomato Bangalore listings, 51,717 rows covering 12,499 restaurants. 9,355 of them show up in the Delivery tab of at least one of Zomato's 30 listing areas. The scrape is a snapshot from around 2019, so treat the answer as a hypothesis to recheck on current listings. The method itself doesn't change.

## Recommendation

**Open in the Kalyan Nagar + Kammanahalli catchment and run two brands out of one kitchen: Kerala meals and rolls.**

- **Kerala:** 30 outlets deliver Kerala food into this area. Together they have collected 2,517 ratings, and **none of them is rated 4.0 or higher**.
- **Rolls:** 32 outlets deliver rolls here and have collected 3,627 ratings. **One of them is rated 4.0+.**
- It is the only catchment with two cuisines among the five biggest gaps in the city.
- Rolls (₹300 for two) and Kerala meals (₹400 for two) are both cheap, travel well and need few specialist stations, so one kitchen can run both.

**Second choice: Bellandur + Sarjapur Road, Kerala only.** 18 outlets deliver Kerala food here with 3,138 ratings between them, and again none is rated 4.0+. Per good option, that's the biggest gap in the city. The catch is that rolls aren't under-served here (4 of 18 outlets rate well), so this kitchen would rely on one brand.

![Where the gap is](charts/2-where-the-gap-is.png)

## How I got there

**1. Which cuisines draw more attention than you'd expect?** Zomato doesn't publish order counts, so I used the number of ratings an outlet has collected as the demand signal. For each cuisine, I compared outlets serving it with outlets in the same neighbourhood, price band and format (a regression with one flag per cuisine).

| Cuisine | Extra ratings vs similar outlets | 95% range | Without chains | Outlets rated 4.0+ |
|---|---|---|---|---|
| Street Food | +178% | +133% to +233% | +156% | 23% |
| Momos | +135% | +87% to +197% | +174% | 29% |
| Rolls | +50% | +20% to +86% | +69% | 11% |
| Kerala | +46% | +15% to +86% | +60% | 9% |
| *All 9,355 delivery outlets* | | | | *21%* |

**2. Which of those are badly served?** I shortlisted a cuisine only if it passed all four tests:

- at least 40% more ratings than similar outlets, both with and without chains (a "chain" here is any name with 3 or more outlets);
- that result is statistically clear in both versions;
- fewer than 30% of the outlets serving it are rated 4.0+.

Four cuisines pass. Some popular ones don't, and those misses are useful too. Pizza's lead shrinks from +126% to +35% once chains are removed, so a large part of it comes from the big brands. Biryani is under-served (13% rated 4.0+), but its extra demand falls to +17% without chains, so it misses the bar.

![Demand vs quality](charts/1-demand-vs-quality.png)

**3. Where is each gap widest?** Zomato's 30 listing areas overlap heavily. For example, 82% of the outlets that deliver to Kalyan Nagar also deliver to Kammanahalli. So I merged any areas whose delivery lists overlap by 60% or more, which leaves 20 catchments. For each catchment and cuisine, I divided the ratings collected by the number of good options (plus one, so a catchment with no good options still gets a score). A high number means a lot of people are ordering a cuisine that few places do well.

## Does delivery-only work at all?

Yes, at least on ratings. 14.9% of delivery-only outlets are rated 4.0+, compared with 10.9% of quick-service places. The bigger risk is visibility. A typical delivery-only outlet has 7 ratings, against 18 for a quick-service place, so a new brand starts close to invisible. The pilot below is built around that.

## What unhappy customers complain about

The file includes review text, so I tagged every review rated 2.5 or lower with simple keyword themes. That gave 649 negative reviews for Kerala outlets and 1,405 for roll outlets. One review can carry more than one theme.

| Theme | Kerala | Rolls |
|---|---|---|
| Taste: bland, stale, off | 32% | 35% |
| Staff and service | 22% | 10% |
| Portion size | 12% | 12% |
| Price and value | 10% | 9% |
| Late or cold delivery | 9% | 10% |

Taste comes first by a wide margin for both, so the menu should be small and consistent before anything else. A lot of the Kerala complaints are about dine-in service, which a delivery-only kitchen avoids anyway. Keyword tagging is rough: "service" also catches "delivery service". Treat these shares as a ranking, not exact figures.

## What I'd check before signing a lease

1. **Fresh listings.** Re-run `src/analysis.py` on a current scrape of the same areas. If 4.0+ Kerala options have since opened in Kalyan Nagar, the case weakens.
2. **A cheap pilot.** Launch both brands as virtual brands from a partner kitchen that already delivers to the catchment, so there's no lease to sign. Agree the success bar up front: the rating after the first 100 ratings, the repeat-order rate, and the weekly order volume compared with the outlets listed here.
3. **Taste test before launch.** Since taste drives most of the bad reviews, do a blind tasting against the two or three best-rated Kerala and roll outlets that deliver to the area before going live.

## Limits

- Ratings count engagement, not orders, and they pile up over time. Older outlets look stronger than they really are. Controlling for area, price and format helps, but it can't fix this fully.
- The data has no opening dates and no costs, so this memo says nothing about rent, margins or payback.
- The listings are from around 2019. The method is the part that carries forward. The specific gaps may have closed since.
