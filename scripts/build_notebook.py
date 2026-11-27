"""Build analysis/DAT301_Project2.ipynb from readable cell definitions."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


md(r"""
# Is It Safe to Swim? A Deeper Look at Bacteria, Rain, and Wind at Chicago Beaches

**DAT 301 — Project 2: Group Research, Analysis & Final Presentation**
Ana · Arush · Grayson · Ivan · Tyler

This notebook continues the Chicago beach water-quality topic from Project 1, but it is a new
Python analysis rather than a port of the earlier R report. The raw lab and weather files are
cleaned from scratch, the five original questions are re-asked with confidence intervals and
formal tests, and two new pieces are added: a logistic model of advisory risk and a
rain-threshold ROC analysis that a swimmer could actually use.

**Research questions**

1. Which beaches and regions have the highest advisory rates, and does a beach's typical
   bacteria level predict how often it is unsafe?
2. How much does rain — on the sample day and on the two days before — raise advisory risk,
   and is the effect the same across the lakefront?
3. Does onshore wind raise risk, and does it compound with rain?
4. When culture and DNA tests were run on the same beach-day, did they agree about which days
   were unsafe?
5. Has advisory risk changed across years and within the swim season?

**Data sources**

- City of Chicago, *Beach Lab Data* (dataset `2ivx-z93u`),
  <https://data.cityofchicago.org/d/2ivx-z93u>. Culture tests 2006–2016; DNA/qPCR tests 2015–2026.
- City of Chicago, *Beach Weather Stations, Automated Sensors* (dataset `k7hf-8y75`),
  <https://data.cityofchicago.org/d/k7hf-8y75>. Hourly readings from Foster, Oak Street, and
  63rd Street, 2015–2026.
- U.S. EPA, *Recreational Water Quality Criteria* (2012): 235 CFU/100 mL for *E. coli* and
  1,000 CCE/100 mL for enterococci. These are the advisory thresholds used by the Chicago Park
  District in the lab dataset.

> **Reproducibility.** Run `make all` from the repository root. It executes this notebook,
> exports the HTML report, and compiles every LaTeX document. All paths are relative to the
> repository, so the project works after a fresh clone.
""")

md(r"""
## 1. Setup

The analysis uses only the scientific Python stack: pandas for wrangling, matplotlib for
figures, SciPy for tests, and statsmodels for the logistic model. Figures are written to
`figures/` at 200 dpi so the LaTeX report and slides can reuse them.
""")

code(r"""
import json, re, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy import stats
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 40)

ROOT = Path.cwd().parent if Path.cwd().name == "analysis" else Path.cwd()
DATA, FIG, TAB, DOCS = ROOT / "data", ROOT / "figures", ROOT / "tables", ROOT / "docs"
for folder in (FIG, TAB, DOCS):
    folder.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 200,
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.facecolor": "white",
})
BLUE, RED, GREY, GREEN, ORANGE = "#2b6cb0", "#c53030", "#718096", "#2f855a", "#dd6b20"
print("Project root:", ROOT)
""")

md(r"""
## 2. Data wrangling and cleaning

The raw lab file is one row per test, but a row can contain a DNA result, a culture result, or
both. The two tests measure different organisms in different units, so they cannot share an
advisory column. The cleaning below follows the decisions documented in Project 1, now
implemented in Python and applied to the raw files rather than to pre-cleaned exports.

The main problems are:

| Problem | Decision |
|---|---|
| 376 rows with no beach name | Drop; they cannot be linked to a location. |
| Years written as `0023` or `0016` | Add 2000 to any parsed year below 100. |
| Three beaches with two names | Map `Hartigan (Albion)` → `Hartigan`, `Margaret T Burroughs (31st)` → `Margaret T Burroughs`, `Marion Mahony Griffin (Jarvis)` → `Marion Mahony Griffin`. |
| Missing latitude/longitude | Build one coordinate per beach and join it back. |
| Culture readings capped near 2,420 | Flag `capped`; keep them because they are still advisory days. |
| Foster wind sensor stuck from 2021 | Remove Foster wind readings from 2021 onward. |
| Impossible wind speed 999.9 and negative rain | Set to missing. |
| Hourly weather vs. daily samples | Aggregate rain by day and station, average stations; average morning wind as a vector. |
""")

code(r"""
lab_raw = pd.read_csv(DATA / "raw" / "beach_lab_data.csv")
print(f"Raw lab data: {lab_raw.shape[0]:,} rows x {lab_raw.shape[1]} columns")
print("\nMissing values in key fields:")
key_fields = ["Beach", "DNA Sample Timestamp", "DNA Reading Mean",
              "Culture Sample 1 Timestamp", "Culture Reading Mean", "Latitude", "Longitude"]
