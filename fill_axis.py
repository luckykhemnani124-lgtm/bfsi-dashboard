import pandas as pd

BANK = "Axis Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Standalone figures from each quarter's Axis Bank "Investor Presentation" (slide names).
DATA = {
    "NIM": ([4.05, 3.99, 3.93, 3.97, 3.80, 3.73, 3.64, 3.62, 3.46, 3.36],
            "Financial Performance slide: Net Interest Margin, quarterly"),
    "GNPA": ([1.54, 1.44, 1.46, 1.28, 1.57, 1.46, 1.40, 1.23, 1.28, 1.16],
             "Key Ratios: Gross NPA ratio"),
    "NNPA": ([0.34, 0.34, 0.35, 0.33, 0.45, 0.44, 0.42, 0.37, 0.39, 0.35],
             "Key Ratios: Net NPA ratio"),
    "ROE": ([16.26, 17.58, 15.37, 16.98, 13.14, 11.06, 13.68, 14.74, 14.16, 13.30],
            "Standalone P&L: Return on Equity (annualized, quarter)"),
}

# CASA = (savings + current deposits) / total deposits, period end, from the Balance Sheet slide.
# Q1FY25 and Q2FY25 use the year-ago column of the Q1FY26 / Q2FY26 decks.
CASA_AMT = [(444479, 1062484), (441053, 1086744), None, (478188, 1172952), (468166, 1161615),
            (479007, 1203487), None, (528912, 1335834), (521698, 1372936), (529539, 1452066)]
# Q3 decks print only a rounded month-end CASA ratio (39%), no CASA rupee amount.
CASA_ROUNDED = {"Q3FY25": 39.0, "Q3FY26": 39.0}

# Credit growth = Net Advances at quarter end vs same quarter last year (Balance Sheet slide), Rs cr
ADV = [(980092, 858511), (999979, 897347), (1014564, 932286), (1040811, 965068),
       (1059724, 980092), (1116703, 999979), (1159052, 1014564), (1233570, 1040811),
       (1261557, 1059724), (1373727, 1116703)]

# Cost to income = Operating Expenses / Operating Revenue (standalone P&L), Rs cr
COST = [(9125, 19232), (9493, 20205), (9044, 19578), (9838, 20590), (9303, 20818),
        (9957, 20369), (9637, 20512), (10466, 20480), (9722, 21382), (10819, 21902)]

# Standalone Book Value per share (Rs) from Key Ratios
BVPS = [511, 532, 553, 577, 596, 612, 634, 657, 681, 703]
QEND = ["2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30",
        "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]

df = pd.read_csv("data/bfsi_metrics.csv", dtype={"value": "float64", "source": "object"})
added = skipped = 0

def put(metric, q, v, src):
    global added, skipped
    m = (df.bank == BANK) & (df.quarter == q) & (df.metric == metric)
    if df.loc[m, "value"].notna().any():
        skipped += 1
        return
    df.loc[m, "value"] = v
    df.loc[m, "source"] = src
    added += 1

for metric, (vals, note) in DATA.items():
    for q, v in zip(Q, vals):
        put(metric, q, v, f"Axis {q} investor presentation, {note}")

for q, pair in zip(Q, CASA_AMT):
    if pair:
        c, d = pair
        put("CASA", q, round(c / d * 100, 1),
            f"Axis investor presentation, Balance Sheet: CASA {c:,} / deposits {d:,} cr, period end, computed")
    else:
        put("CASA", q, CASA_ROUNDED[q],
            f"Axis {q} investor presentation, CASA ratio (MEB) as printed, rounded to whole %")

for q, (cur, ago) in zip(Q, ADV):
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"Axis {q} investor presentation, Balance Sheet: Net Advances {cur:,} vs {ago:,} cr, computed")

for q, (opex, rev) in zip(Q, COST):
    put("Cost_to_income", q, round(opex / rev * 100, 1),
        f"Axis {q} investor presentation, Financial Performance: Opex {opex:,} / Operating revenue {rev:,} cr, computed")

try:
    import yfinance as yf
    px = yf.Ticker("AXISBANK.NS").history(start="2024-06-01", end="2026-10-05",
                                          auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, bv, end in zip(Q, BVPS, QEND):
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance) / standalone BVPS Rs {bv} (Axis {q} investor presentation, Key Ratios)")
        print(q, day, round(close, 1), bv, round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "Axis values filled")