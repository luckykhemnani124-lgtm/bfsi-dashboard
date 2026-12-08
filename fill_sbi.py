import pandas as pd

BANK = "SBI"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Whole Bank (standalone, "SBI Solo") figures from each quarter's SBI "Analyst Presentation".
DATA = {
    "NIM": ([3.22, 3.14, 3.01, 3.00, 2.90, 2.97, 2.99, 2.81, 2.86, 2.94],
            "Financial Performance slide: NIM (Whole Bank), quarter"),
    "GNPA": ([2.21, 2.13, 2.07, 1.82, 1.83, 1.73, 1.57, 1.49, 1.47, 1.39],
             "Asset Quality: Gross NPA ratio, period end"),
    "NNPA": ([0.57, 0.53, 0.53, 0.47, 0.47, 0.42, 0.39, 0.39, 0.38, 0.36],
             "Asset Quality: Net NPA ratio, period end"),
    "Cost_to_income": ([49.42, 48.51, 55.13, 53.29, 47.71, 49.28, 48.29, 55.09, 46.71, 49.82],
                       "Financial Performance slide: Cost to Income ratio, quarter"),
    # SBI prints a quarterly ROE only for Q1 (the other quarters show half-year / 9M / full-year only).
    # Blank = not disclosed for the quarter; nothing is estimated.
    "ROE": ([20.98, None, None, None, 19.70, None, None, None, 17.87, None],
            "Financial Performance slide: ROE (annualised), quarter as printed"),
}

# CASA ratio (domestic, period end) as printed on the Balance Sheet slide. SBI prints it for the
# current and year-ago quarter, so FY25 values come from the year-ago side of the FY26 decks.
CASA = [40.70, 40.03, 39.20, 39.97, 39.36, 39.63, 39.13, 39.46, 39.24, 38.32]
CASA_SRC = ["Q1FY26", "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY26", "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Credit growth = Gross Advances (Whole Bank) at quarter end vs same quarter last year, Rs cr
ADV = [(3812087, 3303731), (3920719, 3411252), (4067752, 3584252), (4220703, 3767535),
       (4254516, 3812087), (4419674, 3920719), (4683508, 4067752), (4932627, 4220703),
       (5047222, 4254516), (5208344, 4419674)]

# P/B: the decks give no quarterly book value per share. Book value is derived as
# (Capital + Reserves and Surplus, SBI SOLO balance sheet) / shares. Capital is Rs 1 face value,
# so Capital in Rs cr = shares in crore (892 until the July 2025 QIP, 923 after).
RESERVES = [396496, 418667, 434514, 440270, 469302, 517136, 539097, 543519, 565908, 598663]
SHARES_CR = [892, 892, 892, 892, 892, 923, 923, 923, 923, 923]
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
        if v is None:
            continue
        put(metric, q, v, f"SBI {q} analyst presentation, {note}")

for q, v, s in zip(Q, CASA, CASA_SRC):
    put("CASA", q, v, f"SBI {s} analyst presentation, Balance Sheet slide: CASA ratio at {q} quarter end (domestic)")

for q, (cur, ago) in zip(Q, ADV):
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"SBI {q} analyst presentation, Balance Sheet slide: Gross Advances {cur:,} vs {ago:,} cr, computed")

try:
    import yfinance as yf
    px = yf.Ticker("SBIN.NS").history(start="2024-06-01", end="2026-10-05",
                                      auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, res, sh, end in zip(Q, RESERVES, SHARES_CR, QEND):
        bv = (res + sh) / sh
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance) / derived standalone BVPS Rs {bv:.1f} "
            f"((Capital {sh} + Reserves {res:,} cr) / {sh} cr shares, SBI Solo balance sheet)")
        print(q, day, round(close, 1), round(bv, 1), round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "SBI values filled")
print("Still blank:", sorted(set(zip(h[h.value.isna()].quarter, h[h.value.isna()].metric))))