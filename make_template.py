import itertools
import pandas as pd

banks = {
    "HDFC Bank": "HDFCBANK.NS", "ICICI Bank": "ICICIBANK.NS",
    "Kotak Mahindra Bank": "KOTAKBANK.NS", "Axis Bank": "AXISBANK.NS",
    "SBI": "SBIN.NS", "IndusInd Bank": "INDUSINDBK.NS",
    "Bandhan Bank": "BANDHANBNK.NS", "Federal Bank": "FEDERALBNK.NS",
}
quarters = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
            "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]
metrics = ["NIM", "GNPA", "NNPA", "CASA", "ROE",
           "Credit_growth", "Cost_to_income", "PB"]

rows = [
    {"bank": b, "ticker": t, "quarter": q, "metric": m, "value": "", "source": ""}
    for (b, t), q, m in itertools.product(banks.items(), quarters, metrics)
]
pd.DataFrame(rows).to_csv("data/bfsi_metrics.csv", index=False)
print(len(rows), "rows written")