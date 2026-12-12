# AI-Based Educational Quality Control System

An early-warning system that predicts which students are likely to struggle **while there is still time to help them**, checks whether each department meets its quality targets, and recommends what to do next. It combines **machine learning** (prediction) with a **rule-based knowledge system** (reasoning and recommendations) and presents everything in an interactive web dashboard.

> **Course:** Artificial Intelligence · **University:** Air University, Multan Campus · **Section:** BSCS-F-24-A

**Live demo:** [Website (Vercel)](https://aiproject-pearl-five.vercel.app) · [API docs (Render)](https://eduquality-api.onrender.com/docs)

> The free servers sleep when idle, so the first load can take up to a minute.

---

## Table of Contents

- [Problem](#problem)
- [Features](#features)
- [Dataset](#dataset)
- [How It Works](#how-it-works)
- [Results](#results)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Endpoints](#api-endpoints)
- [Deployment](#deployment)
- [Course Concepts Applied](#course-concepts-applied)
- [Limitations](#limitations)
- [Team](#team)

---

## Problem

Universities collect a lot of student data, but struggling students usually become visible only when final results arrive, which is too late to help. Departments can also fall below targets for attendance, participation or student wellbeing without anyone noticing. This project turns the data that already exists **during the semester** into early warnings and clear, explainable actions.

## Features

- **Early-warning prediction:** estimates each student's probability of finishing with grade D or F, using only mid-semester information.
- **Live prediction form:** enter a student's data and get the risk level, the main factors behind it, and recommendations.
- **Student explorer:** search, filter and sort 5,000 students by predicted risk, and open any record.
- **Department quality monitoring:** compares each department with its targets and shows Good, Warning or Critical status with the rules that fired.
- **Explainable recommendations:** every suggestion comes from a numbered IF–THEN rule, so it can be traced.
- **Model transparency page:** model comparison, confusion matrix, feature importance, and a data-leakage experiment.

## Dataset

**Student Performance & Behavior Dataset** (Kaggle): 5,000 student records and 23 attributes covering department, attendance, midterm and final scores, assignments, quizzes, participation, projects, grade, study hours, stress, sleep and family background.

| Item | Detail |
|---|---|
| Target label | `at_risk = 1` if the final grade is **D or F** (40.8% of students) |
| Used as model inputs | Attendance, midterm, assignments, quizzes, participation, study hours, stress, sleep, age, gender, department, extracurricular activities, internet access, parent education, family income |
| Deliberately excluded | `final_score`, `projects_score`, `total_score`, `grade`: the label is calculated from them, so using them would be **data leakage**, and they are not known mid-semester |
| Removed for privacy | First name, last name, email |

## How It Works

```
Kaggle CSV → Preprocessing → Train & compare 4 models → TiDB database → Rule-based knowledge base → FastAPI → Web dashboard
```

1. **Preprocessing** (`ml/preprocess.py`): rename columns, remove personal data, validate ranges, create the target label. Missing values are filled inside the model pipeline, using training data only.
2. **EDA** (`ml/eda.py`): charts and department statistics.
3. **Training** (`ml/train.py`): Decision Tree (entropy), Random Forest, Naïve Bayes and Logistic Regression are tuned, then compared with stratified 10-fold cross-validation and a held-out test set. The best model by **F1 for the at-risk class** is saved.
4. **Knowledge base** (`backend/rules.py`): a forward-chaining rule engine.
   - *Department rules* (D1–D8) raise alerts (high at-risk rate, low attendance, low participation, high stress, low study hours), then derive a status of Good, Warning or Critical from the alerts.
   - *Student rules* (S1–S10) turn a student's data and predicted risk into recommendations such as remedial sessions, attendance counselling, a wellbeing referral or a priority advisor meeting.
5. **Backend** (`backend/main.py`): FastAPI serves the data, runs live predictions and explains them with the model's coefficients.
6. **Frontend** (`frontend/`): plain HTML, CSS and JavaScript with Chart.js.

## Results

Evaluation uses stratified 10-fold cross-validation on 4,000 training students, plus a held-out test set of 1,000 students.

| Model | CV accuracy | CV recall | CV F1 | Test accuracy | Test F1 |
|---|---|---|---|---|---|
| Decision Tree (entropy) | 0.662 | 0.652 | 0.611 | 0.661 | 0.614 |
| Random Forest | 0.675 | 0.650 | 0.620 | 0.684 | 0.636 |
| Naïve Bayes | 0.688 | 0.506 | 0.569 | 0.688 | 0.564 |
| **Logistic Regression (selected)** | 0.684 | 0.682 | **0.638** | 0.681 | 0.632 |

**Selected model:** Logistic Regression, chosen by the highest cross-validated F1 for the at-risk class. Missing a struggling student is worse than a false alarm, so recall and F1 matter more than plain accuracy. The four models perform within a narrow range, so the choice favours the simplest, most explainable one.

**Data-leakage experiment:** adding `final_score` and `projects_score` raises accuracy from **67.5% to 90.2%**. That jump would be misleading for an early-warning system, because those scores do not exist yet when help is still possible.

**Department monitoring (current targets):** CS is **Critical** (5 alerts). Business, Engineering and Mathematics are **Warning**. Departments differ only slightly in this dataset, and the targets are policy values set by the team.

| Model comparison | Confusion matrix |
|---|---|
| ![Model comparison](docs/figures/09_model_comparison.png) | ![Confusion matrix](docs/figures/07_confusion_matrix.png) |

<img width="935" height="433" alt="image" src="https://github.com/user-attachments/assets/5aa7b139-7f78-4d74-a74f-9dc2f8bb1ddc" />
<img width="923" height="415" alt="image" src="https://github.com/user-attachments/assets/b3f01b92-b23f-4b9b-bcd8-908a31067fb2" />


## Tech Stack

| Layer | Technology |
|---|---|
| Machine learning | Python, scikit-learn, Pandas, NumPy, Matplotlib, Joblib |
| Backend | FastAPI, Uvicorn, SQLAlchemy, PyMySQL |
| Database | TiDB Cloud (MySQL-compatible). Developed on SQL Server and migrated for free hosting |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Hosting | Render (API), Vercel (website), TiDB Cloud (database) |

## Project Structure

```
AI_PROJECT/
├── backend/
│   ├── main.py               # FastAPI app and endpoints
│   ├── rules.py              # Knowledge base (forward chaining rules)
│   ├── build_knowledge.py    # Applies rules and saves results to the database
│   ├── schemas.py            # Input validation
│   └── db.py                 # Database connection
├── ml/
│   ├── config.py             # Paths, features, target, risk levels
│   ├── preprocess.py         # Data cleaning and labelling
│   ├── eda.py                # Exploratory analysis and charts
│   └── train.py              # Training, tuning and evaluation
├── database/
│   ├── schema.sql            # Table definitions
│   └── load_data.py          # Creates tables and loads data
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/                   # One file per page + shared core and config
├── models/                   # Saved model, metrics and predictions
├── data/                     # students.csv (raw), students_clean.csv
├── docs/                     # Reports and figures
├── requirements.txt
└── .env.example
```

## Getting Started

### Prerequisites

- Python 3.11 or newer
- A MySQL-compatible database (the project uses a free TiDB Cloud cluster)
- Git

### 1. Clone and install

```bash
git clone https://github.com/IbrahimUsman056/AI_PROJECT.git
cd AI_PROJECT
python -m venv venv
venv\Scripts\activate          # Windows. On macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Add the dataset

Download the **Student Performance & Behavior Dataset** from Kaggle and save it as `data/students.csv` (skip this if the file is already in the repository).

### 3. Run the machine learning pipeline

```bash
python ml/preprocess.py     # clean data, create the at-risk label
python ml/eda.py            # charts and department summary
python ml/train.py          # train, compare and save the best model
```

This creates `data/students_clean.csv`, the charts in `docs/figures/`, and the files in `models/`.

### 4. Configure the database

Copy `.env.example` to `.env` and fill in your connection string:

```
DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:4000/EduQualityDB?ssl_ca=PATH_TO_CA_FILE&ssl_verify_cert=true&ssl_verify_identity=true
```

Create the database named `EduQualityDB` on your server first. Never commit `.env`.

### 5. Load the data and apply the rules

```bash
python -m database.load_data        # creates tables, loads students, predictions and metrics
python -m backend.build_knowledge   # applies the rule base and stores alerts and recommendations
```

### 6. Start the website

```bash
python -m uvicorn backend.main:app --reload
```

Open <http://127.0.0.1:8000/> for the website, or <http://127.0.0.1:8000/docs> for the interactive API documentation.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/ping` | Wake the server (no database access) |
| GET | `/api/health` | Server and database check |
| GET | `/api/summary` | Overview cards and chart data |
| GET | `/api/students` | Student list (filters: `department`, `risk_level`, `search`, `sort`, `page`) |
| GET | `/api/students/{id}` | One student with prediction and recommendations |
| POST | `/api/predict` | Live prediction, top factors and recommendations |
| GET | `/api/departments/quality` | Department indicators, status and alerts |
| GET | `/api/rules` | All knowledge-base rules and thresholds |
| GET | `/api/model/metrics` | Model comparison, confusion matrix, feature importance |

## Deployment

| Part | Service | Settings |
|---|---|---|
| Database | TiDB Cloud (free tier) | Set `DATABASE_URL` as an environment variable |
| API | Render (free web service) | Build: `pip install -r requirements-render.txt` · Start: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT` |
| Website | Vercel (free) | Root directory: `frontend` · set `apiBase` in `frontend/js/config.js` to the Render address |

On Render, use the system certificate path in `DATABASE_URL`: `ssl_ca=/etc/ssl/certs/ca-certificates.crt`. Pin the Python version with a `.python-version` file.

## Course Concepts Applied

| Concept | Where it appears |
|---|---|
| Intelligent agents, PEAS | The system perceives student data, decides with a model and rules, and acts through alerts and recommendations |
| Decision Tree, entropy, information gain | `ml/train.py` (`criterion="entropy"`), tree rules in `docs/decision_tree_rules.txt` |
| Random Forest, Naïve Bayes, Logistic Regression | Model comparison in `ml/train.py` |
| Train/test split, K-fold cross-validation, confusion matrix, precision, recall, F1 | Model evaluation and selection |
| Knowledge-based agent, IF–THEN rules, forward chaining, TELL/ASK | `backend/rules.py` and `backend/build_knowledge.py` |

## Limitations

- Mid-semester indicators are only moderately related to the final outcome in this dataset, so accuracy is about two-thirds.
- The model flags more students than are actually at risk (about 47% predicted versus 40.8% actual) because it is tuned to catch at-risk students, which means some false alarms.
- Departments differ only slightly in this dataset, and the department targets are policy values chosen by the team, not findings.
- Predictions support academic advisors and do not replace human judgement.
- The free hosting tiers sleep when idle and are meant for demonstration, not production.

## Team
| Name | Role |
|---|---|
| Ibrahim Usman | Group leader |
| M. Abdullah | Team member |
| Aashir Hayat | Team member |

*Course instructor: Aatka Ali · Air University, Multan Campus*
