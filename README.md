# Personal Growth System

A full-stack personal analytics, daily habit tracking, goal management, and machine-learning study-hour prediction web application built with **Python (Flask)**, **SQLite / PostgreSQL**, and **Scikit-Learn**.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-PostgreSQL-07405E?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![CI](https://github.com/Dileep-4321/personal_growth_system/actions/workflows/ci.yml/badge.svg)

---

## Overview

Personal Growth System helps students and professionals log daily habits—study hours, exercise, hydration, sleep, screen time, reading, mood, energy, and reflections—and transforms those logs into structured growth scores, statistical correlations, weekly trend reports, goal progress summaries, and cross-validated ML predictions for expected study hours.

## Problem Statement

Most habit trackers only store raw daily logs without quantifying overall progress or uncovering how lifestyle variables (such as sleep, screen time, exercise, mood, and energy) affect study output. This project addresses that gap by combining persistent daily check-ins with automated analytics, goal evaluation, rule-based coaching, and supervised regression modeling.

## Key Features

- **Daily Activity Check-In (`/daily-checkin`):** Records date, study hours, exercise minutes, water intake (litres converted to 250 ml glasses), sleep hours, screen time, reading minutes, mood, energy, and daily reflection.
- **Automated Multi-Model ML Pipeline (`services/ml_model.py`):**
  - Trains and compares **Linear Regression**, **Ridge Regression (`alpha=1.0`)**, and **Random Forest Regressor (`n_estimators=100`, `max_depth=4`)** using **K-Fold Cross-Validation** (`k = min(5, n)` once at least 10 valid records exist).
  - Automatically selects the lowest-MAE model, persists it with `joblib`, predicts study hours from the latest check-in, and logs prediction accuracy over time.
- **Growth Analytics Dashboard (`/dashboard`):** Computes domain-specific growth scores (Study, Fitness, Sleep, Self-Improvement, Overall), period-over-period improvement percentages, growth status (`Improving` / `Stable` / `Declining`), habit trends, weekly summaries, and Pearson correlation insights (sleep vs. mood, sleep vs. energy, screen time vs. sleep, study vs. energy).
- **Goal Tracking & Evaluation (`/goals`):** Supports creating and deleting personal targets, evaluating completion status (`Excellent`, `On Track`, `Needs Improvement`, `Behind Target`), and computing an aggregate Goal Achievement Score.
- **Intelligent Coach (`/coach`):** Generates daily priorities, warnings, recommendations, focus areas, and check-in streak metrics (`current_streak`, `best_streak`, `check_in_days`).
- **Records & Prediction History (`/records`, `/prediction-history`):** Inspect historical daily activity logs and compare predicted vs. actual study hours with recorded prediction error.
- **Dual Database Backend (`database/database.py`):** Uses **SQLite** (`database/app.db`) by default for zero-config local execution and automatically switches to **PostgreSQL** (`psycopg2` with `RealDictCursor`) when `DATABASE_URL` is configured (Render deployment ready).

## Screenshots

| GrowthOS Analytics Dashboard | Daily Habit Check-In |
| :---: | :---: |
| ![Dashboard](docs/screenshots/01_dashboard.png) | ![Daily Check-In](docs/screenshots/02_daily_checkin.png) |

| Goal Tracking & Evaluation | Intelligent AI Coach |
| :---: | :---: |
| ![Goals](docs/screenshots/03_goals.png) | ![AI Coach](docs/screenshots/04_coach.png) |

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask 3.1, Gunicorn |
| **Machine Learning & Data** | Scikit-Learn, Pandas, NumPy, Joblib |
| **Database** | SQLite (local default), PostgreSQL (`psycopg2-binary`) |
| **Frontend** | Jinja2 Templates, HTML5, CSS3 |

## Architecture

```mermaid
flowchart TD
    User[Browser Client] --> Flask[Flask App - app.py]
    Flask --> Analytics[Analytics & Coaching Engine<br/>services/analytics.py]
    Flask --> Goals[Goal Analysis Service<br/>services/goals.py]
    Flask --> ML[ML Training & Prediction<br/>services/ml_model.py]
    Flask --> DB[Database Abstraction Layer<br/>database/database.py]
    ML --> DB
    ML --> Model[(Serialized Model<br/>study_prediction_model.pkl)]
    DB --> SQLite[(SQLite - Local)]
    DB --> Postgres[(PostgreSQL - DATABASE_URL)]
```

## Project Structure

```text
personal_growth_system/
├── app.py                        # Flask routes and application entry point
├── requirements.txt              # Python dependencies
├── database/
│   └── database.py               # SQLite & PostgreSQL connection wrapper and schema setup
├── services/
│   ├── analytics.py              # Growth scoring, correlations, trends, streaks, coach logic
│   ├── goals.py                  # Goal evaluation and achievement scoring
│   └── ml_model.py               # K-Fold CV model selection (Linear, Ridge, Random Forest)
├── static/
│   └── style.css                 # Shared styling
├── templates/                    # Jinja2 HTML views (dashboard, checkin, goals, coach, records)
└── tests/
    └── test_smoke.py             # Route smoke tests and analytics/goal unit tests
```

## Database Schema

The application initializes three tables automatically on startup:

1. **`daily_activities`** — Stores daily check-in metrics (`date`, `study_hours`, `exercise_minutes`, `water_glasses`, `sleep_hours`, `screen_time_hours`, `reading_minutes`, `mood`, `energy`, `reflection`).
2. **`ml_predictions`** — Tracks `activity_id`, `prediction_date`, `predicted_study_hours`, `actual_study_hours`, `prediction_error`, and `model_name`.
3. **`goals`** — Stores user targets (`goal_type`, `target_value`, `period`, `created_at`).

## Web Routes Reference

| Method | Route | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Landing page |
| `GET`, `POST` | `/daily-checkin` | Render daily check-in form / submit entry and trigger ML update |
| `GET` | `/dashboard` | Growth scores, trends, correlations, weekly summary, and ML metrics |
| `GET` | `/records` | Historical daily activity records |
| `GET` | `/prediction-history` | Logged ML predictions vs. actual study hours and errors |
| `GET`, `POST` | `/goals` | List active goals with status analytics / create a new goal |
| `POST` | `/goals/delete/<int:goal_id>` | Delete a goal by ID |
| `GET` | `/coach` | Intelligent coaching insights, daily priority, and streak tracker |

## Installation & Setup

### Prerequisites
- Python 3.10+
- `pip` / virtual environment (`venv`)

### 1. Clone the repository
```bash
git clone https://github.com/Dileep-4321/personal_growth_system.git
cd personal_growth_system
```

### 2. Create and activate a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (optional)
Copy `.env.example` to `.env` if deploying with PostgreSQL or custom port settings:
```bash
cp .env.example .env
```
- Without `DATABASE_URL`, the app automatically uses local SQLite (`database/app.db`).
- Set `FLASK_DEBUG=true` only during local development.

## Running the Application

### Development
```bash
python3 app.py
```
Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser.

### Production (Gunicorn)
```bash
gunicorn app:app --bind 0.0.0.0:5001
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## ML Pipeline & Evaluation Limitations (Honest Assessment)

- **Features (`services/ml_model.py`):** `sleep_hours`, `exercise_minutes`, `screen_time_hours`, `mood`, and `energy` predict target `study_hours`.
- **Model Selection:** Once at least **10 valid records** exist, `compare_models()` evaluates **Linear Regression**, **Ridge Regression (`alpha=1.0`)**, and **Random Forest Regressor (`n_estimators=100`, `max_depth=4`)** via `KFold(n_splits=min(5, n), shuffle=True, random_state=42)` using MAE and $R^2$, then fits the lowest-MAE model on available data and persists it with `joblib`.
- **Known Limitations:**
  - **Small-Sample Variance:** Personal habit logs start with small sample sizes (10–60 days), where $R^2$ and MAE fluctuate noticeably as new habits are recorded.
  - **Temporal Ordering Caveat:** `KFold(shuffle=True)` evaluates randomized splits rather than strict forward-chaining `TimeSeriesSplit`, which can slightly overestimate accuracy when adjacent days are strongly autocorrelated.
  - **Scope:** Designed as a personal analytics and applied ML educational project—not a production forecasting system.

## Troubleshooting

- **ML model shows "Not enough data":** Log at least 10 daily check-ins via `/daily-checkin` before K-Fold model selection activates.
- **PostgreSQL connection error:** Unset `DATABASE_URL` to use local SQLite (`database/app.db`) automatically, or verify your PostgreSQL credentials and network access.

## Future Enhancements

- Add user authentication and multi-user data isolation.
- Extract inline CSS/JS from Jinja templates into modular static assets for easier maintenance.
- Add JSON REST API endpoints alongside server-rendered templates.
- Add interactive time-series charts and CSV data export.

## Contributing

Contributions and suggestions are welcome:
1. Fork the repository and create a feature branch (`git checkout -b feature/your-feature`).
2. Keep changes focused and ensure tests pass before opening a Pull Request.
3. Never commit `.env` files, database files (`*.db`), or credentials.

## License

This project is licensed under the [MIT License](LICENSE).
