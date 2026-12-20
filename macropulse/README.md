# MacroPulse

An interactive macroeconomic dashboard for comparing countries using the World Bank Open Data API.

## Features

- Compare GDP growth, inflation, unemployment and GDP per capita.
- Select countries and date ranges.
- View latest available readings and historical trends.
- Inspect and download the underlying data as CSV.
- No API key required.

## Run locally

Requires Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the app
streamlit run app.py
```

The app should open at http://localhost:8501.

## Data source

World Bank Indicators API: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

The app requests:
- GDP growth: `NY.GDP.MKTP.KD.ZG`
- Inflation: `FP.CPI.TOTL.ZG`
- Unemployment: `SL.UEM.TOTL.ZS`
- GDP per capita: `NY.GDP.PCAP.CD`

Data coverage differs by country and indicator. Kosovo's country code is `XKX`; availability can vary.

## Project structure

```text
macropulse/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Roadmap

- [ ] Add a country profile page with economic context.
- [ ] Add central-bank policy rates from a clearly documented source.
- [ ] Add year-over-year and period comparison summaries.
- [ ] Add automated tests for data parsing and calculations.
- [ ] Add Docker support and deploy a public demo.

## Disclaimer

MacroPulse is an educational software project. It is not financial advice and should not be used as the sole basis for economic or investment decisions.
