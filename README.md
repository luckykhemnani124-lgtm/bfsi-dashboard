# Indian Banks: Peer Comparison Dashboard

Live app: https://bfsi-peer-dashboard.streamlit.app

A Streamlit dashboard comparing 8 Indian banks (HDFC Bank, ICICI Bank, Kotak Mahindra Bank, Axis Bank, SBI, IndusInd Bank, Bandhan Bank, Federal Bank) across 10 quarters (Q1FY25 to Q2FY27) and 8 metrics: NIM, GNPA, NNPA, CASA, ROE, credit growth, cost-to-income and P/B.

## What it shows
- **Scorecard:** each bank's metrics for a chosen quarter, with an overall place based on the average rank across 7 operating metrics.
- **Trends:** any metric over time for any combination of banks.
- **Valuation:** P/B against ROE.
- **Findings:** seven written conclusions drawn from the data (see `findings.md`).

## Data
- 632 of 640 data points are filled. Each one carries a source note (the deck and page it came from) in `data/bfsi_metrics.csv`.
- Figures come from each bank's quarterly investor presentation. Nothing is estimated: where a bank does not disclose a metric, the cell is left blank.
- Derived fields (QoQ, YoY, per-quarter ranks, average rank) are built in `derive_data.py` and written to `data/bfsi_wide.csv`.
- P/B = quarter-end closing price (split- and bonus-adjusted, via yfinance) divided by standalone book value per share.

## Method and limits
- All figures are **standalone**, as reported in the decks.
- **Credit growth is not like-for-like.** HDFC, Kotak and SBI use gross advances; Axis, IndusInd and Federal use net advances; ICICI uses total advances; Bandhan uses gross advances including PTC. Q2FY27 growth at ICICI, Axis and Kotak is lifted by FCNR(B)-linked lending.
- **Known blanks:** HDFC Bank Q1FY25 credit growth (July 2023 merger distorts the base) and SBI quarterly ROE for 7 quarters (SBI only prints ROE in Q1 quarters). A bank with a blank metric is ranked on the remaining metrics.
- **Book value per share:** Axis, Federal, ICICI and HDFC use the printed figure. SBI, Bandhan, Kotak and IndusInd are derived from net worth and share count.
- **Ranking is equal-weight** and relative to the 8 banks, so small gaps in average rank (under about 0.5) should be read as noise.
- Some inputs are rounded as printed in the decks (for example Bandhan to one decimal, Axis CASA in two quarters).
- Specific one-offs (IndusInd's Q4FY25 stress, Bandhan's Q3FY26 ARC sale, Federal's Q1FY27 spike) are visible in the trends and are not smoothed.

## Run it locally

```
pip install -r requirements.txt
streamlit run app/dashboard.py
```

## Files
- `app/dashboard.py`: the Streamlit app
- `data/bfsi_metrics.csv`: raw data with source notes
- `data/bfsi_wide.csv`: derived metrics and ranks
- `check_data.py`, `derive_data.py`, `analysis.py`: data checks, derived fields and the analysis behind the findings
- `findings.md`: written findings