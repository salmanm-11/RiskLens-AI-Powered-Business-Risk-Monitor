# RiskLens · Business Risk Monitor

RiskLens helps a finance team decide which monthly movements deserve a closer look. It pairs an India economic case study with a browser dashboard for your own indicators. You can inspect the data, compare forecasts and generate a management brief.

[Source code](https://github.com/salmanm-11/RiskLens-AI-Powered-Business-Risk-Monitor/tree/main) · [Quick start](#quick-start) · [Screenshot tour](#screenshot-tour) · [Methods and results](#methods-and-results) · [Technology](#technology) · [Example CSV](docs/examples/monthly-business.csv)

![RiskLens dashboard showing five Indian economic indicators, a CPI forecast, business pressure and model scores](docs/screenshots/overview.png)

**What would you do if funding costs rose but no anomaly detector fired?** In December 2022, India's overnight call rate reached 6.43%, up 2.18 percentage points year over year. That change was 2.78 standard deviations above its prior five-year average. RiskLens rated pressure **high**, while **zero of three** Isolation Forest runs flagged the month. A finance team could stress-test refinancing costs before renewing a credit line. Neither signal establishes an actual loss.

> The India sample covers January 2000 through December 2022. January–June 2023 values on the chart are historical projections. The dashboard does not report current market conditions.

## Quick start

The application lives on the **[main branch](https://github.com/salmanm-11/RiskLens-AI-Powered-Business-Risk-Monitor/tree/main)**. The default branch contains this guide, screenshots and an example file.

**Without Python** · Download [RiskLens.html](https://github.com/salmanm-11/RiskLens-AI-Powered-Business-Risk-Monitor/raw/refs/heads/main/RiskLens.html) and open it in a modern browser. Charts, file analysis and the rule-based brief work offline. Gemini needs a server.

**With Python 3.12** · Clone the application branch and install the dependencies.

```bash
git clone https://github.com/salmanm-11/RiskLens-AI-Powered-Business-Risk-Monitor.git
cd RiskLens-AI-Powered-Business-Risk-Monitor
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-analytics.txt
```

On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` for activation.

| Choose a view | Run from the project folder | Open |
|---|---|---|
| Browser dashboard with uploads and optional server-side Gemini | `python -m uvicorn server:app --host 127.0.0.1 --port 8000` | [localhost:8000](http://127.0.0.1:8000) |
| Streamlit with the Python statistical and forecasting pipeline | `python -m streamlit run app.py` | [localhost:8501](http://localhost:8501) |
| Automated tests with simulated Gemini responses | `python -m unittest discover` | Terminal |

### Vercel deployment

Use the FastAPI preset with the repository root and Python 3.12. Vercel installs only `requirements.txt` and serves `index.py`, which imports the API from `server.py`. Keep `RiskLens.html` beside the server. Browser uploads run locally. The optional Gemini endpoint reads `GEMINI_API_KEY` from server environment variables. Configure access controls and usage limits before enabling it on a public deployment.

For Streamlit and tests, install `requirements-analytics.txt` locally. It includes the web requirements. The Streamlit entry point and offline analytics dependencies are excluded from deployment.

## Screenshot tour

Expand a gallery to see the full screens. Select any image for a closer look.

### 1. Economic data and file upload

Try [monthly-business.csv](docs/examples/monthly-business.csv), a **synthetic** 36-month sales, costs and orders series. One missing cost in April 2025 demonstrates how the preview handles a gap.

1. Choose **Upload dataset** and drop a CSV, XLSX or JSON file. **Download example CSV** in the app gives you a separate economic example.
2. Select the month column. For the business example, set a **fall** as adverse for Sales and Orders, and a **rise** as adverse for Costs.
3. Check the date range, the latest rows and any carried-forward values. Choose **Analyze dataset**.
4. Use **Download cleaned CSV** to retain the selected data. **Restore sample** returns to the original India dashboard.

![Upload preview with three indicators, risk directions and the missing cost identified](docs/screenshots/mapping.png)

<details><summary>File picker and duplicate-month validation</summary>

![Drop zone and example file download](docs/screenshots/upload.png)

![Duplicate month error prevents applying an invalid file](docs/screenshots/validation.png)

</details>

| Input | Requirements |
|---|---|
| File | Up to 2 MB, 50 columns and 1,200 months. Use unique headers. Excel reads the first sheet. JSON accepts an array of records or an object with a data array. |
| Dates | At least 12 distinct months, one row per month. Prefer YYYY-MM or YYYY-MM-DD. Excel dates and DD/MM/YYYY also work. |
| Indicators | Select one to five numeric columns. Keep units consistent. The text 7% is read as 7. |
| Cleaning | Sort chronologically, normalize dates to month starts and carry the previous value into a single internal gap. Resolve duplicate months, missing endpoints, longer gaps and invalid numbers before importing. |

### 2. KPI monitoring and monthly trends

Select a card to change the chart, forecasts and brief. The sample offers 2-, 3-, 5- and 10-year views. Inspect a point or expand **Monthly values** to distinguish observations from projections. The economic cards show year-over-year changes, with call-rate changes in percentage points.

<details><summary>Wholesale prices, industrial production, exchange rates, call rates, monthly values and mobile view</summary>

![Wholesale price index with damped Holt forecast](docs/screenshots/wpi.png)

![Industrial production and its negative test R² warning](docs/screenshots/industry.png)

![Rupees per US dollar and six-month outlook](docs/screenshots/currency.png)

![Overnight call rate and borrowing pressure](docs/screenshots/rate.png)

![Monthly observations and projections listed separately](docs/screenshots/values.png)

<img src="docs/screenshots/mobile.png" width="320" alt="Mobile view of the economic dashboard">

</details>

### 3. Statistical analysis and risk detection

The **Risk signals** tab separates adverse movement from unusual behavior. **Statistics** shows distributions, correlations and, for the India sample, regression coefficients with robust standard errors and p-values.

![2022 pressure levels, largest standardized moves and Isolation Forest votes](docs/screenshots/risk.png)

<details><summary>Economic statistics and results from the synthetic business file</summary>

![Annual changes, correlation matrix and call-rate regression](docs/screenshots/statistics.png)

![Sales trend and forecast comparison after uploading business data](docs/screenshots/business.png)

![Adverse sales movement, volatility and chosen risk directions](docs/screenshots/changes.png)

![Business statistics, correlations and detailed missing-value treatment](docs/screenshots/quality.png)

</details>

### 4. Executive brief and optional Gemini commentary

**Brief** summarizes pressure, the selected indicator, its projection and historical test error. **Generate with Gemini** adds plain-language commentary and a conditional recommendation. Review it against the figures before using **Save brief with commentary**. The example below uses a real Gemini response to the historical sample. Wording can vary.

![Gemini commentary generated from the sample CPI brief](docs/screenshots/gemini.png)

<details><summary>Call-rate brief and synthetic sales brief before AI generation</summary>

![Rule-based call-rate brief with monthly projections](docs/screenshots/brief.png)

![Synthetic business file summarized with a six-month sales projection](docs/screenshots/summary.png)

</details>

### 5. Streamlit workspace

Run Streamlit to recompute the economic analysis from the CSV. Choose an indicator and history length in the sidebar. **Upload dataset** opens the browser importer inside Streamlit. The uploaded data uses the browser methods described below.

<details><summary>Python outlook, volatility, regression and management review</summary>

![Streamlit indicator controls, Plotly chart and model comparison](docs/screenshots/streamlit.png)

![Streamlit risk table, standardized changes and rolling volatility](docs/screenshots/volatility.png)

![Streamlit descriptive statistics, correlation and regression results](docs/screenshots/regression.png)

![Streamlit management review with the optional AI control disabled when unconfigured](docs/screenshots/management.png)

</details>

## Methods and results

### Which pipeline runs?

| Capability | India economic case study | Uploaded business data |
|---|---|---|
| Computation | Python in Streamlit. The HTML sample contains precomputed results. | JavaScript in browser memory, including the Streamlit upload view |
| Storage | Monthly CSV and local DuckDB table | Current tab. Download cleaned CSV to keep a copy. |
| Statistics | Annual changes, Pearson correlations, OLS with HAC errors and coefficient tests | Descriptive statistics on levels and correlations of monthly differences |
| Forecasts | Last value, 12-lag Ridge and damped Holt | Last value, three-month mean, recent drift and seasonal naïve when enough history exists |
| Risk | Rolling z-scores, Isolation Forest votes and volatility | Standardized monthly movements with user-selected risk direction and a separate check for changes after a flat history |
| AI | Optional in FastAPI, the hosted edition and the Streamlit sample | Optional in FastAPI and the hosted edition. Offline and embedded import views keep the local brief. |

### Economic model selection

Each indicator is forecast in its original units. Three expanding-window validation blocks of six months precede the final test year. Optuna runs 15 trials to tune Ridge regularization. The lowest pooled validation mean absolute error (MAE) selects the model. Rolling test predictions use only observations available before each target month.

| Indicator | Selected model | Validation MAE | Test MAE | Test RMSE | Test R² |
|---|---|---:|---:|---:|---:|
| CPI | Ridge | 0.522 | 0.495 | 0.551 | 0.964 |
| WPI | Damped Holt | 0.699 | 1.096 | 1.322 | 0.825 |
| Industrial production | Last value | 6.575 | 5.428 | 7.047 | −1.076 |
| INR per USD | Last value | 0.679 | 0.873 | 1.027 | 0.855 |
| Call rate | Last value | 0.000 | 0.182 | 0.261 | 0.895 |

**How to interpret the scores.** MAE gives typical absolute error. Root mean squared error (RMSE) puts more weight on large misses. Compare error sizes within the same indicator. Industrial production had more squared error than a hindsight prediction using the test-year mean. Use particular caution with that outlook.

The six-month forecast recursively feeds predictions back into the model. The scores above measure **one-month** performance only. The Ljung–Box test checks residual autocorrelation at lag three, with limited power from 12 test errors. The regression uses 12-lag heteroskedasticity and autocorrelation consistent (HAC) errors. Coefficients measure association, and the data may reflect later revisions.

### Screening rules

- **India sample.** Standardize annual changes against the preceding 60 months. Higher prices, borrowing rates and INR per USD are adverse for this importer example. Lower production is adverse. Pressure is low up to one standard deviation, medium above one through two, and high above two. The largest adverse move determines the rating.
- **Anomalies.** Three Isolation Forest fits use seeds 7, 23 and 42, 5% contamination and observations before the last 12 months. At least two votes or an absolute z-score of three triggers review. The Streamlit view also shows 12-month rolling volatility.
- **Uploads.** Compare monthly differences against 6–36 earlier differences. Medium begins at one adverse standard deviation and high at two. Three in either direction is unusual. Breaking a flat pattern is flagged separately. Cards compare with the previous year when available and the last month otherwise. Nonpositive bases use absolute changes.
- **Upload backtests.** The validation and test windows each use one quarter of the history rounded down, capped at 12 months. The earlier window selects the lowest-MAE model. A dash indicates an undefined metric such as R² for a constant test series.

## Technology

| Tool | Role in RiskLens |
|---|---|
| Python 3.12, pandas, NumPy | Align and clean monthly observations, calculate changes and construct lagged inputs |
| DuckDB | Rebuild and query the local indicators table for the Python sample |
| SciPy, statsmodels | Statistical computing, OLS, robust inference, damped Holt and the Ljung–Box test |
| scikit-learn, Optuna | Ridge, time-series splits, Isolation Forest, R² and hyperparameter search |
| Streamlit, Plotly | Python dashboard, controls, interactive timelines and downloads |
| HTML, CSS, JavaScript, SVG | Self-contained responsive dashboard, charts and local upload analysis |
| Papa Parse, read-excel-file, fflate | Parse delimited text and read compressed Excel workbooks. JSON uses the browser parser. |
| FastAPI, Pydantic, Uvicorn | Serve the dashboard locally, validate requests and expose the brief endpoint |
| Requests, Google Gemini | Send the selected brief from the server for optional commentary |
| ChatGPT Sites, Cloudflare Worker | Private hosted edition and server-side Gemini access. Hosted infrastructure is separate from this Python checkout. |
| unittest, HTTPX, Streamlit AppTest | Test data checks, forecasting, interface behavior and API error handling |
| Git, GitHub, Playwright, Chromium | Version control, documentation and screenshot capture |

## Data sources

The [monthly CSV](https://github.com/salmanm-11/RiskLens-AI-Powered-Business-Risk-Monitor/blob/main/data/monthly.csv) contains 276 observations per series from FRED at the Federal Reserve Bank of St. Louis.

| Field | Series | Business question |
|---|---|---|
| CPI | [Consumer prices](https://fred.stlouisfed.org/series/INDCPIALLMINMEI) | Could higher prices affect household demand? |
| WPI | [Wholesale prices](https://fred.stlouisfed.org/series/WPIATT01INM661N) | Are supplier costs changing? |
| Industry | [Industrial production excluding construction](https://fred.stlouisfed.org/series/INDPRINTO01IXOBM) | Should inventory plans be reviewed? |
| USDINR | [Rupees per US dollar](https://fred.stlouisfed.org/series/EXINUS) | How exposed are dollar invoices? |
| CallRate | [Overnight call money rate](https://fred.stlouisfed.org/series/IRSTCI01INM156N) | What could refinancing cost? |

Back up `data/monthly.csv` before running `python pipeline.py`. It replaces the CSV with the common period available from FRED. Wholesale price coverage limits this sample to December 2022. Refreshing the CSV changes the Streamlit analysis, while the HTML sample remains embedded. Check release lags, index rebasing and each provider's redistribution terms.

## Privacy, Gemini and exports

- Set `GEMINI_API_KEY` in the server environment or hosting secret manager before starting the server. The default model is `gemini-3.1-flash-lite`. Override it with `GEMINI_MODEL`. Keep credentials out of source control, HTML and screenshots.
- The FastAPI app serves the page at `GET /`. Clicking Generate sends the displayed summary, including indicator names and values, through `POST /api/brief` to Google. The raw uploaded file stays in the browser. Provider usage charges may apply.
- The local API has no account system. Bind to loopback for personal use. Require authentication and request limits before exposing it to other users.
- **Save offline** retains the application and sample. **Download cleaned CSV** saves the selected business data. **Save brief** exports text. **Download project** is available in Streamlit and the private hosted edition.

## Code map

| File | Responsibility |
|---|---|
| `pipeline.py` | FRED ingestion, validation, missing values and DuckDB |
| `analytics.py` | Forecasting, evaluation, anomaly detection and pressure ratings |
| `app.py` | Streamlit interface and sample analysis |
| `RiskLens.html` | Bundled dashboard, offline sample and local importer |
| `server.py` | FastAPI entry point and Gemini proxy |
| `requirements.txt`, `requirements-analytics.txt` | Web runtime and full local analytics environment |
| `test_project.py`, `test_server.py` | Analytics, interface and API tests |
| `docs/` | Reproducible example and screenshot gallery |

[MIT license](LICENSE) · Copyright 2026 Salman Mohammed M. Third-party libraries and economic series retain their respective terms.
