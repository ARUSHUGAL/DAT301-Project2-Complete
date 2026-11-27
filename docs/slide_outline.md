# DAT 301 Project 2 — Presentation Outline

**Team:** Ana · Arush · Grayson · Ivan · Tyler

This outline adapts Tyler's presentation template (branch `Tyler`) to the final Beamer deck in
`docs/slides.pdf`. The deck is the submitted presentation; this file is the slide-by-slide map
used for rehearsal and for Tyler's Q5 segment.

## 1. The question

- Chicago samples its beaches every morning and posts a swim advisory above the EPA threshold.
- The flag rests on one grab sample, and the lab result arrives hours later.
- Can the weather tell a swimmer anything useful before that result?

## 2. Data and cleaning

- Two City of Chicago datasets: beach lab results and hourly lakefront weather.
- Separate DNA and culture tables; the methods measure different organisms.
- Daily rain, temperature, and vector-averaged morning wind; Foster wind is dropped after 2020.

## 3. Five questions, five plots

### Plot 1 — Advisory rate by beach and region

- Figure: `figures/fig01_advisory_by_beach.png`
- Slide: Q1 — the risk is not evenly distributed

### Plot 2 — Advisory rate by 48-hour rain category

- Figure: `figures/fig02_rain_category.png`
- Slide: Q2 — rain in the previous 48 hours

### Plot 3 — Lag odds ratios

- Figure: `figures/fig03_rain_lag_odds.png`
- Slide: Q2 — the lag is the story

### Plot 4 — Wind by region

- Figure: `figures/fig04_wind_by_region.png`
- Slide: Q3 — wind alone is not a strong signal

### Plot 5 — Culture versus DNA

- Figure: `figures/fig05_culture_vs_dna.png`
- Slide: Q4 — the two lab tests disagree

### Time and season

- Figure: `figures/fig06_time_patterns.png`
- Slide: Q5 — time and season

## 4. Model and conclusions

- Adjusted odds ratios: `figures/fig07_model_odds_ratios.png`
- Rain-only ROC: `figures/fig08_rain_roc.png`
- Close on the 48-hour rain warning, the official flag, and the 2016 method switch.

## 5. Team and timing

- Every member speaks for 2–3 minutes; total speaking time is 10:40.
- Arush opens and covers Q2; Ana covers cleaning and Q1; Grayson covers Q3 and the figure
  system; Ivan covers Q4; Tyler covers Q5, the model, and the close.
