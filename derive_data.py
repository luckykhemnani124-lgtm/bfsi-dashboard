import pandas as pd

QS = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
      "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]
METRICS = ["NIM", "GNPA", "NNPA", "CASA", "ROE", "Credit_growth", "Cost_to_income", "PB"]
# Rank direction: True = higher is better. PB is a valuation, so it is not part of the quality score.
HIGHER_BETTER = {"NIM": True, "CASA": True, "ROE": True, "Credit_growth": True,
                 "GNPA": False, "NNPA": False, "Cost_to_income": False}

df = pd.read_csv("data/bfsi_metrics.csv")
wide = df.pivot_table(index=["bank", "quarter"], columns="metric", values="value")[METRICS]
wide = wide.reset_index()
wide["quarter"] = pd.Categorical(wide["quarter"], QS, ordered=True)
wide = wide.sort_values(["bank", "quarter"]).reset_index(drop=True)

# Quarter-on-quarter and year-on-year changes (percentage points for ratios, x for P/B)
for m in METRICS:
    wide[m + "_qoq"] = wide.groupby("bank")[m].diff(1).round(2)
    wide[m + "_yoy"] = wide.groupby("bank")[m].diff(4).round(2)

# Rank within each quarter (1 = best). Blanks are left unranked, not guessed.
for m, hb in HIGHER_BETTER.items():
    wide[m + "_rank"] = wide.groupby("quarter", observed=True)[m].rank(ascending=not hb, method="min")
rank_cols = [m + "_rank" for m in HIGHER_BETTER]
# Equal-weight average rank over the metrics a bank actually has that quarter (lower = better)
wide["avg_rank"] = wide[rank_cols].mean(axis=1).round(2)
wide["n_ranked"] = wide[rank_cols].notna().sum(axis=1)
wide["overall_rank"] = wide.groupby("quarter", observed=True)["avg_rank"].rank(method="min")

wide.to_csv("data/bfsi_wide.csv", index=False)
print("Saved data/bfsi_wide.csv:", wide.shape[0], "rows,", wide.shape[1], "columns\n")

for q in ["Q2FY26", "Q2FY27"]:
    s = wide[wide.quarter == q].sort_values("avg_rank")
    print(f"=== Scorecard {q} (average rank across 7 metrics, 1 = best) ===")
    print(s[["bank", "avg_rank", "n_ranked", "NIM", "GNPA", "ROE", "CASA", "Credit_growth", "Cost_to_income", "PB"]]
          .to_string(index=False))
    print()