# Where to open one delivery kitchen in Bangalore

[![Where to open one delivery kitchen in Bangalore](docs/cover.png)](https://piku020505.github.io/bangalore-kitchen-gap/)

A founder's office style case: if we can open **one** delivery-only kitchen in Bangalore, which area should it serve and what should it sell?

**Short answer:** Kalyan Nagar + Kammanahalli, with two brands run from one kitchen, Kerala meals and rolls. Of the 30 Kerala outlets that deliver there, none is rated 4.0 or higher. Of the 32 roll outlets, one is. Between them, those outlets have collected 6,144 ratings, so people are clearly ordering.

[![Play](https://img.shields.io/badge/%E2%96%B6%20PLAY-Kitchen_Wars-ff4f7b?style=for-the-badge)](https://piku020505.github.io/bangalore-kitchen-gap/) [![Memo](https://img.shields.io/badge/Read_the_memo-1d1530?style=for-the-badge)](memo.md) [![All cases](https://img.shields.io/badge/All_case_files-ffb300?style=for-the-badge)](https://case-files-pravin.vercel.app/)

**▶ [Play Kitchen Wars](https://piku020505.github.io/bangalore-kitchen-gap/)**: a 3D Bangalore where you pick a cuisine, drop your kitchen on any area and get a founder score from the data. Every number in it comes from the analysis in this repo. The full chart explorer is [here](https://piku020505.github.io/bangalore-kitchen-gap/evidence.html).

[![Kitchen Wars gameplay](docs/preview.gif)](https://piku020505.github.io/bangalore-kitchen-gap/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![statsmodels](https://img.shields.io/badge/statsmodels-4051b5) ![three.js](https://img.shields.io/badge/three.js-000000?logo=threedotjs&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![GitHub Pages](https://img.shields.io/badge/GitHub_Pages-222?logo=githubpages&logoColor=white)

![Four cuisines draw extra attention, but few of the places selling them rate well](charts/1-demand-vs-quality.png)

## The approach

1. **Demand.** Zomato doesn't publish order counts, so the number of ratings an outlet has collected stands in for demand. For each of the 30 most common cuisines, a regression compares outlets serving it with outlets in the same neighbourhood, price band and format. I ran it twice, with and without chains (a chain is any name with 3 or more outlets).
2. **Quality.** The share of outlets serving each cuisine that are rated 4.0 or higher. The city-wide figure is 21%.
3. **Shortlist rule.** A cuisine makes the shortlist if it gets at least 40% more ratings than comparable outlets in both models, that result is statistically clear in both, and fewer than 30% of its outlets are rated 4.0+. Street food, momos, rolls and Kerala pass. Pizza and biryani don't, because most of their extra demand comes from chains.
4. **Location.** Zomato's 30 listing areas overlap heavily, so any areas that share 60% or more of their delivery outlets are merged, leaving 20 catchments. For each catchment and cuisine I divide the ratings collected by the number of good options (plus one). The higher the number, the more demand is going to places that don't rate well.
5. **Complaints.** I tagged reviews rated 2.5 or lower with keyword themes. Taste is the top complaint for both shortlisted cuisines: 32% of the negative Kerala reviews and 35% of the negative roll reviews.

![Where the gap is widest](charts/2-where-the-gap-is.png)

## What's in the repo

| Path | What it is |
|---|---|
| `memo.md` | The 2-page recommendation |
| `src/analysis.py` | Cleaning, the demand model, catchment merging, the shortlist rule |
| `src/reviews.py` | Complaint themes from review text |
| `src/charts.py` | The two charts above |
| `src/build_page.py`, `src/game_template.html`, `src/page_template.html` | Builds the explorer in `docs/` |
| `outputs/` | Every table the memo quotes, as CSV |

## Run it

```bash
pip install -r requirements.txt
# download zomato.csv from Kaggle (absin7/zomato-bangalore-dataset) into data/
python src/analysis.py data/zomato.csv
python src/reviews.py data/zomato.csv
python src/charts.py
python src/build_page.py
```

## Limits

- The listings are a snapshot from around 2019, so the specific gaps may have closed since. The method is the part meant to be reused: point it at a fresh scrape and it runs the same way.
- Ratings measure engagement, not orders, and older outlets have had longer to collect them.
- There's no cost or rent data, so this covers where demand is going unmet. Whether a kitchen there would pay off is a separate question.

## What I'd do next

1. **Check the gap is still open.** The listings are from around 2019. I'd re-run the same pipeline on a fresh scrape of Kalyan Nagar and Kammanahalli before spending anything.
2. **Add the cost side.** Pull rent, commission and packaging costs for the shortlisted catchments, so the answer moves from "demand is going unmet here" to "a kitchen here pays back in N months".
3. **Run the cheap pilot from the memo.** Launch both brands as virtual brands from a partner kitchen that already delivers to the area. Judge it on the rating after the first 100 ratings, the repeat-order rate and weekly orders against the outlets in `outputs/`.
4. **Blind taste test first.** Taste is the top complaint for both cuisines, so I'd test the menu against the best-rated Kerala and roll outlets nearby before going live.

## Other cases in this series

All four, played as games: **[Case Files](https://case-files-pravin.vercel.app/)**

- [What late deliveries cost a marketplace](https://github.com/piku020505/olist-late-deliveries) (Strategy & ops)
- [Turning early grocery orders into a weekly habit](https://github.com/piku020505/instacart-habits) (Growth & CRM)
- [From app reviews to a roadmap: NoiseFit](https://github.com/piku020505/noisefit-review-roadmap) (Product)
