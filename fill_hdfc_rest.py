import pandas as pd

# (metric, quarter, value, source)
rows = [
    ("ROE", "Q1FY25", 15.0, "HDFC Q1FY25 presentation p.2: reported"),
    ("ROE", "Q2FY25", 14.7, "HDFC Q2FY25 presentation p.2: reported"),
    ("ROE", "Q3FY25", 14.1, "HDFC Q3FY25 presentation p.2: reported"),
    ("ROE", "Q4FY25", 14.4, "HDFC Q4FY25 presentation p.2: reported"),
    ("ROE", "Q2FY26", 14.4, "HDFC Q2FY26 presentation p.2: reported"),
    ("ROE", "Q3FY26", 13.9, "HDFC Q3FY26 presentation p.2: reported"),
    ("Credit_growth", "Q2FY25", 7.0, "HDFC Q2FY25 presentation p.10: gross advances EOP YoY"),
    ("Credit_growth", "Q3FY25", 3.0, "HDFC Q3FY25 presentation p.11: gross advances EOP YoY"),
    ("Credit_growth", "Q4FY25", 5.4, "HDFC Q4FY25 presentation p.11: gross advances EOP YoY"),
    ("Credit_growth", "Q2FY26", 9.9, "HDFC Q2FY26 presentation p.2, p.10: gross advances EOP YoY"),
    ("Credit_growth", "Q3FY26", 11.9, "HDFC Q3FY26 presentation p.2, p.10: gross advances EOP YoY"),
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
h = df[df.bank == "HDFC Bank"]
print(added, "added,", skipped, "already filled")
print(h.value.notna().sum(), "of", len(h), "HDFC values filled")
print("Still blank:", h[h.value.isna()][["quarter", "metric"]].values.tolist())