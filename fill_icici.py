import pandas as pd

BANK = "ICICI Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# metric: (10 values in quarter order, source note). All standalone, from each quarter's
# ICICI "Performance review" presentation (slide names, because page numbers shift).
DATA = {
    "NIM": ([4.36, 4.27, 4.25, 4.41, 4.34, 4.30, 4.30, 4.32, 4.36, 4.18],
            "Key ratios slide: net interest margin, quarterly, annualised"),
    "GNPA": ([2.15, 1.97, 1.96, 1.67, 1.67, 1.58, 1.53, 1.40, 1.38, 1.20],
             "NPA trends slide: gross NPA ratio at quarter end"),
    "NNPA": ([0.43, 0.42, 0.42, 0.39, 0.41, 0.39, 0.37, 0.33, 0.35, 0.30],
             "NPA trends slide: net NPA ratio at quarter end"),
    "CASA": ([40.9, 40.6, 40.5, 41.8, 41.2, 40.9, 40.2, 41.4, 39.5, 36.1],
             "Deposits slide: CASA share of period-end total deposits"),
    "ROE": ([18.0, 18.1, 17.6, 18.2, 17.1, 16.0, 14.3, 16.6, 17.1, 16.6],
            "Key ratios slide: standalone return on equity"),
    "Credit_growth": ([15.7, 15.0, 13.9, 13.3, 11.5, 10.3, 11.5, 15.8, 19.6, 30.0],
                      "Loan portfolio slide: total advances, period end, y-o-y"),
    "Cost_to_income": ([39.7, 38.6, 38.5, 37.9, 37.8, 40.6, 40.8, 39.9, 38.1, 38.4],
                       "Key ratios slide: cost-to-income"),
}

df = pd.read_csv("data/bfsi_metrics.csv", dtype={"value": "float64", "source": "object"})
added = skipped = 0
for metric, (vals, note) in DATA.items():
    for q, v in zip(Q, vals):
        m = (df.bank == BANK) & (df.quarter == q) & (df.metric == metric)
        if df.loc[m, "value"].notna().any():
            skipped += 1
            continue
        df.loc[m, "value"] = v
        df.loc[m, "source"] = f"ICICI {q} performance review, {note}"
        added += 1

# P/B = quarter-end close / standalone book value per share (Key ratios slide)
BVPS = [361.0, 368.3, 384.8, 410.1, 429.3, 436.0, 451.9, 471.2, 492.8, 502.3]
QEND = ["2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30",
        "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]
try:
    import yfinance as yf
    px = yf.Ticker("ICICIBANK.NS").history(start="2024-06-01", end="2026-10-05",
                                           auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, bv, end in zip(Q, BVPS, QEND):
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        m = (df.bank == BANK) & (df.quarter == q) & (df.metric == "PB")
        if df.loc[m, "value"].notna().any():
            skipped += 1
            continue
        df.loc[m, "value"] = round(close / bv, 2)
        df.loc[m, "source"] = (f"Close Rs {close:.1f} on {day} (yfinance) / standalone BVPS Rs {bv} "
                               f"(ICICI {q} performance review, Key ratios slide)")
        added += 1
        print(q, day, round(close, 1), bv, round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "ICICI values filled")