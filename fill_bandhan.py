import pandas as pd

BANK = "Bandhan Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Figures from each quarter's Bandhan Bank "Investor Presentation" (slide names).
# Bandhan prints its ratios to one decimal place, so these carry one-decimal precision.
DATA = {
    "NIM": ([7.6, 7.4, 6.9, 6.7, 6.4, 5.8, 5.9, 6.2, 6.2, 6.1],
            "Key Financial Highlights / Key Highlights: NIM (annualised), quarter"),
    "GNPA": ([4.2, 4.7, 4.7, 4.7, 5.0, 5.0, 3.3, 3.3, 3.1, 3.1],
             "Key Financial Highlights / NPA slide: Gross NPA ratio, period end"),
    "NNPA": ([1.1, 1.3, 1.3, 1.3, 1.4, 1.4, 1.0, 1.0, 0.9, 0.9],
             "Key Financial Highlights / NPA slide: Net NPA ratio, period end"),
    "CASA": ([33.4, 33.2, 31.7, 31.4, 27.1, 28.0, 27.3, 29.3, 29.4, 26.7],
             "Key Financial Highlights / Liabilities Profile: CASA ratio, period end"),
    "ROE": ([18.8, 15.8, 7.0, 5.2, 5.9, 1.8, 3.2, 8.5, 7.7, 9.3],
            "Key Financial Highlights / Financial Performance: ROE (annualised), quarter"),
    # Deck headline "Cost/Income" in Q4FY25 is the full-year figure; the quarter (54.5) is from the chart.
    "Cost_to_income": ([45.1, 47.6, 48.5, 54.5, 52.1, 58.2, 57.2, 59.6, 61.5, 57.5],
                       "Financial Performance slide: Cost to Income ratio, quarter"),
}

# Credit growth = Gross Advances (incl. PTC) YoY. Q1FY25-Q4FY25 as printed in the decks (21.8, 21.4, 13.9, 9.8);
# Q1FY26 onwards computed from the Gross Advances Mix slides, Rs bn (current, year-ago).
CG_PRINTED = [21.8, 21.4, 13.9, 9.8]
ADV = [(1336.2, 1256.2), (1400.4, 1306.5), (1452.2, 1320.2), (1542.3, 1369.9),
       (1555.6, 1336.2), (1583.7, 1400.4)]

# P/B: book value per share = Shareholder Funds (balance sheet) / 1.611 bn shares
# (Capital Rs 16.1 bn / Rs 10 face value). Shareholder Funds in Rs bn.
SHARE_FUNDS = [230.1, 237.1, 242.6, 246.1, 250.1, 248.7, 250.9, 255.7, 261.7, 264.7]
SHARES_BN = 1.611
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
        put(metric, q, v, f"Bandhan {q} investor presentation, {note}")

for q, v in zip(Q[:4], CG_PRINTED):
    put("Credit_growth", q, v, f"Bandhan {q} investor presentation, Key Highlights: gross advances YoY as printed")
for q, (cur, ago) in zip(Q[4:], ADV):
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"Bandhan {q} investor presentation, Gross Advances Mix: Rs {cur:,} bn vs {ago:,} bn year ago, computed")

try:
    import yfinance as yf
    px = yf.Ticker("BANDHANBNK.NS").history(start="2024-06-01", end="2026-10-05",
                                            auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, sf, end in zip(Q, SHARE_FUNDS, QEND):
        bv = sf / SHARES_BN
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance) / BVPS Rs {bv:.1f} (Shareholder Funds Rs {sf} bn / {SHARES_BN} bn shares)")
        print(q, day, round(close, 1), round(bv, 1), round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "Bandhan values filled")