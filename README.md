# NEXUS AI Data Analyst — Professional Edition

A local-first Streamlit analytics workspace with a dark navy / electric blue / teal / purple BI interface.

## Features
- Multi-file workspace: CSV, XLSX/XLS (all sheets), JSON and Parquet.
- Each dataset is isolated; selecting a dataset scopes dashboard, profiling and AI answers to that dataset.
- Interactive KPI cards, grouped bar charts, contribution charts, time trends and data preview.
- Deterministic Pandas answers for common questions (totals, averages, maxima/minima, top-selling items, missing values and duplicates). LLM is used for explanations, not arithmetic.
- Data quality profiling, missingness, duplicates, numeric distribution and IQR outlier candidates.
- Local Ollama support (`llama3.2`) and optional OpenAI-compatible cloud API.
- SQLAlchemy database connectivity: SQLite, PostgreSQL, MySQL and SQL Server (requires suitable driver / ODBC setup).
- Read-only SQL query interface and SELECT/WITH validation. Use a SELECT-only database account; validation is not a security boundary.
- SQL dataset manual refresh and auto-refresh intervals: 30 sec, 1, 5 and 15 min.
- Remove one dataset or clear workspace; AI history and active dataset selection are reset.
- Excel executive report and PDF executive report.
- Baseline linear trend forecast where date and numeric columns are available.

## Windows setup
1. Extract the ZIP into a new folder (keep your previous project as backup).
2. Open PowerShell in this folder.
3. Run `START_NEXUS.bat`, or manually:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## Ollama
Install Ollama, then run:

```powershell
ollama pull llama3.2
ollama serve
```

The app uses `http://localhost:11434` by default. Copy `.env.example` to `.env` only if you need to customize settings. The app can still do deterministic Pandas calculations without an AI model.

## Database URLs
- SQLite: `sqlite:///C:/data/company.db`
- PostgreSQL: `postgresql+psycopg2://readonly_user:password@host:5432/database`
- MySQL: `mysql+pymysql://readonly_user:password@host:3306/database`
- SQL Server: `mssql+pyodbc://readonly_user:password@host/database?driver=ODBC+Driver+18+for+SQL+Server`

Always use database credentials with SELECT-only privileges. SQL validation is defense-in-depth, not a substitute for database permissions.

## Refresh behavior and limitations
- SQL-backed selected datasets can be manually refreshed or polled at 30 sec / 1 min / 5 min / 15 min.
- Browser uploads are snapshots. Re-upload the same file after changing it on disk; the browser does not grant this app ongoing access to the original local file.
- Forecast is a simple linear trend baseline, not seasonality-aware or causal.
- For ambiguous business terms (e.g. "most selling"), the app uses quantity if a quantity field is identified, otherwise revenue/sales if available, otherwise record counts. Check the method displayed with the answer.
- Cloud AI sends dataset summaries/aggregates to the configured provider. Use local Ollama for sensitive data, or avoid AI and use deterministic analysis.
- This is a local personal-use MVP, not a hardened multi-user enterprise deployment.
