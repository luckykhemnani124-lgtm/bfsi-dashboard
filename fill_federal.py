import pandas as pd

BANK = "Federal Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Figures from each quarter's Federal Bank "Investor Presentation" (slide names).
DATA = {
    "NIM": ([3.16, 3.12, 3.11, 3.12, 2.94, 3.06, 3.18, 3.74, 3.33, 3.32],
            "Key Highlights / Key ratios: NIM (annualised), quarter, as reported"),
    "GNPA": ([2.11, 2.09, 1.95, 1.84, 1.91, 1.83, 1.72, 1.62, 1.52, 1.32],
             "Asset quality: GNPA (%), period end"),
    "NNPA": ([0.60, 0.57, 0.49, 0.44, 0.48, 0.48, 0.42, 0.20, 0.18, 0.17],
             "Asset quality / Key Indicators: Net NPA (%), period end"),
    "CASA": ([29.27, 30.07, 30.16, 30.23, 30.35, 31.01, 32.07, 32.94, 32.23, 32.04],
             "Deposits: CA, SA & CASA End Period slide, CASA ratio (%)"),
    "ROE": ([13.64, 13.65, 12.00, 12.82, 10.30, 11.01, 11.68, 13.69, 12.01, 13.57],
            "Key Indicators: ROE (%, annualised), as reported"),
    "Cost_to_income": ([53.20, 53.01, 53.12, 56.69, 54.89, 54.04, 53.92, 47.28, 52.50, 52.08],
                       "Key Indicators / Key ratios: Cost to income (%), quarter, as reported"),
}

# Credit growth = Net Advances at quarter end vs same quarter last year (Balance Sheet slide), Rs cr.
# Q3FY25: the Dec-23 net advances figure is not in the deck, so the YoY uses Gross Advances
# (2,33,749 vs 2,02,475 cr) from the Credit portfolio slide, and the source cell says so.
ADV = [(220807, 183487), (230312, 192817), (233749, 202475), (234836, 209403),
       (241204, 220807), (244657, 230312), (255569, 230370), (264594, 234836),
       (277498, 241204), (298226, 244657)]
ADV_NOTE = {"Q3FY25": "Gross Advances (net advances for Dec-23 not given in the deck)"}

# Book value per share (Rs) as printed in Key Indicators
BVPS = [123.80, 126.86, 130.69, 134.87, 138.35, 141.58, 145.76, 157.00, 161.87, 166.32]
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
        put(metric, q, v, f"Federal {q} investor presentation, {note}")

for q, (cur, ago) in zip(Q, ADV):
    what = ADV_NOTE.get(q, "Net Advances")
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"Federal {q} investor presentation: {what} {cur:,} vs {ago:,} cr year ago, computed")

try:
    import yfinance as yf
    px = yf.Ticker("FEDERALBNK.NS").history(start="2024-06-01", end="2026-10-05",
                                            auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, bv, end in zip(Q, BVPS, QEND):
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance) / BVPS Rs {bv} (Federal {q} investor presentation, Key Indicators)")
        print(q, day, round(close, 1), bv, round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "Federal values filled")