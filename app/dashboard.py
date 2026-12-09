from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="BFSI Peer Dashboard", layout="wide")

DATA = Path(__file__).resolve().parent.parent / "data" / "bfsi_wide.csv"
QUARTERS = ["Q1FY25", "Q2FY25", "Q3FY25", "Q4FY25", "Q1FY26",
            "Q2FY26", "Q3FY26", "Q4FY26", "Q1FY27", "Q2FY27"]
LABELS = {"NIM": "Net interest margin (%)", "GNPA": "Gross NPA (%)", "NNPA": "Net NPA (%)",
          "CASA": "CASA ratio (%)", "ROE": "Return on equity (%)",
          "Credit_growth": "Credit growth, YoY (%)", "Cost_to_income": "Cost-to-income (%)",
          "PB": "Price / Book (x)"}
LOWER_IS_BETTER = {"GNPA", "NNPA", "Cost_to_income"}
FINDINGS = Path(__file__).resolve().parent.parent / "findings.md"
COLORS = {"Axis Bank": "#0072B2", "Bandhan Bank": "#E69F00", "Federal Bank": "#009E73",
          "HDFC Bank": "#56B4E9", "ICICI Bank": "#D55E00", "IndusInd Bank": "#CC79A7",
          "Kotak Mahindra Bank": "#F0E442", "SBI": "#999999"}


@st.cache_data
def load():
    df = pd.read_csv(DATA)
    df["quarter"] = pd.Categorical(df["quarter"], QUARTERS, ordered=True)
    return df


df = load()
banks = sorted(df["bank"].unique())

st.title("Indian banks: peer comparison dashboard")
st.caption("8 banks, 10 quarters, standalone figures from bank investor presentations. "
           "P/B uses quarter-end prices.")

st.sidebar.header("Filters")
quarter = st.sidebar.selectbox("Quarter", QUARTERS, index=len(QUARTERS) - 1)
chosen = st.sidebar.multiselect("Banks", banks, default=banks)

tab1, tab2, tab3, tab4 = st.tabs(["Scorecard", "Trends", "Valuation", "Findings"])

with tab1:
    st.subheader(f"Scorecard, {quarter}")
    q = df[(df.quarter == quarter) & df.bank.isin(chosen)].copy()
    q["place"] = q["avg_rank"].rank(method="min").astype("Int64")
    cols = ["place", "bank", "avg_rank", "NIM", "GNPA", "NNPA", "CASA", "ROE",
            "Credit_growth", "Cost_to_income", "PB"]
    num = {c: st.column_config.NumberColumn(format="%.2f") for c in cols[2:]}
    st.dataframe(q.sort_values("place")[cols].set_index("place"), width="stretch", column_config=num)
    st.caption("Place = equal-weight average rank over 7 operating metrics (P/B excluded), 1 = best. "
               "The average rank is always computed against all 8 banks; the place column re-sorts "
               "when you filter. A bank with a blank metric is ranked on the rest "
               "(SBI ROE is not published quarterly).")

with tab2:
    metric = st.selectbox("Metric", list(LABELS), format_func=LABELS.get)
    t = df[df.bank.isin(chosen)].sort_values("quarter")
    fig = px.line(t, x="quarter", y=metric, color="bank", markers=True,
                  color_discrete_map=COLORS, labels={metric: LABELS[metric]})
    fig.update_layout(legend_title_text="", height=480)
    st.plotly_chart(fig, width="stretch")
    st.caption("Lower is better." if metric in LOWER_IS_BETTER else "Higher is better." if metric != "PB" else "")
    st.caption("Credit growth bases differ by bank (gross, net or total advances). "
               "Q2FY27 growth at ICICI, Axis and Kotak is lifted by FCNR(B)-linked lending.")

with tab3:
    st.subheader(f"P/B vs ROE, {quarter}")
    q = df[(df.quarter == quarter) & df.bank.isin(chosen)].dropna(subset=["ROE", "PB"])
    fig = px.scatter(q, x="ROE", y="PB", color="bank", color_discrete_map=COLORS,
                     labels={"ROE": LABELS["ROE"], "PB": LABELS["PB"]})
    fig.update_traces(marker_size=14)
    fig.update_layout(legend_title_text="", height=480)
    st.plotly_chart(fig, width="stretch")
    st.caption("Banks with no published quarterly ROE (SBI in most quarters) are left off this chart.")

with tab4:
    if FINDINGS.exists():
        st.markdown(FINDINGS.read_text(encoding="utf-8"))
    else:
        st.info("findings.md not found.")