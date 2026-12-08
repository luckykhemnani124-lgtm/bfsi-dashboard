import pandas as pd

BANK = "Kotak Mahindra Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# All Bank (standalone) figures from each quarter's Kotak "Investor Presentation" (slide names).
DATA = {
    "NIM": ([5.02, 4.91, 4.93, 4.97, 4.65, 4.54, 4.54, 4.67, 4.53, 4.31],
            "Financial Health Indicators / Key Updates: NIM, quarterly"),
    "GNPA": ([1.39, 1.49, 1.50, 1.42, 1.48, 1.39, 1.30, 1.20, 1.18, 1.04],
             "Asset Quality slide: GNPA (%)"),
    "NNPA": ([0.35, 0.43, 0.41, 0.31, 0.34, 0.32, 0.31, 0.25, 0.27, 0.24],
             "Asset Quality slide: NNPA (%)"),
    "CASA": ([43.4, 43.6, 42.3, 43.0, 40.9, 42.3, 41.3, 43.3, 40.3, 38.2],
             "Balance Sheet slide: CASA ratio"),
    "ROE": ([13.91, 12.23, 11.63, 12.42, 10.94, 10.38, 10.68, 12.27, 11.98, 11.65],
            "Bank P&L slide: ROE as reported for the quarter (Q1FY25 excl. KGI divestment gain)"),
    "Cost_to_income": ([46.2, 47.5, 47.2, 47.7, 46.2, 46.8, 48.3, 46.7, 45.6, 45.2],
                       "Financial Health Indicators: cost to income (Q1FY25 excl. KGI divestment gain)"),
}
# Credit growth = Advances (A) at quarter end vs same quarter last year (Loan book slide), Rs cr
ADV = [(405957, 337031), (419108, 357012), (433386, 372464), (444316, 391729),
       (458950, 405957), (478909, 419108), (499013, 433386), (514255, 444316),
       (527610, 458950), (582855, 478909)]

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
        put(metric, q, v, f"Kotak {q} investor presentation, {note}")
for q, (cur, ago) in zip(Q, ADV):
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"Kotak {q} investor presentation, Loan book slide: Advances (A) {cur:,} vs {ago:,} cr, computed")

# P/B: Kotak's decks give only consolidated book value/share, so standalone book value is
# derived: Bank networth (Group networth slide) / shares. Shares (post 5-for-1 split, Jan 2026)
# = Group networth 194,706 cr (Sep'26) / consolidated BVPS Rs 196 = 993.4 cr shares.
SHARES_CR = 194706 / 196
BANK_NW = [106308, 110646, 114870, 117146, 123428, 125157, 130963, 135199, 140924, 145984]
QEND = ["2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30",
        "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]
try:
    import yfinance as yf
    px = yf.Ticker("KOTAKBANK.NS").history(start="2024-06-01", end="2026-10-05",
                                           auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, nw, end in zip(Q, BANK_NW, QEND):
        bv = nw / SHARES_CR
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance, split-adjusted) / derived standalone BVPS Rs {bv:.1f} "
            f"(Bank networth Rs {nw:,} cr / {SHARES_CR:.1f} cr shares)")
        print(q, day, round(close, 1), round(bv, 1), round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "Kotak values filled")