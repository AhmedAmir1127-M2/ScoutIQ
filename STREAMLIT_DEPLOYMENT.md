# ScoutIQ standalone public demo

Extract this patch into the existing ScoutIQ repository root (where requirements.txt lives).
It adds streamlit_app.py and standalone/ without replacing the FastAPI or original frontend.
All demo player records are generated independently and fictional. No historical CSVs,
pickles, databases, secrets, notebook or Git metadata are included.

Local check (Windows, existing virtual environment):
```
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Commit only the new source files:
```
git add streamlit_app.py standalone STREAMLIT_DEPLOYMENT.md
git commit -m "Add standalone Streamlit public demo"
git push origin main
```

Streamlit Community Cloud: select the existing repository, branch main, main file
streamlit_app.py. Use Python 3.12 if available. Existing root requirements.txt supplies
dependencies. No API URL, database, Render service or secrets are needed.

Historical aggregate evaluation figures are separately labeled, not demo metrics.
Keep historical datasets and reports excluded until data permissions are resolved.
If publishing original historical analysis, comply with StatsBomb attribution and logo
requirements. Shared shortlist is deliberately unavailable in public demo.
Engine smoke checks passed; interactive Streamlit runtime was not available for testing.