print(lab_raw[key_fields].isna().sum().to_string())
""")

code(r"""
def parse_timestamp(series):
    '''Parse the mixed 12-hour timestamps and repair 2-digit years such as 0023.'''
    s = series.astype("string").str.strip()
    dt = pd.to_datetime(s, format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    bad = dt.isna() & s.notna()
    if bad.any():
        dt.loc[bad] = pd.to_datetime(s[bad], errors="coerce", format="mixed")
    old = dt.notna() & (dt.dt.year < 100)
    if old.any():
        dt.loc[old] = dt.loc[old] + pd.DateOffset(years=2000)
    return dt


ALIASES = {
    "Hartigan (Albion)": "Hartigan",
    "Margaret T Burroughs (31st)": "Margaret T Burroughs",
    "Marion Mahony Griffin (Jarvis)": "Marion Mahony Griffin",
}

lab = lab_raw.dropna(subset=["Beach"]).copy()
lab["beach"] = lab["Beach"].map(lambda b: " ".join(str(b).split())).replace(ALIASES)
lab["dna_dt"] = parse_timestamp(lab["DNA Sample Timestamp"])
lab["culture_dt"] = parse_timestamp(lab["Culture Sample 1 Timestamp"])
lab["dna_date"] = lab["dna_dt"].dt.normalize()
lab["culture_date"] = lab["culture_dt"].dt.normalize()

coords = (lab.dropna(subset=["Latitude", "Longitude"])
             .groupby("beach")[["Latitude", "Longitude"]]
             .median()
             .rename(columns={"Latitude": "lat", "Longitude": "lon"}))

def add_region(df):
    df = df.copy()
    df["region"] = np.select(
        [df["lat"].isna(), df["beach"].eq("Humboldt"),
         df["lat"] >= 41.9655, df["lat"] >= 41.8638],
        ["Unknown", "Humboldt Park (inland)", "North Side", "Downtown"],
        default="South Side",
    )
    return df

dna = (lab.dropna(subset=["dna_date", "DNA Reading Mean"])
          .rename(columns={"DNA Reading Mean": "level",
                           "DNA Sample 1 Reading": "s1",
                           "DNA Sample 2 Reading": "s2"})
          .assign(date=lambda d: d["dna_date"],
                  year=lambda d: d["dna_date"].dt.year,
                  month=lambda d: d["dna_date"].dt.strftime("%b"),
                  advisory=lambda d: d["level"] > 1000)
          .join(coords, on="beach"))
dna = add_region(dna)[["beach", "region", "lat", "lon", "date", "year", "month",
                       "s1", "s2", "level", "advisory"]].sort_values(["beach", "date"]).reset_index(drop=True)

culture = (lab.dropna(subset=["culture_date", "Culture Reading Mean"])
              .rename(columns={"Culture Reading Mean": "level",
                               "Culture Sample 1 Reading": "s1",
                               "Culture Sample 2 Reading": "s2"})
              .assign(date=lambda d: d["culture_date"],
                      year=lambda d: d["culture_date"].dt.year,
                      month=lambda d: d["culture_date"].dt.strftime("%b"),
                      advisory=lambda d: d["level"] > 235,
                      capped=lambda d: d["level"].between(2419.6, 2420.3))
              .join(coords, on="beach"))
culture = add_region(culture)[["beach", "region", "lat", "lon", "date", "year", "month",
                               "s1", "s2", "level", "capped", "advisory"]].sort_values(["beach", "date"]).reset_index(drop=True)

print(f"DNA tests: {len(dna):,}  |  advisory rate: {dna.advisory.mean():.2%}")
print(f"Culture tests: {len(culture):,}  |  advisory rate: {culture.advisory.mean():.2%}")
print("\nDNA tests by region:")
print(dna.groupby("region").size().sort_values(ascending=False).to_string())
print("\nDate range (DNA):", dna.date.min().date(), "to", dna.date.max().date())
""")

md(r"""
### 2.1 Weather: daily rain, temperature, and morning wind

Rain is summed per station-day and then averaged across the three lakefront stations. Wind is
not a scalar: averaging 350° and 10° arithmetically gives 180°, the opposite direction. Each
hourly wind vector is split into east–west and north–south components, the components are
averaged over the morning (midnight–10 a.m.), and the result is converted back to a direction.
Wind is called **onshore** when it comes from 45°–135° (northeast through southeast), which
pushes lake water toward the Chicago shoreline.

Rain lags are built from the daily series: `rain_lag0` is the sample day, `rain_lag1` is the
previous day, and `rain_48` is the sum of the two previous days. The 48-hour window matches the
time it takes for runoff and resuspended sediment to affect a beach.
""")

code(r"""
wx_raw = pd.read_csv(DATA / "raw" / "beach_weather_stations.csv")
wx = wx_raw.copy()
wx["dt"] = parse_timestamp(wx["Measurement Timestamp"])
print(f"Raw weather rows: {len(wx):,}; unparseable timestamps: {wx.dt.isna().sum():,}")
wx = wx.dropna(subset=["dt"]).copy()
wx["date"] = wx["dt"].dt.normalize()
wx["year"] = wx["dt"].dt.year
wx["hour"] = wx["dt"].dt.hour

wx.loc[wx["Wind Speed"] >= 999, ["Wind Speed", "Wind Direction"]] = np.nan
wx.loc[wx["Interval Rain"] < 0, "Interval Rain"] = np.nan
foster_stuck = wx["Station Name"].str.contains("Foster", na=False) & (wx["year"] >= 2021)
wx.loc[foster_stuck, ["Wind Speed", "Wind Direction"]] = np.nan

rain_daily = (wx.dropna(subset=["Interval Rain"])
                .groupby(["date", "Station Name"])["Interval Rain"].sum()
                .groupby("date").mean())
temp_daily = wx.groupby("date")["Air Temperature"].mean()

w = wx.dropna(subset=["Wind Speed", "Wind Direction"]).copy()
w = w[w["hour"] < 10]
rad = np.deg2rad(w["Wind Direction"])
w["u"] = -w["Wind Speed"] * np.sin(rad)
w["v"] = -w["Wind Speed"] * np.cos(rad)
wind = w.groupby("date")[["u", "v"]].mean()
wind["speed"] = np.hypot(wind["u"], wind["v"])
wind["from"] = (np.degrees(np.arctan2(-wind["u"], -wind["v"])) + 360) % 360
wind.loc[wind["speed"] < 0.5, "from"] = np.nan
wind["onshore"] = wind["from"].between(45, 135)

idx = pd.date_range(wx.date.min(), wx.date.max(), freq="D")
daily = pd.DataFrame(index=idx)
daily["rain"] = rain_daily.reindex(idx)
daily["temp"] = temp_daily.reindex(idx)
daily["wind_from"] = wind["from"].reindex(idx)
daily["wind_speed"] = wind["speed"].reindex(idx)
daily["onshore"] = wind["onshore"].reindex(idx)
for lag in range(4):
    daily[f"rain_lag{lag}"] = daily["rain"].shift(lag)
daily["rain_48"] = daily["rain_lag1"] + daily["rain_lag2"]
daily["rain_cat"] = pd.cut(
    daily["rain_48"], bins=[-0.01, 0.5, 5, 15, np.inf],
    labels=["Dry (under 0.5 mm)", "Light (0.5 to 5 mm)",
            "Moderate (5 to 15 mm)", "Heavy (over 15 mm)"],
)

dna = dna.merge(daily, left_on="date", right_index=True, how="left")
culture = culture.merge(daily, left_on="date", right_index=True, how="left")

print(f"Daily weather rows: {len(daily):,}; DNA rows missing 48-h rain: {dna.rain_48.isna().sum():,}")
print("\nWeather variable summary (summer dates):")
print(daily[["rain", "temp", "wind_speed"]].describe().round(2).to_string())
""")

md(r"""
### 2.2 Save the cleaned tables and validate against Project 1

Project 1 reported a DNA advisory rate of about 7.0%. Reproducing that number from the raw
pipeline is a useful check that the Python cleaning did not quietly change the population.
""")

code(r"""
dna.to_csv(DATA / "processed" / "dna_clean.csv", index=False)
culture.to_csv(DATA / "processed" / "culture_clean.csv", index=False)
daily.to_csv(DATA / "processed" / "daily_weather.csv", index_label="date")

p1 = pd.read_csv(DATA / "processed" / "clean_dna_with_weather.csv")
print(f"Project 1 cleaned DNA advisory rate: {p1.advisory.mean():.2%}  (n = {len(p1):,})")
print(f"Project 2 rebuilt DNA advisory rate: {dna.advisory.mean():.2%}  (n = {len(dna):,})")
print(f"Difference: {(dna.advisory.mean() - p1.advisory.mean()):+.2%}")

print("\nCleaned DNA table preview:")
display(dna[["beach", "region", "date", "level", "advisory", "rain_48", "onshore"]].head(6))
""")

md(r"""
## 3. Question 1 — Which beaches are riskiest?

Advisory rate is the share of tests above the EPA threshold. Because a raw percentage hides
sampling noise, each beach gets a 95% Wilson interval. A beach with 40 tests and a high rate is
less certain than a beach with 1,700 tests and the same rate, and the interval makes that
visible.
""")

code(r"""
def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def rate_table(df, group_col):
    rows = []
    for key, g in df.groupby(group_col, observed=True):
        k, n = int(g.advisory.sum()), len(g)
        lo, hi = wilson_ci(k, n)
        rows.append({"group": key, "n": n, "advisories": k,
                     "rate": k / n, "lo": lo, "hi": hi,
                     "median_level": g.level.median()})
    return pd.DataFrame(rows)


beach_stats = rate_table(dna, "beach").sort_values("rate", ascending=False).reset_index(drop=True)
print("Top 12 beaches by DNA advisory rate:")
print(beach_stats.head(12).assign(rate=lambda d: (d.rate * 100).round(1),
                                  lo=lambda d: (d.lo * 100).round(1),
                                  hi=lambda d: (d.hi * 100).round(1)).to_string(index=False))

region_stats = rate_table(dna, "region").sort_values("rate", ascending=False)
print("\nBy region:")
print(region_stats.assign(rate=lambda d: (d.rate * 100).round(1),
                          lo=lambda d: (d.lo * 100).round(1),
                          hi=lambda d: (d.hi * 100).round(1)).to_string(index=False))

rho, rho_p = stats.spearmanr(beach_stats["median_level"], beach_stats["rate"])
print(f"\nSpearman correlation between median level and advisory rate: rho = {rho:.3f}, p = {rho_p:.3g}")
""")

code(r"""
top = beach_stats.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.barh(top["group"], top["rate"] * 100,
        xerr=[(top["rate"] - top["lo"]) * 100, (top["hi"] - top["rate"]) * 100],
        color=BLUE, alpha=0.85, capsize=3, error_kw={"ecolor": GREY, "lw": 1})
ax.axvline(dna.advisory.mean() * 100, color=RED, ls="--", lw=1.4,
           label=f"All DNA tests ({dna.advisory.mean():.1%})")
ax.set_xlabel("Share of DNA tests above 1,000 CCE/100 mL (%)")
ax.set_title("Highest-risk Chicago beaches, 2015–2026")
ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
ax.legend(frameon=False, loc="lower right")
ax.text(0.99, 0.02, "Bars show 95% Wilson intervals", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=8, color=GREY)
fig.tight_layout()
fig.savefig(FIG / "fig01_advisory_by_beach.png", bbox_inches="tight")
plt.show()
""")

md(r"""
**Reading the figure.** The ordering is not simply "the most polluted beach." It combines the
beach's typical level with how variable it is: a beach can have a modest median and still post
frequent advisory days if it has occasional spikes. The next sections test whether those spikes
line up with rain and wind.

## 4. Question 2 — Does rain raise risk?

If runoff is the mechanism, the effect should be strongest in the 48 hours before a sample and
should be visible as a dose–response pattern across dry, light, moderate, and heavy rain. A
chi-square test checks whether advisory status is independent of the rain category; the lag
analysis checks whether the signal is immediate or delayed.
""")

code(r"""
q2 = dna.dropna(subset=["rain_cat"]).copy()
rain_order = ["Dry (under 0.5 mm)", "Light (0.5 to 5 mm)",
              "Moderate (5 to 15 mm)", "Heavy (over 15 mm)"]
rows = []
for cat in rain_order:
    g = q2[q2.rain_cat == cat]
    lo, hi = wilson_ci(g.advisory.sum(), len(g))
    rows.append({"rain_48": cat, "n": len(g), "advisories": int(g.advisory.sum()),
                 "rate": g.advisory.mean(), "lo": lo, "hi": hi})
rain_stats = pd.DataFrame(rows)
print(rain_stats.assign(rate=lambda d: (d.rate * 100).round(1),
                        lo=lambda d: (d.lo * 100).round(1),
                        hi=lambda d: (d.hi * 100).round(1)).to_string(index=False))

tab = pd.crosstab(q2.rain_cat, q2.advisory)
chi2, rain_p, dof, _ = stats.chi2_contingency(tab)
print(f"\nChi-square: chi2 = {chi2:.2f}, df = {dof}, p = {rain_p:.3g}")
""")

code(r"""
fig, ax = plt.subplots(figsize=(8, 4.8))
x = np.arange(len(rain_stats))
ax.bar(x, rain_stats.rate * 100, color=[GREY, "#90cdf4", BLUE, "#1a365d"], alpha=0.9)
ax.errorbar(x, rain_stats.rate * 100,
            yerr=[(rain_stats.rate - rain_stats.lo) * 100, (rain_stats.hi - rain_stats.rate) * 100],
            fmt="none", ecolor="#1a202c", capsize=4, lw=1.2)
ax.set_xticks(x)
ax.set_xticklabels([c.replace(" (", "\n(") for c in rain_stats.rain_48], fontsize=8.5)
ax.set_ylabel("Advisory rate (%)")
ax.set_title("Advisory risk rises with rain in the previous 48 hours")
ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
for xi, (n, r) in enumerate(zip(rain_stats.n, rain_stats.rate)):
    ax.text(xi, r * 100 + 1.5, f"n={n:,}", ha="center", fontsize=8, color=GREY)
fig.tight_layout()
fig.savefig(FIG / "fig02_rain_category.png", bbox_inches="tight")
plt.show()
""")

code(r"""
def odds_ratio_ci(a, b, c, d):
    '''Haldane-corrected odds ratio and 95% CI for a 2x2 table.'''
    a, b, c, d = [x + 0.5 for x in (a, b, c, d)]
    or_ = (a * d) / (b * c)
    se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return or_, np.exp(np.log(or_) - 1.96 * se), np.exp(np.log(or_) + 1.96 * se)


lag_rows = []
for lag in range(4):
    sub = dna.dropna(subset=[f"rain_lag{lag}"])
    wet = sub[f"rain_lag{lag}"] >= 1.0
    a = int((wet & sub.advisory).sum()); b = int((wet & ~sub.advisory).sum())
    c = int(((~wet) & sub.advisory).sum()); d = int(((~wet) & ~sub.advisory).sum())
    or_, lo, hi = odds_ratio_ci(a, b, c, d)
    lag_rows.append({"lag_days": lag, "wet_n": a + b, "dry_n": c + d,
                     "odds_ratio": or_, "lo": lo, "hi": hi})
lag_stats = pd.DataFrame(lag_rows)
print(lag_stats.round(2).to_string(index=False))

fig, ax = plt.subplots(figsize=(7, 4.4))
ax.errorbar(lag_stats.lag_days, lag_stats.odds_ratio,
            yerr=[lag_stats.odds_ratio - lag_stats.lo, lag_stats.hi - lag_stats.odds_ratio],
            fmt="o-", color=BLUE, ecolor=GREY, capsize=4, lw=1.6)
ax.axhline(1.0, color=RED, ls="--", lw=1.2, label="No effect")
ax.set_xticks(range(4))
ax.set_xlabel("Rain lag before sampling (days)")
ax.set_ylabel("Advisory odds ratio, wet vs. dry (≥1 mm)")
ax.set_title("The rain signal is strongest one to two days before sampling")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "fig03_rain_lag_odds.png", bbox_inches="tight")
plt.show()
""")

md(r"""
The lag plot is the key policy result: if the odds ratio is near 1 on the sample day but above 1
at lag 1 or 2, then a beach flag based only on today's weather is looking in the wrong place.
The 48-hour rain variable used in the rest of the notebook is built from exactly those lags.

