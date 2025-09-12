import streamlit as st
import pandas as pd
import plotly.express as px
import yfinance as yf
import io

st.set_page_config(page_title="Nifty 50 Dashboard", layout="wide")

st.title("📊 Nifty 50 Dashboard")
st.caption("Developed by Uday Damodaran for Pedagogical Purposes")

# ------------------------
# File paths
# ------------------------
CSV_FILE = "nifty50_data.csv"

# ------------------------
# Load existing data
# ------------------------
@st.cache_data
def load_data():
    return pd.read_csv(CSV_FILE)

df = load_data()

# ------------------------
# Refresh data from Yahoo
# ------------------------
NIFTY50_TICKERS = [
    "RELIANCE.NS","TCS.NS","HDFCBANK.NS","ICICIBANK.NS","INFY.NS","HINDUNILVR.NS",
    "ITC.NS","KOTAKBANK.NS","LT.NS","SBIN.NS","BHARTIARTL.NS","BAJFINANCE.NS",
    "ASIANPAINT.NS","AXISBANK.NS","MARUTI.NS","SUNPHARMA.NS","ULTRACEMCO.NS",
    "NTPC.NS","TITAN.NS","NESTLEIND.NS","WIPRO.NS","ONGC.NS","TATAMOTORS.NS",
    "POWERGRID.NS","HCLTECH.NS","ADANIENT.NS","JSWSTEEL.NS","COALINDIA.NS",
    "BAJAJFINSV.NS","GRASIM.NS","ADANIPORTS.NS","TECHM.NS","CIPLA.NS","HDFCLIFE.NS",
    "DRREDDY.NS","SBILIFE.NS","BRITANNIA.NS","TATASTEEL.NS","HEROMOTOCO.NS",
    "BPCL.NS","APOLLOHOSP.NS","HINDALCO.NS","DIVISLAB.NS","EICHERMOT.NS",
    "BAJAJ-AUTO.NS","SHREECEM.NS","INDUSINDBK.NS","M&M.NS","ONGC.NS","LTIM.NS"
]

@st.cache_data
def fetch_live_data():
    returns_data = []
    for ticker in NIFTY50_TICKERS:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="5y")["Close"]
            if len(hist) < 250:  # skip if not enough data
                continue
            daily_returns = hist.pct_change().dropna()

            metrics = {
                "Ticker": ticker,
                "1Y Return %": (hist[-252] and (hist.iloc[-1]/hist.iloc[-252]-1)*100) if len(hist) >= 252 else None,
                "2Y Return %": (hist[-504] and (hist.iloc[-1]/hist.iloc[-504]-1)*100) if len(hist) >= 504 else None,
                "5Y Return %": (hist[-1260] and (hist.iloc[-1]/hist.iloc[-1260]-1)*100) if len(hist) >= 1260 else None,
                "Volatility %": daily_returns.std() * (252**0.5) * 100
            }
            returns_data.append(metrics)
        except Exception as e:
            print(f"Error for {ticker}: {e}")
    return pd.DataFrame(returns_data)

if st.button("🔄 Refresh Data from Yahoo Finance"):
    live_df = fetch_live_data()
    if not live_df.empty:
        live_df.to_csv(CSV_FILE, index=False)
        st.success("Data refreshed and saved to CSV ✅. Reloading…")
        st.cache_data.clear()
        st.experimental_rerun()
    else:
        st.error("Failed to fetch live data. Using CSV fallback.")

# ------------------------
# Sidebar filters
# ------------------------
st.sidebar.header("Filters")
metric_choice = st.sidebar.selectbox(
    "Select Metric to Sort", ["1Y Return %", "2Y Return %", "5Y Return %", "Volatility %"]
)

# ------------------------
# Display chart
# ------------------------
st.subheader(f"Nifty 50 – Sorted by {metric_choice}")
fig = px.bar(
    df.sort_values(metric_choice, ascending=False),
    x="Ticker", y=metric_choice,
    title=f"Nifty 50 Stocks by {metric_choice}",
    labels={metric_choice: metric_choice, "Ticker": "Stock"},
    color=metric_choice
)
st.plotly_chart(fig, use_container_width=True)

# ------------------------
# Display data table
# ------------------------
st.dataframe(df.set_index("Ticker"), use_container_width=True)

# ------------------------
# Download buttons
# ------------------------
csv_buffer = io.StringIO()
df.to_csv(csv_buffer, index=False)
st.download_button(
    label="📥 Download CSV",
    data=csv_buffer.getvalue(),
    file_name="nifty50_data.csv",
    mime="text/csv",
)

excel_buffer = io.BytesIO()
with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Nifty50")
st.download_button(
    label="📥 Download Excel",
    data=excel_buffer.getvalue(),
    file_name="nifty50_data.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
