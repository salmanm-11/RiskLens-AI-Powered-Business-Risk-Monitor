# RiskLens-AI-Powered-Business-Risk-Monitor

A historical business risk monitor for an importer or manufacturer. Start with the December 2022 management brief, inspect unusual signals and compare six-month projections with the one-step backtest.

## Private Gemini setup

After installing the dependencies, set GEMINI_API_KEY in the server environment or a hosting secret manager. Never put the value in HTML, Git, the URL or a client environment variable. The sample and all local analytics work without the key. Revoke any key shared in chat or source control and replace it in the server settings.

Run the interactive dashboard with uploads and server-side commentary locally using

    python -m uvicorn server:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000 and select Brief. The local server has no account system. Keep it on loopback or put an authenticated gateway with request limits in front of it. The private hosted edition uses the Sites owner access policy and a server-side Worker. The standalone HTML and the upload iframe in Streamlit support offline analytics only. Use FastAPI for AI on uploaded indicators. The Streamlit sample uses its own server-side Gemini connection.

Run all tests with `python -m unittest discover`. Tests mock Gemini and do not consume quota.

## Upload your data

Open RiskLens.html in a modern browser and choose **Upload dataset**. The Streamlit sidebar has the same option. Files are analyzed in browser memory. Reloading the page, restoring the sample or leaving the upload view clears them. Save offline keeps the application and the original sample only. Download the cleaned CSV to keep your changes.

- Use a CSV, the first sheet of an XLSX workbook or a JSON array of records. Include unique headers. Limit the file to 2 MB, 50 columns and 1,200 months.
- Include at least 12 distinct months. Prefer YYYY-MM or YYYY-MM-DD, or use Excel date cells. Dates such as 01/03/2024 use day/month/year.
- Select one to five numeric indicators. Set each risk direction explicitly. An increase in costs and a drop in sales usually have different implications.
- One isolated missing value is filled from the previous month. Review fills before applying. Duplicate months, missing endpoints and consecutive gaps require corrections.
- The cleaned CSV uses the first of each month and the original numeric scale. A percent string such as 7% becomes 7. Use a consistent scale within each column.
- Gemini is optional. The brief includes indicator labels and figures. Review it before requesting Gemini commentary. The browser sends the brief to the RiskLens server. Only the server authenticates to Google. Offline mode has no AI connection.

### Browser methods for uploads

Uploads can have arbitrary indicators and short histories. The browser compares persistence, a three-month moving average, recent drift and, with enough observations, a seasonal naïve forecast. The validation and test blocks each span one quarter of the sample, rounded down and capped at 12 months. Selection uses the earlier block. Backtests are rolling one-step predictions. The final six months are recursive projections.

The risk screen compares monthly changes against 6 to 36 prior changes. Adverse movements reaching one or two standard deviations indicate medium or high pressure. Either direction at three standard deviations is unusual. Breaking a flat pattern is flagged separately, with high pressure only for an adverse break. Descriptive statistics use levels, correlations use monthly changes. Reported change compares against one year earlier when possible and the prior month otherwise. For zero or negative starting levels the change is expressed in original units.

The following Python pipeline and its model metrics apply to the bundled India sample. Uploads do not overwrite the sample or run the Python models.

## Run locally
Use Python 3.12 in the extracted RiskLens directory.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python test_project.py
    python -m streamlit run app.py

On Windows use .venv\\Scripts\\activate instead of source. No key is needed. Optionally set GEMINI_API_KEY and GEMINI_MODEL in your environment before starting. The default model is gemini-3.1-flash-lite. Keep the key in the environment of your own server. Never add it to source or a ZIP. Only clicking Generate transmits the local brief to Google and usage charges may apply. Check generated text against the dashboard.

## Data
The bundled 276 months start January 2000. Source links at Federal Reserve Bank of St. Louis, FRED:

- [Consumer price index](https://fred.stlouisfed.org/series/INDCPIALLMINMEI)
- [Wholesale price index](https://fred.stlouisfed.org/series/WPIATT01INM661N)
- [Industrial production excluding construction](https://fred.stlouisfed.org/series/INDPRINTO01IXOBM)
- [INR per USD](https://fred.stlouisfed.org/series/EXINUS)
- [Call money rate](https://fred.stlouisfed.org/series/IRSTCI01INM156N)

Run python pipeline.py to replace the snapshot with the common date range from FRED. Back up the CSV first for reproducibility. The WPI series stops in December 2022. A current dashboard requires updated compatible series and checks for rebasing. Review source terms before publishing data. Single missing months are forward filled. Longer internal gaps fail validation. The app rebuilds a local DuckDB table from the CSV.

## Evaluation
Forecast levels using 12 lag Ridge with Optuna tuning, damped Holt or persistence. Select by pooled MAE across three expanding-window blocks of six months before the last year. Refit after each observed month. Final metrics use the untouched year for rolling one-step evaluation. The six-month path feeds predictions back recursively and has no equivalent accuracy guarantee. Revised historical values and publication lags limit real-time interpretation.

Pressure assumes rising prices, borrowing costs and dollar costs or falling production are adverse. The largest adverse standardized movement determines the rating. Isolation Forest fits earlier standardized changes with 5% contamination across three seeds. A majority vote or a three-sigma move triggers review. Neither screening measure estimates loss probability. Validate against company exposures before acting.

## Snapshot results

Rolling one-month test scores for 2022. Industrial production had negative R², meaning squared error exceeded that of the hindsight test mean. Treat its projections cautiously.

    CPI Ridge {'CV MAE': 0.522, 'MAE': 0.495, 'RMSE': 0.551, 'R²': 0.964}
    WPI Holt {'CV MAE': 0.699, 'MAE': 1.096, 'RMSE': 1.322, 'R²': 0.825}
    Industry Last value {'CV MAE': 6.575, 'MAE': 5.428, 'RMSE': 7.047, 'R²': -1.076}
    USDINR Last value {'CV MAE': 0.679, 'MAE': 0.873, 'RMSE': 1.027, 'R²': 0.855}
    CallRate Last value {'CV MAE': 0.0, 'MAE': 0.182, 'RMSE': 0.261, 'R²': 0.895}