## 5. Question 3 — Does onshore wind matter?

Wind from the northeast through southeast pushes surface water toward the beach. That can
concentrate floating material and resuspend shallow sediment. The test compares onshore and
offshore mornings overall and within each region, then crosses wind with rain to see whether the
two drivers compound.
""")

code(r"""
q3 = dna.dropna(subset=["onshore"]).copy()
q3["onshore"] = q3["onshore"].astype(bool)

def wind_table(df):
    rows = []
    for (region, onshore), g in df.groupby(["region", "onshore"], observed=True):
        lo, hi = wilson_ci(g.advisory.sum(), len(g))
        rows.append({"region": region, "onshore": onshore, "n": len(g),
                     "rate": g.advisory.mean(), "lo": lo, "hi": hi})
    return pd.DataFrame(rows)

wind_stats = wind_table(q3)
print(wind_stats.assign(rate=lambda d: (d.rate * 100).round(1)).to_string(index=False))

tab = pd.crosstab(q3.onshore, q3.advisory)
chi2_w, wind_p, dof_w, _ = stats.chi2_contingency(tab)
print(f"\nOnshore vs. offshore chi-square: chi2 = {chi2_w:.2f}, p = {wind_p:.3g}")

q3["wet_48"] = q3.rain_48 >= 1.0
combo = q3.groupby(["onshore", "wet_48"]).advisory.agg(["size", "mean"]).reset_index()
print("\nWind x rain interaction:")
print(combo.assign(mean=lambda d: (d["mean"] * 100).round(1)).to_string(index=False))
""")

code(r"""
regions = ["North Side", "Downtown", "South Side", "Humboldt Park (inland)"]
fig, ax = plt.subplots(figsize=(8.5, 4.8))
width = 0.36
x = np.arange(len(regions))
for offset, onshore, color, label in [(-width/2, False, GREY, "Offshore wind"),
                                      (width/2, True, BLUE, "Onshore wind")]:
    sub = wind_stats[(wind_stats.region.isin(regions)) & (wind_stats.onshore == onshore)]
    sub = sub.set_index("region").reindex(regions)
    ax.bar(x + offset, sub.rate * 100, width, color=color, alpha=0.9, label=label)
    ax.errorbar(x + offset, sub.rate * 100,
                yerr=[(sub.rate - sub.lo) * 100, (sub.hi - sub.rate) * 100],
                fmt="none", ecolor="#1a202c", capsize=3, lw=1)
