import requests
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="MacroPulse | Economic Intelligence", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    [data-testid="stMetric"] {background: #111827; border: 1px solid #273449; padding: 16px; border-radius: 12px;}
    .subtle {color: #94a3b8;}
</style>
""", unsafe_allow_html=True)

st.title("📊 MacroPulse")
st.caption("Economic intelligence, made understandable.")
st.markdown("Explore long-run economic indicators using data from the **World Bank Open Data API**.")

INDICATORS = {
    "GDP growth (annual %)": "NY.GDP.MKTP.KD.ZG",
    "Inflation, consumer prices (annual %)": "FP.CPI.TOTL.ZG",
    "Unemployment (% of labor force)": "SL.UEM.TOTL.ZS",
    "GDP per capita (current US$)": "NY.GDP.PCAP.CD",
}

COUNTRIES = {
    "United States": "USA", "United Kingdom": "GBR", "Germany": "DEU",
    "France": "FRA", "Italy": "ITA", "Spain": "ESP", "Kosovo": "XKX",
    "Albania": "ALB", "North Macedonia": "MKD", "Switzerland": "CHE",
    "Japan": "JPN", "Canada": "CAN", "Australia": "AUS", "Türkiye": "TUR",
}

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_indicator(country_code: str, indicator_code: str, start_year: int, end_year: int):
    url = (
        f"https://api.worldbank.org/v2/country/{country_code}/indicator/"
        f"{indicator_code}?date={start_year}:{end_year}&format=json&per_page=100"
    )
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    payload = response.json()
    if len(payload) < 2 or payload[1] is None:
        return pd.DataFrame(columns=["year", "value"])
    rows = [
        {"year": int(item["date"]), "value": item["value"]}
        for item in payload[1] if item.get("value") is not None
    ]
    return pd.DataFrame(rows).sort_values("year")

with st.sidebar:
    st.header("Dashboard controls")
    country_names = st.multiselect(
        "Countries to compare",
        options=list(COUNTRIES.keys()),
        default=["Germany", "United States", "Kosovo"],
    )
    indicator_name = st.selectbox("Economic indicator", list(INDICATORS.keys()))
    year_range = st.slider("Years", min_value=1990, max_value=2025, value=(2000, 2024))
    st.divider()
    st.caption("Source: World Bank Open Data API")
    st.caption("Data availability varies by country and indicator.")

if not country_names:
    st.info("Choose at least one country in the sidebar to load the dashboard.")
    st.stop()

indicator_code = INDICATORS[indicator_name]
frames = []
errors = []

with st.spinner("Fetching economic data..."):
    for country in country_names:
        try:
            df = fetch_indicator(COUNTRIES[country], indicator_code, year_range[0], year_range[1])
            if not df.empty:
                df["country"] = country
                frames.append(df)
            else:
                errors.append(f"No data returned for {country}.")
        except requests.RequestException as exc:
            errors.append(f"Could not fetch {country}: {exc}")

if errors:
    with st.expander("Data availability / connection notes"):
        for error in errors:
            st.warning(error)

if not frames:
    st.error("No data could be loaded. Check your internet connection and try again.")
    st.stop()

data = pd.concat(frames, ignore_index=True)
latest = data.sort_values("year").groupby("country", as_index=False).tail(1)

st.subheader("Latest available readings")
cols = st.columns(min(len(country_names), 4))
for index, country in enumerate(country_names):
    row = latest[latest["country"] == country]
    with cols[index % len(cols)]:
        if row.empty:
            st.metric(country, "No data")
        else:
            value = float(row.iloc[0]["value"])
            year = int(row.iloc[0]["year"])
            if "US$" in indicator_name:
                formatted = f"${value:,.0f}"
            else:
                formatted = f"{value:,.2f}%"
            st.metric(country, formatted, help=f"Latest available year: {year}")

st.divider()
st.subheader(indicator_name)
fig = px.line(
    data, x="year", y="value", color="country", markers=True,
    labels={"year": "Year", "value": indicator_name, "country": "Country"},
    template="plotly_dark",
)
fig.update_layout(legend_title_text="", hovermode="x unified", margin=dict(l=10, r=10, t=25, b=10))
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Data table")
    table = data.pivot(index="year", columns="country", values="value").sort_index(ascending=False)
    st.dataframe(table, use_container_width=True)
    csv = data.to_csv(index=False).encode("utf-8")
    st.download_button("Download data as CSV", csv, "macropulse_data.csv", "text/csv")
with right:
    st.subheader("How to read this")
    st.write(
        "Compare the direction and magnitude of changes across countries. "
        "A higher value is not automatically better: for example, higher inflation "
        "or unemployment is usually a warning signal, while GDP growth is commonly "
        "interpreted alongside other indicators."
    )
    st.info(
        "**Important:** This is an educational analysis tool, not an investment "
        "recommendation. Figures are historical and may be revised by the source."
    )

st.caption("Built as an open-source learning project. Always verify important figures against the original source.")
