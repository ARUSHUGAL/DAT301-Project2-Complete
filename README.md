# DAT 301 Project 2 — Chicago Beach Water Quality

**Private complete version.** Owner: Arush Ugal. No collaborators.

**Team:** Ana · Arush · Grayson · Ivan · Tyler

## Status at a glance

| Phase | State | Branch | Tag | What is finished |
|---|---|---|---|---|
| Phase 1 — data foundation | **Complete** | `phase-1` | `phase-1-complete` | Raw-to-clean pipeline, processed CSVs, project plan, contribution matrix |
| Phase 2 — analysis and writing | **Complete** | `phase-2` | `phase-2-complete` | Q1–Q5, model, 9 figures, report, slides |
| Phase 3 — final review | **Complete** | `main`, `phase-3` | `phase-3-complete`, `v1.0.0` | Final QA, 10:40 rehearsal plan, speaker script, peer-feedback worksheet |

Last updated: **November 27, 2026**

`main` is the final version and contains everything. `phase-3`, `phase-3-complete`, and
`v1.0.0` mark the Phase 3 review snapshot; `main` has later presentation polish (slide layout,
memes, contribution record) on top of it. `phase-2` is frozen after the Phase 2 analysis and writing. `phase-1` is deliberately
smaller: it stops after cleaning and validation.

## Where everything lives

The report, slides, figures, and key-results files are present on `main`, `phase-2`, and
`phase-3`. The `phase-1` branch stops after the cleaning notebook, processed data, and plan
documents.

- **Executed notebook:** `analysis/DAT301_Project2.ipynb`
- **HTML export:** `analysis/DAT301_Project2.html`
- **Report:** `docs/report.pdf` and `docs/report.tex`
- **Slides:** `docs/slides.pdf` and `docs/slides.tex`
- **Project plan and contributions:** `docs/project_plan.pdf`, `docs/contributions.pdf`
- **Phase 3 review:** `docs/phase3_final.pdf`
- **Speaker script:** `docs/presentation_script.pdf`
- **Figure style guide:** `docs/figure_style.pdf`
- **Presentation outline:** `docs/slide_outline.md`
- **Fact-check checklist:** `docs/tyler_factcheck_checklist.md`
- **Peer-feedback worksheet:** `docs/peer_feedback_worksheet.pdf`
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

### Phase 3 — final review

- Final integration and QA checklist.
- 10:40 presentation run of show and rehearsal protocol.
- Speaker-by-speaker script with question drill.
- Blank confidential peer-feedback worksheet.
- Final repository tags.

## Reproduce

```bash
git checkout main
make all
```

`make all` executes the notebook, rebuilds the presentation memes from the results, exports the
HTML, and compiles all seven PDFs. The project uses
only the Python scientific stack and a LaTeX installation.

## Branches and tags

```text
main                 final version (Phase 3 plus presentation polish)
phase-3              Phase 3 review snapshot
phase-2              Phase 2 snapshot
phase-1              completed Phase 1 only
phase-1-complete     tag for Phase 1
phase-2-complete     tag for Phase 2
phase-3-complete     tag for Phase 3
v1.0.0               Phase 3 release tag
```

## Remaining live actions

Two items are calendar actions rather than repository artifacts:

1. Group 2 presents on Tuesday, December 1; attend both December 1 and December 3.
2. Each member emails their own confidential peer-feedback form to
   `neha.joshi.2@asu.edu` by **December 7, 2026**. Responses are not committed to this repo.

Do not add collaborators to this repository. It is the private answer key, separate from the
shared team scaffold at `DAT301-Project2`.