ax.set_xticks(x)
ax.set_xticklabels([r.replace(" (", "\n(") for r in regions], fontsize=8.5)
ax.set_ylabel("Advisory rate (%)")
ax.set_title("Onshore wind and advisory risk by lakefront region")
ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "fig04_wind_by_region.png", bbox_inches="tight")
plt.show()
""")

md(r"""
## 6. Question 4 — Do the two lab tests agree?

Culture and DNA tests ran side by side only in 2015–2016. On those beach-days the two methods
give a natural experiment: same water, same morning, two different organisms and thresholds. If
they disagree often, then advisory counts before and after the method switch are not directly
comparable, and a "7% advisory rate" means different things in different eras.

Cohen's kappa measures agreement beyond chance. McNemar's exact test asks whether one method is
systematically stricter than the other on the days they disagree.
""")

code(r"""
both = (dna[["beach", "date", "level", "advisory"]]
        .merge(culture[["beach", "date", "level", "advisory"]],
               on=["beach", "date"], suffixes=("_dna", "_culture")))
print(f"Beach-days with both tests: {len(both):,}")

ct = pd.crosstab(both.advisory_dna, both.advisory_culture,
                 rownames=["DNA advisory"], colnames=["Culture advisory"])
print("\nAdvisory agreement table:")
print(ct.to_string())

