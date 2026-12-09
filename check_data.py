import pandas as pd

df = pd.read_csv("data/bfsi_metrics.csv")
QS = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
      "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Plausible ranges for an Indian bank (low, high). Outside = flagged for a look, not necessarily wrong.
RANGE = {"NIM": (2, 9), "GNPA": (0.5, 8), "NNPA": (0, 3), "CASA": (20, 55),
         "ROE": (-20, 25), "Credit_growth": (-15, 35), "Cost_to_income": (35, 120), "PB": (0.6, 5)}
JUMP = {"NIM": 0.8, "GNPA": 0.8, "NNPA": 0.4, "CASA": 4, "ROE": 6,
        "Credit_growth": 8, "Cost_to_income": 8, "PB": 0.5}

print("=== 1. Blank cells ===")
blank = df[df.value.isna()]
print(blank[["bank", "quarter", "metric"]].to_string(index=False) if len(blank) else "none")

print("\n=== 2. Values outside the plausible range ===")
bad = 0
for _, r in df.dropna(subset=["value"]).iterrows():
    lo, hi = RANGE[r.metric]
    if not lo <= r.value <= hi:
        print(f"{r.bank:22s} {r.quarter} {r.metric:15s} {r.value}")
        bad += 1
print("none" if bad == 0 else f"{bad} flagged")

print("\n=== 3. Big quarter-to-quarter moves ===")
moves = 0
for (bank, metric), g in df.groupby(["bank", "metric"]):
    g = g.set_index("quarter").reindex(QS).value
    d = g.diff().abs()
    for q in d[d > JUMP[metric]].index:
        print(f"{bank:22s} {metric:15s} {q}: {g.shift(1)[q]} -> {g[q]}")
        moves += 1
print("none" if moves == 0 else f"{moves} flagged")

print("\n=== 4. P/B by bank and quarter ===")
pb = df[df.metric == "PB"].pivot(index="bank", columns="quarter", values="value")[QS]
print(pb.round(2).to_string())