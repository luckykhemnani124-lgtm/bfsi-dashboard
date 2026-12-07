import pandas as pd

P = "HDFC Q2FY27 presentation"
Q = ["Q1FY26", "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]

def series(*vals):
    return {q: v for q, v in zip(Q, vals) if v is not None}

data = {
    "NIM": (series(3.5, 3.4, 3.5, 3.5, 3.4, 3.32),
            f"{P} p.14, p.3: NIM on interest-earning assets (standalone)"),
    "GNPA": (series(None, 1.2, 1.2, 1.15, 1.17, 1.11),
             f"{P} p.18 (rounded), p.19 (bps) for Q4FY26-Q2FY27"),
    "NNPA": (series(None, 0.4, 0.4, 0.4, 0.4, 0.37),
             f"{P} p.18 (rounded), p.42 for Q2FY27"),
    "CASA": (series(33.9, 33.9, 33.6, 34.1, 32.3, 31.6),
             f"{P} p.9 and p.7: computed (CA+SA)/EOP deposits; bank shows rounded 34/34/34/34/32/32"),
    "ROE": (series(None, None, None, None, 13.8, 13.5),
            f"{P} p.30 and p.2"),
    "Credit_growth": (series(None, None, None, None, None, 16.3),
                      f"{P} p.10: gross advances EOP YoY"),
    "Cost_to_income": (series(39.6, 39.2, 39.2, 39.9, 39.2, 39.1),
                       f"{P} p.17: reported; Q1FY26 excludes transaction gains"),
}

df = pd.read_csv("data/bfsi_metrics.csv", dtype={"value": "float64", "source": "object"})
for metric, (vals, src) in data.items():
    for q, v in vals.items():
        m = (df.bank == "HDFC Bank") & (df.quarter == q) & (df.metric == metric)
        df.loc[m, "value"] = v
        df.loc[m, "source"] = src
df.to_csv("data/bfsi_metrics.csv", index=False)
print(df[df.bank == "HDFC Bank"].value.notna().sum(), "HDFC values filled")