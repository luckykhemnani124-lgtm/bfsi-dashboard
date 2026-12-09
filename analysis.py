import pandas as pd

w = pd.read_csv("data/bfsi_wide.csv")
NOW, YAGO = "Q2FY27", "Q2FY26"
LAST4 = ["Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]
now = w[w.quarter == NOW].set_index("bank")
ago = w[w.quarter == YAGO].set_index("bank")

def show(title, df):
    print("\n" + "=" * 8, title, "=" * 8)
    print(df.round(2).to_string())

# 1. Overall ranking, one year apart (average rank over the 7 operating metrics, 1 = best)
t = pd.DataFrame({"avg_rank_" + YAGO: ago.avg_rank, "avg_rank_" + NOW: now.avg_rank})
t["place_" + YAGO] = ago.avg_rank.rank(method="min")
t["place_" + NOW] = now.avg_rank.rank(method="min")
t["places_gained"] = t["place_" + YAGO] - t["place_" + NOW]
show("1. Overall ranking: who moved up or down", t.sort_values("avg_rank_" + NOW))

# 2-4. Year-on-year change in CASA, NIM and GNPA (percentage points)
for m, label in [("CASA", "2. CASA ratio"), ("NIM", "3. Net interest margin"), ("GNPA", "4. Gross NPA ratio")]:
    t = pd.DataFrame({YAGO: ago[m], NOW: now[m]})
    t["change_pp"] = t[NOW] - t[YAGO]
    show(label + f": {YAGO} vs {NOW}", t.sort_values("change_pp"))
    print(f"-> fell at {(t.change_pp < 0).sum()} of {t.change_pp.notna().sum()} banks")

# 5. Credit growth, one year apart
t = pd.DataFrame({YAGO: ago.Credit_growth, NOW: now.Credit_growth})
t["change_pp"] = t[NOW] - t[YAGO]
show(f"5. Credit growth (YoY %): {YAGO} vs {NOW}", t.sort_values(NOW, ascending=False))

# 6. Valuation vs profitability: P/B against average ROE of the last 4 quarters.
roe = w[w.quarter.isin(LAST4)].groupby("bank").ROE.agg(["mean", "count"])
t = pd.DataFrame({"PB_" + NOW: now.PB, "avg_ROE_4q": roe["mean"], "ROE_quarters_available": roe["count"]})
t["PB_per_ROE_point"] = t["PB_" + NOW] / t["avg_ROE_4q"]
show("6. Valuation vs profitability", t.sort_values("PB_" + NOW, ascending=False))
ok = t[t.ROE_quarters_available == 4]
print(f"-> correlation of P/B with average ROE across the {len(ok)} banks with 4 quarters of ROE "
      f"(SBI excluded, ROE not published quarterly): {ok['PB_' + NOW].corr(ok.avg_ROE_4q):.2f}")