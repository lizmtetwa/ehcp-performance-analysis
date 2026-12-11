# ehcp-performance-analysis

An interactive Streamlit dashboard for analysing Education, Health and Care Plan (EHCP) performance data.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Upload a CSV or Excel file in the sidebar to explore your EHCP data. Keep personal and identifiable data in private, approved systems.

## Initial structure

- `app.py` - dashboard entry point
- `requirements.txt` - Python dependencies
- `data/` - place for approved local datasets