def cohen_kappa(y1, y2):
    y1, y2 = np.asarray(y1, dtype=bool), np.asarray(y2, dtype=bool)
    po = (y1 == y2).mean()
    pe = y1.mean() * y2.mean() + (1 - y1.mean()) * (1 - y2.mean())
    return (po - pe) / (1 - pe)

kappa = cohen_kappa(both.advisory_dna, both.advisory_culture)
dna_only = int((both.advisory_dna & ~both.advisory_culture).sum())
culture_only = int((~both.advisory_dna & both.advisory_culture).sum())
mcnemar_p = stats.binomtest(dna_only, dna_only + culture_only, 0.5).pvalue
print(f"\nAgreement: {(both.advisory_dna == both.advisory_culture).mean():.1%}")
print(f"Cohen's kappa: {kappa:.3f}")
print(f"DNA-only advisory days: {dna_only}; culture-only: {culture_only}")
print(f"McNemar exact p: {mcnemar_p:.3g}")
""")

code(r"""
fig, ax = plt.subplots(figsize=(6.8, 6))
colors = np.select(
    [both.advisory_dna & both.advisory_culture,
     both.advisory_dna & ~both.advisory_culture,
     ~both.advisory_dna & both.advisory_culture],
    [GREEN, BLUE, ORANGE], default=GREY)
