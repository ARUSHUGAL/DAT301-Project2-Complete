# Fact-check and verification checklist — Tyler

**Role:** fact-check and verification lead
**Due:** before the dress rehearsal, and no later than **Monday, November 30, 2026**
**Presentation:** Tuesday, December 1, 2026

Do the checks yourself. Do not tick a box because a number "looks right" — open the source and
compare. Log every mismatch in Part 6, even small ones, and send the log to Arush.

What you need:

- The deck: `docs/slides.pdf`
- The report: `docs/report.pdf`
- The executed notebook: `analysis/DAT301_Project2.ipynb` (or the HTML export
  `analysis/DAT301_Project2.html`, which is easier to read)
- The headline numbers: `docs/key_results.json` (every value is a fraction; 0.0698 = 6.98%)
- The model table: `tables/logit_odds_ratios.csv`

---

## Part 1 — Slide numbers against the source

For each row, find the number in the source column, compare it with the slide, and write
OK or the mismatch.

| Slide | Claim on the slide | Where to check | Result |
|---|---|---|---|
| 3 | 34,967 raw lab rows | `data/raw/beach_lab_data.csv` row count; notebook §1 | |
| 3 | 17,575 DNA tests, 17,586 culture tests | `key_results.json` → `n_dna`, `n_culture` | |
| 3 | 4,209 daily weather records; 211,060 hourly rows | notebook §2; `data/processed/daily_weather.csv` | |
| 3 | 376 rows with no beach; 31 two-digit years; 3 alias pairs; 176 capped readings | notebook §1 cleaning table and outputs | |
| 3 | Thresholds 235 CFU/100 mL and 1,000 CCE/100 mL | EPA 2012 criteria (reference 3 in the notebook) | |
| 4 | Citywide DNA advisory rate 6.98% | `dna_advisory_rate` | |
| 4 | Humboldt 24.4%; Rogers 16.1%; 63rd St 13.4% | `top_beach_rate`; notebook Q1 table | |
| 4 | Foster 1.6%; Oak Street 1.9% | notebook Q1 table | |
| 4 | Median level vs. rate ρ = 0.77 | `spearman_median_rate` | |
| 5 | Dry 5.6% → light 7.5% → moderate 7.5% → heavy 9.7% | `rain_rates` | |
| 5 | χ² = 59.5, p = 7.4 × 10⁻¹³ | `rain_chi2_p`; notebook Q2 output | |
| 5, 6 | Lag ORs 1.38 / 1.80 / 1.14 / 0.98 | `rain_lag_or` | |
| 6 | Rain OR 1.013 per mm; 1.139 per 10 mm | `logit_rain_or`, `rain_or_per_10mm` | |
| 6, 10 | AUC = 0.57 | `logit_auc` | |
| 7 | Offshore 7.05% vs. onshore 7.12%; p = 0.91 | `wind_rates`, `wind_p` | |
| 7 | Onshore + wet 10.6%; offshore + wet 8.4% | notebook Q3 interaction output | |
| 7 | Onshore OR 1.33 (1.13–1.57); 1.38 without Humboldt | `onshore_or`, `onshore_or_no_humboldt`; `tables/logit_odds_ratios.csv` | |
| 8 | 677 beach-days; agreement 78.9%; κ = 0.216 | `overlap_n`, `overlap_agreement`, `kappa` | |
| 8 | McNemar p = 1.8 × 10⁻²⁴ | `mcnemar_p` | |
| 8 | Slide text: culture 23.5%, DNA 6.5% on the overlap (report) | notebook Q4 agreement table: (129+30)/677 and (14+30)/677 | |
| 8 | Figure labels: culture only 129, both 30, DNA only 14 | notebook Q4 agreement table | |
| 9 | Yearly range 2.3% (2023) to 14.6% (2018); ρ = −0.47, p = 0.14 | `year_trend_rho`, `year_trend_p`; notebook Q5 output | |
| 9 | July 8.6%; May 5.1% | notebook Q5 monthly output | |
| 10 | Every OR and p in the model table | `tables/logit_odds_ratios.csv` | |
| 10 | Pseudo-R² = 0.056; n = 16,965 | notebook model summary | |
| 11 | Every number in the conclusions matches slides 4–9 | slides 4–9 | |
| 3 | Meme: "31 two-digit years" | notebook §1 cleaning table | |
| 4 | Meme: Humboldt is #1 | `top_beach` | |
| 8 | Meme: culture flags 3.6× more days | notebook Q4 table: (129+30) ÷ (14+30) | |
| 9 | Meme: "since 2015" with no significant decline | `year_trend_p` | |
| 12 | Culture readings capped near 2,420 | notebook §1 (capped flag) | |
| 13 | Team table matches `docs/contributions.pdf` | `docs/contributions.pdf` | |

