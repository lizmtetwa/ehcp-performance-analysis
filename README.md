# ehcp-performance-analysis

Integrated Streamlit dashboard for comparing Hampshire and England EHCP assessment requests with plans issued within 20 weeks.

[Open the live dashboard](https://ehcp-performance-analysis-lrmr8n3ecwjmbsp3vntfrm.streamlit.app/)

## Dashboard features

The dashboard includes five visualisations:

1. Indexed assessment requests.
2. Assessment request counts.
3. Plans issued within 20 weeks.
4. Hampshire–England timeliness gap.
5. Plan timing bands.

Use the data explorer to inspect the datasets, apply filters, and download CSV exports. A CSV or Excel upload can temporarily replace a default source for the current session.

## Run the dashboard

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
streamlit run app.py
```

The `pyproject.toml` project metadata declares the runtime dependencies: Streamlit, pandas, Plotly, and openpyxl (for Excel uploads). The dashboard loads the supplied Department for Education annual CSVs from `data/` by default.

## Repository structure

```text
app.py                              Streamlit dashboard
data/                               Department for Education source CSVs
src/ehcp_performance/analysis.py    Cleaning, validation, and analysis
tests/                              Automated analysis tests
docs/methodology.md                 Data selection, calculations, and validation
docs/findings-and-recommendations.md
                                    Findings, recommendations, and limitations
images/                             Dashboard screenshot captures
pyproject.toml                      Package metadata and dependencies
```

See the [findings and recommendations](docs/findings-and-recommendations.md) for the detailed interpretation and limitations.
See the [methodology](docs/methodology.md) for the data selection, calculations, and validation approach.

## Final styled screenshots

- [Indexed assessment requests](images/final-01-assessment-requests-index.png)
- [Assessment request counts](images/final-02-assessment-request-counts.png)
- [Within-20-week rates](images/final-03-within-20-week-rates.png)
- [Timeliness gap](images/final-04-timeliness-gap.png)
- [Plan timing bands](images/final-05-plan-timing-bands.png)

## Data and method

- `data/ehcp.csv` - EHCP assessment requests, 2019–2025.
- `data/timeliness_20_week.csv` - EHCP assessment timeliness, 2019–2024.
- `src/ehcp_performance/analysis.py` - dataset-specific selection, cleaning and validation.
- `docs/methodology.md` - data selection, calculations, and validation details.
- `docs/findings-and-recommendations.md` - observed findings, recommendations, and interpretation limits.

The two source datasets remain separate. The analysis selects the annual all-total rows for Hampshire and England, validates one row per year and geography, and joins the cleaned figures on year and geography using a one-to-one relationship. England is the national total and includes Hampshire; the two geographies are compared, never added together. Direct comparisons are limited to 2019–2024. The 2025 requests are shown separately because the timeliness source ends in 2024.

Demand is the number of requests; timeliness is the published percentage of issued plans completed within 20 weeks. They describe different stages and denominators. Their co-movement does not establish cause and effect.

The app validates required columns, reporting years, geography labels, annual key uniqueness, non-negative whole-number counts, within-20-week counts against plans issued, and the published percentage against the count ratio. Duplicate year/geography records fail validation instead of being summed. Suppressed or unused source fields are not imputed. Original CSV files are kept intact in `data/`; cleaned analysis tables are derived at runtime.

## Tests

```bash
python -m unittest discover -s tests
```

Only approved, non-identifiable data should be uploaded to the dashboard.
