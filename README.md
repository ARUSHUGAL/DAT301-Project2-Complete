# DAT 301 Project 2 — Chicago Beach Water Quality

**Private complete version.** Owner: Arush Ugal. No collaborators.

**Team:** Ana · Arush · Grayson · Ivan · Tyler

## Status at a glance

| Phase | State | Branch | Tag | What is finished |
|---|---|---|---|---|
| Phase 1 — data foundation | **Complete** | `phase-1` | `phase-1-complete` | Raw-to-clean pipeline, processed CSVs, project plan, contribution matrix |
| Phase 2 — analysis and writing | **Complete** | `phase-2` | `phase-2-complete` | Q1–Q5, model, 9 figures, report, slides |
| Phase 3 — final review | **Not started** | — | — | Rehearsal, final repository check, peer feedback |

Last updated: **November 12, 2026**

`main` contains the full completed project. It is the same content as `phase-2`. The
`phase-1` branch is deliberately smaller: it stops after the cleaning and validation work.

## Where everything lives

The report, slides, figures, and key-results files are present on `main` and `phase-2`.
The `phase-1` branch stops after the cleaning notebook, processed data, and plan documents.

- **Executed notebook:** `analysis/DAT301_Project2.ipynb`
- **HTML export:** `analysis/DAT301_Project2.html`
- **Report:** `docs/report.pdf` and `docs/report.tex`
- **Slides:** `docs/slides.pdf` and `docs/slides.tex`
- **Project plan and contributions:** `docs/project_plan.pdf`, `docs/contributions.pdf`
- **Figures:** `figures/` — nine PNG files
- **Processed data:** `data/processed/` — five CSV files
- **Key results:** `docs/key_results.json` and `tables/logit_odds_ratios.csv`

## Phase contents

### Phase 1 — data foundation

- Loads both raw Chicago data files.
- Repairs dates, beach aliases, coordinates, and missing values.
- Builds daily rain, temperature, and vector-averaged morning wind.
- Saves the cleaned DNA, culture, and weather tables.
- Reproduces the Project 1 DNA advisory rate as a validation check.
- Includes the project plan and contribution matrix.
- Does **not** include the question analysis, figures, report, or slides.

### Phase 2 — analysis and writing

- Answers all five research questions.
- Adds the multivariable logistic model and rain-threshold ROC analysis.
- Produces nine figures and the odds-ratio table.
- Compiles the 10-page report and 14-slide deck.
- Exports the executed notebook to HTML.

## Reproduce

```bash
git checkout main
make all
```

`make all` executes the notebook, exports the HTML, and compiles every LaTeX document. The
project uses only the Python scientific stack and a LaTeX installation.

## Branches and tags

```text
main                 full completed project
phase-2              full completed project (phase-2 snapshot)
phase-1              completed Phase 1 only
phase-1-complete     tag for the Phase 1 snapshot
phase-2-complete     tag for the Phase 2 snapshot
```

Do not add collaborators to this repository. It is the private answer key, separate from the
shared team scaffold at `DAT301-Project2`.
