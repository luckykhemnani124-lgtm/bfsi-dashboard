import pandas as pd

A = "HDFC Q1FY26 presentation"
B = "HDFC Q4FY26 presentation"
C = "HDFC Q2FY27 presentation"

# (metric, quarter, value, source)
rows = [
    # NIM on interest-earning assets, rounded chart values
    ("NIM", "Q1FY25", 3.7, f"{A} p.14: NIM (IEA), rounded"),
    ("NIM", "Q2FY25", 3.7, f"{A} p.14: NIM (IEA), rounded"),
    ("NIM", "Q3FY25", 3.6, f"{A} p.14: NIM (IEA), rounded"),
    ("NIM", "Q4FY25", 3.7, f"{A} p.14: NIM (IEA), rounded"),
    # GNPA / NNPA, rounded chart values (Q1FY26 GNPA exact from text)
    ("GNPA", "Q1FY25", 1.3, f"{A} p.18, rounded"),
    ("GNPA", "Q2FY25", 1.4, f"{A} p.18, rounded"),
    ("GNPA", "Q3FY25", 1.4, f"{A} p.18, rounded"),
    ("GNPA", "Q4FY25", 1.3, f"{A} p.18, rounded"),
    ("GNPA", "Q1FY26", 1.40, f"{A} p.2"),
    ("NNPA", "Q1FY25", 0.4, f"{A} p.18, rounded"),
    ("NNPA", "Q2FY25", 0.4, f"{A} p.18, rounded"),
    ("NNPA", "Q3FY25", 0.5, f"{A} p.18, rounded"),
    ("NNPA", "Q4FY25", 0.4, f"{A} p.18, rounded"),
    ("NNPA", "Q1FY26", 0.5, f"{A} p.18, rounded"),
    # CASA computed (CA+SA)/EOP deposits; Q2/Q3FY25 deposits only given to 0.1 tn
    ("CASA", "Q1FY25", 36.3, f"{A} p.10, p.6: (2,673+5,964)/23,791 computed"),
    ("CASA", "Q2FY25", 35.3, f"{A} p.10, p.37: (2,754+6,081)/25.0tn computed, +/-0.1"),
    ("CASA", "Q3FY25", 34.1, f"{A} p.10, p.37: (2,671+6,056)/25.6tn computed, +/-0.1"),
    ("CASA", "Q4FY25", 34.8, f"{A} p.10, p.6: (3,141+6,305)/27,147 computed"),
    # ROE
    ("ROE", "Q1FY26", 14.1, f"{A} p.5: adjusted for transaction gains and provisions (reported 14.7)"),
    ("ROE", "Q4FY26", 14.1, f"{B} p.2"),
    # Credit growth: gross advances EOP YoY
    ("Credit_growth", "Q1FY26", 6.7, f"{A} p.2: gross advances EOP YoY"),
    ("Credit_growth", "Q4FY26", 12.0, f"{B} p.2: gross advances EOP YoY"),
    ("Credit_growth", "Q1FY27", 15.4, f"{C} p.10 and {A} p.11: computed 30,608/26,532-1"),
    # Cost to income (core, excl. transaction gains)
    ("Cost_to_income", "Q1FY25", 41.0, f"{A} p.17: reported"),
    ("Cost_to_income", "Q2FY25", 40.6, f"{A} p.17: reported"),
    ("Cost_to_income", "Q3FY25", 40.6, f"{A} p.17: reported"),
    ("Cost_to_income", "Q4FY25", 39.8, f"{A} p.17: reported"),
]

df = pd.read_csv("data/bfsi_metrics.csv", dtype={"value": "float64", "source": "object"})
added = skipped = 0
for metric, q, v, src in rows:
    m = (df.bank == "HDFC Bank") & (df.quarter == q) & (df.metric == metric)
    if df.loc[m, "value"].notna().any():
        skipped += 1
        continue
    df.loc[m, "value"] = v
    df.loc[m, "source"] = src
    added += 1
df.to_csv("data/bfsi_metrics.csv", index=False)
h = df[(df.bank == "HDFC Bank") & (df.metric != "PB")]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "HDFC values filled (PB excluded)")