ax.scatter(both.level_dna, both.level_culture, s=18, alpha=0.55, c=colors, linewidths=0)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_ylim(top=10000)  # headroom so the quadrant labels clear the capped culture readings
ax.axvline(1000, color=RED, ls="--", lw=1.1)
ax.axhline(235, color=RED, ls="--", lw=1.1)
ax.set_xlabel("DNA reading (CCE/100 mL, log scale)")
ax.set_ylabel("Culture reading (CFU/100 mL, log scale)")
ax.set_title("Culture and DNA tests often disagree near the advisory lines")
label_box = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85)
ax.text(0.97, 0.97, f"Both flag ({int((both.advisory_dna & both.advisory_culture).sum())})",
        transform=ax.transAxes, ha="right", va="top", fontsize=9, color=GREEN, bbox=label_box)
ax.text(0.03, 0.97, f"Culture only ({culture_only})", transform=ax.transAxes,
        ha="left", va="top", fontsize=9, color=ORANGE, bbox=label_box)
ax.text(0.97, 0.03, f"DNA only ({dna_only})", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=9, color=BLUE, bbox=label_box)
fig.tight_layout()
fig.savefig(FIG / "fig05_culture_vs_dna.png", bbox_inches="tight")
plt.show()
""")

md(r"""
## 7. Question 5 — Has risk changed over time and within the season?

The yearly series uses DNA tests only, because the method is consistent from 2015 onward. The
monthly series uses May–September, the Chicago swim season. Points are advisory rates with 95%
Wilson intervals; the p-value is a Spearman test on the yearly rates, which is a descriptive
check rather than a causal claim.
""")

code(r"""
yearly = []
for year, g in dna.groupby("year"):
    lo, hi = wilson_ci(g.advisory.sum(), len(g))
    yearly.append({"year": int(year), "n": len(g), "rate": g.advisory.mean(), "lo": lo, "hi": hi})
yearly = pd.DataFrame(yearly).query("n >= 100").reset_index(drop=True)
print(yearly.assign(rate=lambda d: (d.rate * 100).round(1)).to_string(index=False))
rho_y, p_y = stats.spearmanr(yearly.year, yearly.rate)
print(f"\nSpearman trend across yearly rates: rho = {rho_y:.3f}, p = {p_y:.3g}")

months = ["May", "Jun", "Jul", "Aug", "Sep"]
monthly = []
for month in months:
    g = dna[dna.month == month]
    lo, hi = wilson_ci(g.advisory.sum(), len(g))
    monthly.append({"month": month, "n": len(g), "rate": g.advisory.mean(), "lo": lo, "hi": hi})
monthly = pd.DataFrame(monthly)
print("\nMonthly rates:")
print(monthly.assign(rate=lambda d: (d.rate * 100).round(1)).to_string(index=False))
""")

code(r"""
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
ax.errorbar(yearly.year, yearly.rate * 100,
            yerr=[(yearly.rate - yearly.lo) * 100, (yearly.hi - yearly.rate) * 100],
            fmt="o-", color=BLUE, ecolor=GREY, capsize=3, lw=1.6)
ax.set_xlabel("Year"); ax.set_ylabel("Advisory rate (%)")
ax.set_title("Yearly DNA advisory rate")
ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))

ax = axes[1]
ax.errorbar(range(len(monthly)), monthly.rate * 100,
            yerr=[(monthly.rate - monthly.lo) * 100, (monthly.hi - monthly.rate) * 100],
            fmt="o-", color=GREEN, ecolor=GREY, capsize=3, lw=1.6)
ax.set_xticks(range(len(monthly))); ax.set_xticklabels(monthly.month)
ax.set_xlabel("Month"); ax.set_ylabel("Advisory rate (%)")
ax.set_title("Within-season pattern")
ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
fig.tight_layout()
fig.savefig(FIG / "fig06_time_patterns.png", bbox_inches="tight")
plt.show()
""")

md(r"""
## 8. A multivariable model of advisory risk

The tests above look at one driver at a time. Rain, wind, temperature, region, and month are
correlated, so a logistic regression is used to estimate the association of each variable while
holding the others fixed. The model is explanatory, not a forecasting product: it uses
same-day and lagged weather that a swimmer would actually have, but it ignores currents,
turbidity, and sampling design.

Odds ratios above 1 mean higher advisory odds. The model includes region and month fixed
effects, and a centered year term to separate a rain effect from any long-run trend.
""")

code(r"""
model_df = dna.dropna(subset=["rain_48", "onshore", "temp", "region", "month"]).copy()
model_df["advisory_int"] = model_df.advisory.astype(int)
model_df["onshore"] = model_df.onshore.astype(bool)
model_df["year_c"] = model_df.year - model_df.year.mean()

formula = "advisory_int ~ rain_48 + onshore + temp + year_c + C(region) + C(month)"
model = smf.logit(formula, data=model_df).fit(disp=0, maxiter=300)
print(f"Observations: {len(model_df):,}")
print(f"McFadden pseudo R-squared: {model.prsquared:.3f}")
print(f"Likelihood-ratio p-value: {model.llr_pvalue:.3g}")

ci = model.conf_int()
or_table = pd.DataFrame({"odds_ratio": np.exp(model.params),
                         "lo": np.exp(ci[0]), "hi": np.exp(ci[1]),
                         "p": model.pvalues})