## Part 2 — Report spot check

- [ ] Every number in the report abstract and conclusion matches `key_results.json`.
- [ ] Figure numbers in the report text match the figures they point to.
- [ ] The Figure 5 caption describes the quadrants the way the plot labels them.

## Part 3 — Citations and links

- [ ] `https://data.cityofchicago.org/d/2ivx-z93u` opens the Beach Lab Data dataset.
- [ ] `https://data.cityofchicago.org/d/k7hf-8y75` opens the Beach Weather Stations dataset.
- [ ] The EPA 2012 Recreational Water Quality Criteria reference (EPA-820-F-12-061) is correct.
- [ ] Every reference in the notebook also appears in the report, and the other way round.
- [ ] Every data source used in the notebook is cited.

## Part 3b — LaTeX check

The report, slides, speaker script, and contribution record are written in LaTeX (the `.tex`
files in `docs/`). After the rebuild in Part 4, check each one:

| File | Opens and looks right | Log has no `!` errors | No "Overfull" lines | No `??` for a figure, table, or citation | No typos you can see |
|---|---|---|---|---|---|
| `docs/report.pdf` | | | | | |
| `docs/slides.pdf` | | | | | |
| `docs/presentation_script.pdf` | | | | | |
| `docs/contributions.pdf` | | | | | |

To check a log, open the matching `.log` file in `docs/` (for example `report.log`) and search
for `!` and `Overfull`. In the PDFs, search for `??`. Log any problem in Part 6.

## Part 4 — Fresh-clone rebuild

Run on your own machine, from an empty folder:

```bash
git clone https://github.com/ARUSHUGAL/DAT301-Project2.git final-check
cd final-check
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make all
```

- [ ] `make all` finishes without an error. If it fails, copy the last 20 lines of output.
- [ ] `analysis/DAT301_Project2.html` opens and shows all nine figures.
- [ ] `docs/slides.pdf` has 14 slides; `docs/report.pdf` has 10 pages.

(You need to have accepted the GitHub invitation to the team repository.)

## Part 5 — Timed rehearsal

Run the full talk with a stopwatch. Target 10:40; hard limit 12:00.

| Speaker | Slides | Target | Actual |
|---|---|---|---|
| Arush | 1–3 | 1:00 | |
| Ana | 3–4 | 2:05 | |
| Arush | 5–6 | 1:20 | |
| Grayson | 7 | 2:05 | |
| Ivan | 8 | 2:05 | |
| Tyler | 9–14 | 2:05 | |
| **Total** | | **10:40** | |

- [ ] Every speaker is between 2 and 3 minutes in total (Arush's two blocks add up to 2:20).
- [ ] Every speaker says one sentence about their own contribution.

## Part 6 — Mismatch log

| # | Where (slide / page / file) | What it says | What the source says | Fixed? |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

## Sign-off

- [ ] Parts 1–5 complete, including the LaTeX check (Part 3b)
- [ ] Mismatch log sent to Arush on: ____________
- [ ] All mismatches fixed and re-checked

Tyler: ______________________  Date: ______________
