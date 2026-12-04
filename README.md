
# ScoutIQ | AI Football Recruitment Intelligence

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-blue)
![Status](https://img.shields.io/badge/Status-Deployed-success)

## Live Demo

**[Launch ScoutIQ](https://scoutiq-ahmed.streamlit.app/)**

ScoutIQ is an end-to-end machine learning platform designed
for football player scouting, statistical similarity analysis,
playing-style identification and data-driven recruitment.

The project combines sports analytics, machine learning,
data engineering and full-stack software development.

## Project Highlights

| Metric | Result |
|---|---:|
| Historical matches processed | 1,517 |
| Player-match records | 41,880 |
| Unique historical players | 2,166 |
| Eligible outfield profiles | 1,230 |
| European leagues | 4 |
| Position-specific recommendation models | 8 |
| Optimization configurations | 18 |
| Missing matches | 0 |

## Core Features

- Interactive player exploration
- KNN player recommendation engine
- Cosine similarity analysis
- Position-specific performance modeling
- K-Means playing-style clustering
- PCA dimensionality reduction
- Explainable player recommendations
- Percentile-based radar comparisons
- Custom weighted recruitment rankings
- Interactive model evaluation dashboard
- FastAPI REST backend
- Automated testing

## System Architecture

```mermaid
flowchart TD
    A[Football Event Data] --> B[Concurrent Data Pipeline]
    B --> C[Feature Engineering]
    C --> D[Season-Level Player Profiles]
    D --> E[Machine Learning Engine]
    E --> F[KNN and Cosine Similarity]
    E --> G[K-Means and PCA]
    E --> H[Recruitment Ranking]
    F --> I[Application Layer]
    G --> I
    H --> I
    I --> J[Streamlit Dashboard]
    I --> K[FastAPI REST Backend]
```

## Machine Learning Methodology

### Data Engineering

- Automated extraction of football events and lineups
- Concurrent match processing
- Persistent checkpointing
- Error handling and retries
- Data quality validation
- Playing-time normalization
- Season-level player aggregation

### Feature Engineering

Player performance features include:

- Goals and expected goals per 90
- Shots and assists per 90
- Passing accuracy
- Key passes
- Successful dribbles
- Tackles and interceptions
- Pressures and ball recoveries
- Carries and possession losses

### Recommendation Engine

Eight position-specific recommendation models compare
players using standardized performance features.

Two similarity methods are supported:

- Euclidean distance using K-Nearest Neighbors
- Cosine similarity

### Unsupervised Learning

K-Means clustering identifies statistical playing-style
groups, while PCA provides two-dimensional visualizations
of the original multidimensional feature space.

### Explainable AI

Feature-level squared-distance decomposition explains
which performance metrics contribute most to differences
between two player profiles.

## Model Evaluation

| Evaluation | Result |
|---|---:|
| KNN vs cosine top-10 agreement | 69.87% |
| Mean clustering ARI | 0.9191 |
| Highest PCA explained variance | 71.03% |
| Baseline temporal stability | 20.00% |
| Random recommendation baseline | 8.60% |
| Baseline lift over random | 2.33x |
| Highest experimental temporal overlap | 47.41% |

Temporal validation was conducted using chronological
match subsets from the 2015/2016 season.

The highest experimental overlap was obtained using
cosine similarity, a top-20 recommendation list and
a minimum of 900 minutes in each validation period.

These metrics measure recommendation agreement and
stability, not classification accuracy or transfer success.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Backend | FastAPI |
| Frontend | Streamlit |
| Visualization | Plotly, Matplotlib |
| Database | SQLite, PostgreSQL configuration |
| Testing | Pytest |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |
| Deployment | Streamlit Community Cloud |

## Project Structure

```text
ScoutIQ/
├── backend/
├── frontend/
├── standalone/
├── tests/
├── .github/workflows/
├── .streamlit/
├── streamlit_app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── setup_windows.bat
├── start_windows.bat
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/AhmedAmir1127-M2/ScoutIQ.git
cd ScoutIQ
```

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
pip install -r requirements.txt
```

Activate the virtual environment before installing dependencies
and running the application.

Run the standalone public demonstration:

```bash
python -m streamlit run streamlit_app.py
```

The historical-data application requires separately
available local datasets and model artifacts.

## Data Source and Attribution

Historical research was conducted using StatsBomb Open Data.

Data source:
https://github.com/hudl/open-data

Season: 2015/2016

The historical analysis covers the Premier League,
La Liga, Serie A and Ligue 1.

The publicly deployed demonstration uses clearly labelled
fictional player profiles. Historical datasets are not
redistributed through this repository.

ScoutIQ is an independent educational portfolio project
and is not affiliated with StatsBomb.

## Limitations

- Historical research covers one football season.
- Playing-style clusters show substantial overlap.
- Recommendations are influenced by tactical roles,
  playing time and team context.
- Recommendation consistency does not guarantee
  successful player recruitment.
- Optimization results are exploratory rather than
  independent out-of-sample performance estimates.
- The public demonstration uses fictional data.

## Future Improvements

- Multi-season validation
- League-strength adjustments
- Team-possession normalization
- Expected threat modeling
- Advanced player embeddings
- Transfer market valuation
- Live football data integration

## Developer

**Ahmed Amir**

AI and Machine Learning Portfolio

- GitHub: https://github.com/AhmedAmir1127-M2
- Live Application: https://scoutiq-ahmed.streamlit.app/

---

Built to demonstrate applied machine learning,
data engineering and intelligent software development.