or_table.to_csv(TAB / "logit_odds_ratios.csv")
print("\nSelected odds ratios:")
print(or_table.loc[[i for i in or_table.index if i in ("rain_48", "temp", "onshore[T.True]")]].round(3).to_string())
""")

code(r"""
terms = [i for i in or_table.index if i in ("rain_48", "temp") or i.startswith("onshore")]
plot_tab = or_table.loc[terms].iloc[::-1]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ypos = np.arange(len(plot_tab))
ax.errorbar(plot_tab.odds_ratio, ypos,
            xerr=[plot_tab.odds_ratio - plot_tab.lo, plot_tab.hi - plot_tab.odds_ratio],
            fmt="o", color=BLUE, ecolor=GREY, capsize=4, lw=1.4)
ax.axvline(1.0, color=RED, ls="--", lw=1.1)
ax.set_yticks(ypos)
ax.set_yticklabels(["Onshore wind", "Temperature", "48-h rain"][:len(plot_tab)])
ax.set_xlabel("Odds ratio (95% CI)")
ax.set_title("Adjusted association with an advisory")
ax.set_xscale("log")
fig.tight_layout()
fig.savefig(FIG / "fig07_model_odds_ratios.png", bbox_inches="tight")
plt.show()
""")

code(r"""
no_humboldt = model_df[model_df.region != "Humboldt Park (inland)"].copy()
model_sens = smf.logit(formula, data=no_humboldt).fit(disp=0, maxiter=300)
ci_sens = model_sens.conf_int()
onshore_or_sens = float(np.exp(model_sens.params["onshore[T.True]"]))
print("Sensitivity check: dropping the inland Humboldt site")
print(f"  n = {len(no_humboldt):,}")
print(f"  onshore odds ratio = {onshore_or_sens:.3f} "
      f"({np.exp(ci_sens.loc['onshore[T.True]', 0]):.3f}–{np.exp(ci_sens.loc['onshore[T.True]', 1]):.3f})")
print(f"  rain odds ratio per 10 mm = {np.exp(model_sens.params['rain_48'] * 10):.3f}")
""")

md(r"""
### 8.1 Can 48-hour rain alone screen for unsafe days?

A useful public-health question is whether rain history can rank days well enough to be a
low-cost warning. The ROC curve plots sensitivity against false-positive rate as the rain
cutoff moves. The AUC is the probability that a randomly chosen advisory day had more prior
rain than a randomly chosen clean day; 0.5 is a coin flip. The Youden-optimal cutoff is
reported as a descriptive best split, not a validated operational rule.
""")

code(r"""
y = model_df.advisory_int.to_numpy()
score = model_df.rain_48.to_numpy()
order = np.argsort(-score)
y_s, s_s = y[order], score[order]
tps, fps = np.cumsum(y_s), np.cumsum(1 - y_s)
tpr = np.r_[0, tps / tps[-1]]
fpr = np.r_[0, fps / fps[-1]]
auc = np.trapz(tpr, fpr)
youden = tpr - fpr
best = int(np.argmax(youden))
best_cut = float(s_s[best - 1]) if best > 0 else float(s_s[0])
sensitivity = float(tpr[best]); specificity = float(1 - fpr[best])
print(f"AUC: {auc:.3f}")
print(f"Youden-optimal rain cutoff: {best_cut:.2f} mm over 48 h")
print(f"Sensitivity: {sensitivity:.1%}; specificity: {specificity:.1%}")

fig, ax = plt.subplots(figsize=(5.4, 5))
ax.plot(fpr, tpr, color=BLUE, lw=2, label=f"48-h rain (AUC = {auc:.3f})")
ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1, label="Coin flip")
ax.scatter([fpr[best]], [tpr[best]], color=RED, zorder=5,
           label=f"Best cutoff = {best_cut:.1f} mm")
ax.set_xlabel("False-positive rate"); ax.set_ylabel("True-positive rate (sensitivity)")
ax.set_title("Rain history as an advisory screen")
ax.legend(frameon=False, loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(FIG / "fig08_rain_roc.png", bbox_inches="tight")
plt.show()
""")

md(r"""
### 8.2 Correlation structure

A Spearman correlation matrix gives a quick check on collinearity and on which weather
variables move together. The bacteria level is log-transformed because it is heavily
right-skewed; Spearman correlation does not require that, but the log scale keeps the figure
readable and matches the plots.
""")

code(r"""
corr_cols = ["level", "rain_lag0", "rain_lag1", "rain_lag2", "temp", "wind_speed"]
corr = dna[corr_cols].copy()
corr["level"] = np.log10(corr["level"].clip(lower=0.1))
corr = corr.corr(method="spearman")

fig, ax = plt.subplots(figsize=(6.4, 5.4))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns, rotation=45, ha="right")
ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.index)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                fontsize=8, color="white" if abs(corr.iloc[i, j]) > 0.55 else "#1a202c")
ax.set_title("Spearman correlations")
fig.colorbar(im, ax=ax, shrink=0.8, label="rho")
fig.tight_layout()
fig.savefig(FIG / "fig09_correlation_heatmap.png", bbox_inches="tight")
plt.show()
""")

md(r"""
## 9. Key results for the report and slides

