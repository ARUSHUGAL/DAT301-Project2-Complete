# Is It Safe to Swim? Bacteria, Rain, and Wind at Chicago Beaches

**DAT 301 — Project 2 · Fall 2026 · Arizona State University**
**Team:** Ana · Arush · Grayson · Ivan · Tyler

Chicago tests its Lake Michigan beaches every morning and posts a swim advisory when bacteria
exceed the EPA limit, but the lab result arrives hours later. We cleaned the City of Chicago lab
and weather data in Python and asked whether weather can warn a swimmer earlier. Rain in the
previous 48 hours is a real but modest warning sign, onshore wind matters less, and the two lab
methods disagree sharply.

---

## Files to submit

The assignment asks for four things. Every file below is already final: the notebook has been
run, and all plots and outputs are saved in it. Upload each file on its own — **do not zip the
data files.**

| # | What the assignment asks for | File |
|---|---|---|
| 1 | Jupyter Notebook report (`.ipynb`) | [`analysis/DAT301_Project2.ipynb`](analysis/DAT301_Project2.ipynb) |
| 2 | HTML / PDF version | [`analysis/DAT301_Project2.html`](analysis/DAT301_Project2.html) and [`docs/report.pdf`](docs/report.pdf) |
| 3 | All data files, one by one | [`data/raw/beach_lab_data.csv`](data/raw/beach_lab_data.csv) |
| | | [`data/raw/beach_weather_stations.csv`](data/raw/beach_weather_stations.csv) |
| | | [`data/processed/clean_dna_with_weather.csv`](data/processed/clean_dna_with_weather.csv) |
| | | [`data/processed/dna_clean.csv`](data/processed/dna_clean.csv) |
| | | [`data/processed/culture_clean.csv`](data/processed/culture_clean.csv) |
| | | [`data/processed/daily_weather.csv`](data/processed/daily_weather.csv) |
| 4 | Presentation slides, prepared separately | [`docs/slides.pdf`](docs/slides.pdf) |

**How to download a file from GitHub:** click the file name, then click the download button
(the arrow icon, top right of the file view). For the CSVs, use the download button rather than
copying the text.

The two `data/raw` files are the original City of Chicago downloads. The four
`data/processed` files are the cleaned tables the notebook builds from them;
`clean_dna_with_weather.csv` is our Project 1 table, which the notebook uses as a check.

---

## Presentation

- **When:** Group 2 presents on **Tuesday, December 1, 2026**. Everyone must also attend
  **Thursday, December 3**.
- **Slides:** [`docs/slides.pdf`](docs/slides.pdf) — 14 slides, about 10:40 of speaking.
- **What to say:** [`docs/presentation_script.pdf`](docs/presentation_script.pdf) — each
  person's part, timing, and the one sentence about your own contribution.

| Speaker | Slides | Time | Topic |
|---|---|---|---|
| Arush | 1–3 | 1:00 | The question and the data |
| Ana | 3–4 | 2:05 | Cleaning and Q1 (which beaches are riskiest) |
| Arush | 5–6 | 1:20 | Q2 (rain and the 48-hour lag) |
| Grayson | 7 | 2:05 | Q3 (onshore wind) |
| Ivan | 8 | 2:05 | Q4 (the two lab tests disagree) |
| Tyler | 9–14 | 2:05 | Q5, the model, conclusions, and questions |

---

## Peer feedback

Each person emails **their own** confidential peer-feedback form to `neha.joshi.2@asu.edu` by
**Monday, December 7, 2026**. Do not send one form for the group, and do not share your answers
with teammates or post them here.

---

## Who did what

| Member | Owns | Role |
|---|---|---|
| Ana | Weather cleaning and Q1 | Data steward |
| Arush | Q2 and Q5, the model, the report, the slides | Analysis, code review, and repository |
| Grayson | Q3 and the figure style | Visualization |
| Ivan | Q4, first lab-file cleaning, report outline, and citations | Report outline and citations |
| Tyler | Presents Q5 and conclusions | Fact-check, LaTeX check, and verification |

Details: [`docs/contributions.pdf`](docs/contributions.pdf). Grayson's figure style guide is
[`docs/figure_style.pdf`](docs/figure_style.pdf); Tyler's presentation outline is
[`docs/slide_outline.md`](docs/slide_outline.md) and his fact-check list is
[`docs/tyler_factcheck_checklist.md`](docs/tyler_factcheck_checklist.md). Ivan's lab-cleaning
and first Q4 notebook is
[`team_work/ivan_lab_cleaning_and_q4.ipynb`](team_work/ivan_lab_cleaning_and_q4.ipynb). It is a
working draft: the submitted analysis is `analysis/DAT301_Project2.ipynb`.

---

## What is in this repository

```text
analysis/    the notebook and its HTML export            ← main report
team_work/   teammates' working drafts (not part of the submission)
data/raw/    the two original City of Chicago files
data/processed/  cleaned tables produced by the notebook
figures/     the nine plots (and the slide memes)
tables/      model odds ratios
docs/        report, slides, speaker script, contributions, and their LaTeX sources
scripts/     helper scripts used to build the notebook and memes
```

## Data sources

1. City of Chicago. *Beach Lab Data.* Chicago Data Portal, dataset `2ivx-z93u`.
   <https://data.cityofchicago.org/d/2ivx-z93u>
2. City of Chicago. *Beach Weather Stations — Automated Sensors.* Chicago Data Portal, dataset
   `k7hf-8y75`. <https://data.cityofchicago.org/d/k7hf-8y75>
3. U.S. Environmental Protection Agency. *2012 Recreational Water Quality Criteria.*
   EPA-820-F-12-061.

## Rebuilding everything (optional, for whoever runs the code)

You do not need this to submit. It re-runs the notebook and rebuilds every PDF from scratch.
It needs Python 3 and a LaTeX installation.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make all
```
