# ScoutIQ | Football Recruitment Intelligence

A historical football scouting research platform built from StatsBomb Open Data, covering four European leagues in 2015/16. The Streamlit interface calls a separate FastAPI service; the service reconstructs eight position-specific recommendation indexes from exported player statistics. SQLAlchemy persists a shared shortlist using SQLite by default or PostgreSQL via Docker Compose.

## Quick start (Windows CMD)

Install Python 3.12 or 3.13 from python.org if needed. Open CMD inside the extracted ScoutIQ folder. Docker is **not required**.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

If you installed Python 3.13 instead, use `py -3.13 -m venv .venv`. Keep this terminal running. Open a second CMD in the same folder:

```bat
.venv\Scripts\activate
python -m streamlit run frontend/app.py
```

Visit http://localhost:8501. API documentation: http://127.0.0.1:8000/docs. Health check: http://127.0.0.1:8000/health. Stop each server with Ctrl+C.

## Docker (optional)

With Docker Desktop running, execute `docker compose up --build`. Both UI and API are bound to localhost by default. The database uses a named volume; the example password is for local development only. To stop: `docker compose down` (do not use `-v` unless you intend to delete data). The PostgreSQL database stores shortlist records; player analytics are loaded from the exported CSV files. This is not a full relational player warehouse.

## Features

- Overview, searchable player explorer and downloadable CSVs
- Cosine and Euclidean nearest-neighbor retrieval, with position and league filters
- Percentile radar comparison and exact decomposition of squared Euclidean distance
- Weighted percentile recruitment rankings with adjustable priorities
- Original notebook K-Means cluster assignments and PCA coordinates
- Evaluation dashboard, downloadable Markdown player reports and persistent shortlist
- OpenAPI documentation, automated API tests and GitHub Actions workflow

## Data and methodology

1,517 matches, 41,880 player-match records, 2,166 unique footballers in the original extracted data, 1,329 eligible club-season profiles and 1,230 outfield profiles. The minimum full-season threshold is 900 regulation-time minutes. The uploaded export does not contain raw player-match records or the serialized KNN bundle. This app reconstructs median imputation, StandardScaler and distance calculations from the original model dataset and notebook feature definitions; it does not load pickle files. The original cluster and PCA outputs are used directly. No match downloads are needed to run the app.

The notebook reported 69.87% top-10 KNN/cosine agreement, 20.0% first/second-half temporal overlap versus an 8.6% random baseline (942 comparable profiles), and 0.9191 mean ARI across positions for random-seed clustering stability. These are not accuracy scores. Exploratory optimization reached 47.41% overlap with cosine top-20 and 900 minutes in each half, on a smaller pool of 486 profiles; this is not an independent holdout result. Low silhouette scores indicate overlapping clusters. No transfer outcomes, live data, market values or age data are available. Team possession, opponent strength and league differences are not adjusted for. The notebook's exported reports are retained unchanged.

## API

`GET /health`, `/metadata`, `/players`, `/clusters?position=Striker`, `/evaluation`, `/shortlist`; `POST /recommend`, `/compare`, `/recruit`, `/shortlist`; `DELETE /shortlist?profile_id=...`. See `/docs` for payloads. The API and shortlist are local demo features without authentication or per-user isolation. Add authentication, authorization, HTTPS and production secrets before public deployment. Frontend API address is configurable through `SCOUTIQ_API_URL`; database connection through `DATABASE_URL`.

## Repository and attribution

Data: [StatsBomb Open Data](https://github.com/statsbomb/open-data). Credit StatsBomb when using the data; review the upstream terms and attribution requirements before publishing the included data, notebook, models or derived files. Do not assume a code license grants data redistribution rights. No blanket license is applied to third-party data. The original notebook and user-provided exports are included for private development. Check the notebook for personal information and credentials before publishing.

## Verification

Seven API tests passed in the build environment, including reproduction of the Messi/Neymar result, the Zlatan striker ranking, explanation totals, shortlist persistence and request validation. Python compilation passed. Streamlit is not installed in that environment, so interactive frontend execution, PostgreSQL, Docker and public hosting have not been verified. Dependency ranges avoid pickle-version coupling; they are not an exact lockfile. Run tests and smoke-test all pages after installation.

## Data Source and Attribution

ScoutIQ uses historical football event data from
StatsBomb Open Data for non-commercial research
and educational purposes.

Data provider: StatsBomb
https://github.com/hudl/open-data

Season: 2015/2016

ScoutIQ is an independent portfolio project and
is not affiliated with or endorsed by StatsBomb.
## Cloud demonstration

Public demo uses independently generated fictional profiles (288), not the historical exports. It illustrates recommendation, clustering, comparison and recruitment mechanics; it does not reproduce real-player results. Historical mode remains the default locally. Set `SCOUTIQ_MODE=demo` and `SCOUTIQ_READ_ONLY=1` in Render; shortlist endpoints are disabled. The source repository does not need data/, models/, reports/ or notebooks/ to deploy the demo. Do not publish historical data or analysis until applicable permissions and StatsBomb logo attribution are satisfied.

Render: Python 3.12.10, build `pip install -r requirements.txt`, start `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`, health `/health`. Streamlit: entry point `frontend/app.py`; set `SCOUTIQ_API_URL` in Community Cloud secrets to your actual HTTPS Render URL. Do not include credentials in the repository. Cloud demo evaluation page intentionally does not display historical results. Run `python -m pytest -q tests/test_cloud_demo.py` for the independent fixture smoke test. For historical tests with the private files present, run `python -m pytest -q tests/test_api.py` locally with demo mode unset.
