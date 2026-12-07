import pandas as pd
import yfinance as yf

# Standalone book value per share, Rs, bonus-adjusted (HDFC Q2FY27 presentation p.31)
BVPS = {"Q1FY25": 301, "Q2FY25": 304, "Q3FY25": 316, "Q4FY25": 328,
        "Q1FY26": 341, "Q2FY26": 340, "Q3FY26": 353, "Q4FY26": 366,
        "Q1FY27": 379, "Q2FY27": 379}
QEND = {"Q1FY25": "2024-06-30", "Q2FY25": "2024-09-30", "Q3FY25": "2024-12-31",
        "Q4FY25": "2025-03-31", "Q1FY26": "2025-06-30", "Q2FY26": "2025-09-30",
        "Q3FY26": "2025-12-31", "Q4FY26": "2026-03-31", "Q1FY27": "2026-06-30",
        "Q2FY27": "2026-09-30"}

px = yf.Ticker("HDFCBANK.NS").history(start="2024-06-01", end="2026-10-05", auto_adjust=False)["Close"]
px.index = px.index.tz_localize(None)

df = pd.read_csv("data/bfsi_metrics.csv", dtype={"value": "float64", "source": "object"})
for q, bv in BVPS.items():
    close = px[:QEND[q]].iloc[-1]
    day = px[:QEND[q]].index[-1].date()
    m = (df.bank == "HDFC Bank") & (df.quarter == q) & (df.metric == "PB")
    df.loc[m, "value"] = round(close / bv, 2)
    df.loc[m, "source"] = (f"Close Rs {close:.1f} on {day} (yfinance, split-adjusted) / "
                           f"standalone BVPS Rs {bv} (HDFC Q2FY27 presentation p.31)")
    print(q, day, round(close, 1), bv, round(close / bv, 2))
df.to_csv("data/bfsi_metrics.csv", index=False)