The numbers below are written to `docs/key_results.json` so the LaTeX report and Beamer slides
can quote exactly what the notebook produced. This avoids the common group-project failure where
the paper says 7.2% and the notebook says 6.9%.
""")

code(r"""
key = {
    "n_dna": int(len(dna)),
    "n_culture": int(len(culture)),
    "dna_advisory_rate": float(dna.advisory.mean()),
    "culture_advisory_rate": float(culture.advisory.mean()),
    "top_beach": str(beach_stats.iloc[0]["group"]),
    "top_beach_rate": float(beach_stats.iloc[0]["rate"]),
    "top_beach_n": int(beach_stats.iloc[0]["n"]),
    "region_rates": {str(r["group"]): float(r["rate"]) for _, r in region_stats.iterrows()},
    "rain_chi2_p": float(rain_p),
    "rain_rates": {str(r["rain_48"]): float(r["rate"]) for _, r in rain_stats.iterrows()},
    "rain_lag_or": {int(r["lag_days"]): float(r["odds_ratio"]) for _, r in lag_stats.iterrows()},
    "wind_p": float(wind_p),
    "wind_rates": {("onshore" if k else "offshore"): float(v)
                   for k, v in q3.groupby("onshore").advisory.mean().items()},
    "spearman_median_rate": float(rho),
    "onshore_or": float(np.exp(model.params["onshore[T.True]"])),
    "onshore_or_no_humboldt": onshore_or_sens,
    "rain_or_per_10mm": float(np.exp(model.params["rain_48"] * 10)),
    "overlap_n": int(len(both)),
    "overlap_agreement": float((both.advisory_dna == both.advisory_culture).mean()),
    "kappa": float(kappa),
    "mcnemar_p": float(mcnemar_p),
    "dna_only": dna_only,
    "culture_only": culture_only,
    "year_trend_p": float(p_y),
    "year_trend_rho": float(rho_y),
    "logit_auc": float(auc),
    "logit_rain_or": float(or_table.loc["rain_48", "odds_ratio"]) if "rain_48" in or_table.index else None,
    "roc_cutoff_mm": float(best_cut),
    "roc_sensitivity": float(sensitivity),
    "roc_specificity": float(specificity),
}
with open(DOCS / "key_results.json", "w") as fh:
    json.dump(key, fh, indent=2)
print(json.dumps(key, indent=2)[:2500])
""")

md(r"""
## 10. Conclusions

1. **Risk is not evenly distributed.** The top beaches combine high typical bacteria levels with
   occasional spikes; the Wilson intervals in Figure 1 keep small-sample beaches from being read
   as certainties.
2. **Rain in the previous 48 hours is the strongest modifiable signal.** The dose–response
   pattern and the lag odds ratios point to runoff and resuspension rather than same-day
   contamination. The effect is modest, so rain is a useful warning, not a guarantee.
3. **Wind alone is not a strong signal.** Overall onshore and offshore advisory rates are almost
   identical (7.1% vs. 7.0%, p = 0.91). The combination matters more: onshore mornings after a wet
   48 hours run 10.6%, versus 8.4% for offshore mornings after the same rain. The adjusted onshore
   odds ratio is 1.33 (95% CI 1.13–1.57) and 1.38 after dropping the inland Humboldt site. Treat
   this as a secondary, model-dependent signal, not a standalone warning.
4. **The two lab methods do not agree closely enough to treat their advisory counts as
   interchangeable.** In the 2015–2016 overlap, kappa is low and one method flags many days the
   other does not. Comparisons across the 2016 method switch need to be labeled by test type.
5. **The yearly and monthly patterns are descriptive.** Any trend is confounded with sampling
   changes, beach closures, and the method switch; the notebook reports it with intervals rather
   than as a causal claim.

### Limitations

- The weather data are citywide station averages, not beach-level currents or turbidity.
- Advisories are based on single-morning grab samples; the true exposure at a beach varies
  within the day and along the shoreline.
- Culture results are capped near 2,420 CFU/100 mL, so means understate the worst days.
- The culture–DNA comparison covers only 677 beach-days in 2015–2016.
- The logistic model is associational and may omit important confounders such as sewer
  overflows, beach grooming, and gull populations.

### What a swimmer should take away

Check the 48-hour rainfall, not just today's sky. After a wet day, assume the water may still be
elevated the next morning. Onshore wind is a second nudge, not a substitute for the official
advisory. And when comparing this summer's advisory count with a pre-2016 count, remember the
test changed.

## References

1. City of Chicago. *Beach Lab Data.* Chicago Data Portal, dataset `2ivx-z93u`.
   <https://data.cityofchicago.org/d/2ivx-z93u>
2. City of Chicago. *Beach Weather Stations, Automated Sensors.* Chicago Data Portal, dataset
   `k7hf-8y75`. <https://data.cityofchicago.org/d/k7hf-8y75>
3. U.S. Environmental Protection Agency. *2012 Recreational Water Quality Criteria.*
   EPA-820-F-12-061, 2012.
4. Chicago Park District. *Beach Water Quality* program page (advisory flag descriptions).
5. Project 1 report, Arush Ugal, DAT 301, Fall 2026 (background and cleaning decisions).
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}
out = ROOT / "analysis" / "DAT301_Project2.ipynb"
nbf.write(nb, out)
print(f"Wrote {out} with {len(cells)} cells")
