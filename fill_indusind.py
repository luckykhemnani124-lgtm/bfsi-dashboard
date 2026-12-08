import pandas as pd

BANK = "IndusInd Bank"
Q = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
     "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

# Figures from each quarter's IndusInd Bank "Investor Presentation" (slide names).
# The decks label the statements "Consolidated"; this is the bank itself (subsidiaries are immaterial).
DATA = {
    "NIM": ([4.25, 4.08, 3.93, 2.25, 3.46, 3.32, 3.52, 3.39, 3.57, 3.23],
            "Net Interest Margin: Key Components and Trend slide, reported (incl. one-offs)"),
    "GNPA": ([2.02, 2.11, 2.25, 3.13, 3.64, 3.60, 3.56, 3.43, 3.25, 2.73],
             "Key Highlights / Asset Quality: Gross NPA ratio, period end"),
    "NNPA": ([0.60, 0.64, 0.68, 0.95, 1.12, 1.04, 1.04, 1.00, 0.95, 0.83],
             "Key Highlights / Asset Quality: Net NPA ratio, period end"),
    "ROE": ([13.52, 8.11, 8.45, -14.12, 3.71, -2.68, 0.79, 3.63, 6.26, 7.37],
            "Key Ratios: Return on Equity, annualised, as reported (no adjusted figures)"),
}

# CASA = (CA + SA deposits) / total deposits, period end, Rs cr (Key Financial Highlights / Balance Sheet)
CASA_AMT = [(146134, 398513), (147944, 412397), (142818, 409438), (134789, 410862),
            (125006, 397144), (119771, 389600), (31416 + 87688, 393815),
            (35034 + 89899, 399931), (34620 + 87440, 414766), (36742 + 83024, 428832)]

# Credit growth = Advances at quarter end vs same quarter last year (Balance Sheet slide), Rs cr
ADV = [(347898, 301317), (357159, 315454), (366889, 327057), (345019, 343298),
       (333694, 347898), (325881, 357159), (317536, 366889), (315871, 345019),
       (326274, 333694), (363104, 325881)]

# Cost to income: printed in the decks through Q2FY26; later quarters computed as
# Operating Expenses / Total Income (same formula reproduces the printed figures), Rs cr
COST_PRINTED = [49.65, 52.21, 52.52, 113.07, 62.23, 66.22]
COST_CALC = [(3999, 6269), (3790, 6085), (3698, 6471), (3943, 6817)]

# P/B: book value per share = Net worth (Key Financial Highlights / Net Worth chart) / 77.9 cr shares
# (Capital Rs 779 cr / Rs 10 face value). Reproduces the printed BVPS of 797, 807, 832, 847.
NETWORTH = [63815, 63888, 65102, 62532, 62961, 62524, 62077, 62867, 64798, 65985]
SHARES_CR = 77.9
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
        put(metric, q, v, f"IndusInd {q} investor presentation, {note}")

for q, (c, d) in zip(Q, CASA_AMT):
    put("CASA", q, round(c / d * 100, 1),
        f"IndusInd {q} investor presentation: CASA (CA+SA) {c:,} / deposits {d:,} cr, period end, computed")

for q, (cur, ago) in zip(Q, ADV):
    put("Credit_growth", q, round((cur / ago - 1) * 100, 1),
        f"IndusInd {q} investor presentation, Balance Sheet: Advances {cur:,} vs {ago:,} cr, computed")

for q, v in zip(Q[:6], COST_PRINTED):
    put("Cost_to_income", q, v, f"IndusInd {q} investor presentation, Key Ratios: Cost to Income as printed")
for q, (opex, inc) in zip(Q[6:], COST_CALC):
    put("Cost_to_income", q, round(opex / inc * 100, 1),
        f"IndusInd {q} investor presentation, P&L: Opex {opex:,} / Total income {inc:,} cr, computed")

try:
    import yfinance as yf
    px = yf.Ticker("INDUSINDBK.NS").history(start="2024-06-01", end="2026-10-05",
                                            auto_adjust=False)["Close"]
    px.index = px.index.tz_localize(None)
    for q, nw, end in zip(Q, NETWORTH, QEND):
        bv = nw / SHARES_CR
        close = px[:end].iloc[-1]
        day = px[:end].index[-1].date()
        put("PB", q, round(close / bv, 2),
            f"Close Rs {close:.1f} on {day} (yfinance) / BVPS Rs {bv:.1f} (net worth Rs {nw:,} cr / {SHARES_CR} cr shares)")
        print(q, day, round(close, 1), round(bv, 1), round(close / bv, 2))
except Exception as e:
    print("PB skipped:", e)

df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[df.bank == BANK]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "IndusInd values filled")