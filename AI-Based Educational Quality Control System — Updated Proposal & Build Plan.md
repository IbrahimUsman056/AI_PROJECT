# AI-Based Educational Quality Control System — Updated Proposal & Build Plan

Ibrahim Usman (Group Leader), M. Abdullah, Rao M. Aashir Hayat · CS344 Artificial Intelligence · BSCS-F-24-A · Air University Multan Campus · December 2026

## Part A — Updated Project Proposal

### 1. Project Information

| Item | Details |
| --- | --- |
| Project title | AI-Based Educational Quality Control System |
| Course | CS344 – Artificial Intelligence |
| Program/Section | BSCS-F-24-A |
| Group members | Ibrahim Usman (Leader), M. Abdullah, Rao M. Aashir Hayat |
| Technology stack | Python (scikit-learn), FastAPI, HTML/CSS/JavaScript, SQL Server |
| Viva date | 16 December 2026 |

### 2. Problem Statement

Educational institutions collect large amounts of student academic data, but struggling students are often identified too late, after final results are already out. At the same time, departments may have weak attendance, low participation or high academic risk that nobody notices until it shows up in results.

This project develops an AI-based system that analyzes student academic and behavioral records, predicts which students are academically at risk while there is still time to help them, detects department-level quality concerns using a rule-based knowledge system, and generates recommendations. Results are presented through an interactive web dashboard.

### 3. Project Objectives

- Clean, explore and analyze student performance data.
- Build an early-warning classifier that predicts academic risk using only information available during the semester.
- Train and compare several classifiers (Decision Tree, Random Forest, with Naïve Bayes and Logistic Regression as baselines) and select the best using cross-validation.
- Build a rule-based knowledge system that monitors department-level quality and raises alerts.
- Generate student-level and department-level recommendations using IF–THEN rules.
- Store data, predictions and alerts in SQL Server and serve them through a FastAPI backend.
- Present everything in an HTML/CSS/JS dashboard and deploy it live for free.

### 4. AI Concepts Applied (Mapped to the Course)

| AI concept | Course week / lab | Where it is used in the project |
| --- | --- | --- |
| Intelligent agents, PEAS | Week 2, Lab 3 | The whole system is described as a goal/utility-based agent: it perceives student data, predicts risk, and acts by raising alerts and recommendations. |
| Decision Tree (entropy, information gain) | Week 15, Content 3 | Main interpretable classifier; uses criterion="entropy" exactly as taught in class. |
| Random Forest | Extension of Decision Trees | Ensemble of trees; usually the most accurate model. |
| Naïve Bayes | Lab 10 | Baseline classifier for comparison. |
| Logistic Regression | Lab 11 | Baseline classifier; gives risk probabilities. |
| Train/test split, K-Fold cross-validation, confusion matrix, precision/recall/F1 | Lab 10, Lab 11 | Model evaluation and selection. |
| Knowledge-based agent, facts, IF–THEN rules, forward chaining, TELL/ASK | Weeks 9–10, Lab 9 | Department quality monitoring and recommendation engine. |
| K-Means clustering (optional stretch) | Week 15 | Grouping students into performance profiles. |

### 5. Proposed Methodology

1. Data collection: use the Kaggle Student Performance & Behavior dataset.
2. Data preprocessing: drop personal identifiers (names, emails), handle missing values, encode categorical attributes, and define the target label.
3. Exploratory data analysis: study grades, attendance, assessment scores, study hours, stress and sleep, and compare departments using charts and summary statistics.
4. Machine learning: train Decision Tree, Random Forest, Naïve Bayes and Logistic Regression classifiers; evaluate them with a stratified train/test split and stratified 10-fold cross-validation; select the best model based mainly on recall and F1-score for the at-risk class.
5. Quality monitoring: a rule-based knowledge system computes department facts (risk rate, average attendance, participation, etc.) and fires IF–THEN rules to raise alerts and assign a quality status.
6. Recommendation system: student-level and department-level rules generate specific, explainable recommendations.
7. Storage and backend: SQL Server stores students, predictions, alerts and recommendations; FastAPI exposes them as a REST API and serves live predictions from the saved model.
8. Dashboard: an HTML/CSS/JS frontend (with Chart.js) displays analysis, predictions, alerts, recommendations and model evaluation.
9. Deployment: the system is deployed live on free hosting services.

### 6. Dataset

Dataset: Student Performance & Behavior Dataset (Kaggle), about 5,000 records and 23 attributes. Attributes include department, gender, age, attendance, midterm and final scores, assignment and quiz averages, participation, project scores, total score, grade, weekly study hours, extracurricular activities, internet access, parent education level, family income level, stress level and sleep hours.

Target label: a student is labelled At Risk (1) if their final grade is D or F, otherwise Not At Risk (0). Confirm the exact grade values after loading the data and document the final rule in the report.

Avoiding data leakage (important for the viva): Total\_Score and Grade are calculated from the other score columns, and the label is calculated from Grade. If Total\_Score, Grade, Final\_Score or Projects\_Score were used as inputs, the model would simply copy the answer and show unrealistically high accuracy. These columns are therefore excluded from the features. The model uses only information that is available mid-semester (attendance, midterm, assignments, quizzes, participation, study hours, stress, sleep and background attributes). This makes it a genuine early-warning system.

Privacy: student names and emails are dropped before storage and are never shown on the live website.

### 7. Tools and Technologies

| Layer | Tools |
| --- | --- |
| Data and ML | Python, Pandas, NumPy, scikit-learn, Matplotlib, Joblib |
| Database | Microsoft SQL Server (Express/Developer edition locally, Azure SQL Database when deployed), SSMS |
| Backend | FastAPI, Uvicorn, SQLAlchemy, pymssql |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Version control | Git and GitHub |
| Hosting | Render (backend and frontend), Azure SQL Database free offer (database) |

### 8. System Architecture

The system has four layers that work in sequence:

1. ML pipeline (offline Python scripts): preprocesses the dataset, trains and compares models, and saves the best pipeline as a .joblib file together with its evaluation metrics.
2. Database (SQL Server): stores the cleaned student records, the predicted risk for every student, department quality results, recommendations and model metrics.
3. Backend (FastAPI): loads the saved model, runs the knowledge-base rules, reads from and writes to SQL Server, and exposes REST endpoints.
4. Frontend (HTML/CSS/JS): calls the API with fetch() and displays dashboards, tables, charts and forms.

### 9. Expected Outcomes

- Identification of academic performance patterns across students and departments.
- A validated early-warning model that predicts at-risk students, with documented accuracy, precision, recall, F1 and cross-validation scores.
- Department-level quality alerts produced by an explainable rule-based system.
- Specific recommendations for students and departments.
- A working, publicly accessible web dashboard.

### 10. Final Deliverables

Working AI-based web dashboard (live link), trained machine learning models, source code on GitHub, project report using the course template (printed and digital), and a demonstration video using the PPT template.

## Part B — What the Website Will Do

The website is a dashboard for academic staff. It has five pages.

### Page 1: Overview Dashboard

Shows summary cards (total students, number and percentage of at-risk students, average attendance, average score), a grade distribution chart, an at-risk percentage by department chart, and a short list of active quality alerts.

### Page 2: Students

A searchable, filterable table of all students showing Student ID, department, attendance, midterm score, predicted risk (At Risk / Not At Risk) and risk probability. Users can filter by department and risk level and sort by probability. Clicking a student opens a detail panel with their metrics, predicted risk and the recommendations that applied to them.

### Page 3: Predict Risk

A form where a user enters a student's mid-semester data (attendance, midterm, assignments, quizzes, participation, study hours, stress, sleep, department and background attributes). The backend runs the trained model and returns the predicted risk, its probability, and the rule-based recommendations that apply. This is the main live AI demonstration for the viva.

### Page 4: Department Quality

One card per department showing its key metrics compared with the thresholds, a status badge (Good, Warning or Critical), the rules that fired and why, and department-level recommendations. A comparison chart shows all departments side by side.

### Page 5: How the AI Works

Shows the model comparison table (accuracy, precision, recall, F1, cross-validation mean and standard deviation), the confusion matrix of the selected model, a feature-importance chart, the top levels of the Decision Tree as readable IF–THEN rules, and the list of knowledge-base rules. This page helps examiners see the AI clearly.

### API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /api/summary | Data for the overview cards and charts |
| GET | /api/students | Student list with filters (department, risk) and paging |
| GET | /api/students/{id} | One student's details, prediction and recommendations |
| POST | /api/predict | Live prediction and recommendations for submitted data |
| GET | /api/departments/quality | Department metrics, status, fired rules and recommendations |
| GET | /api/model/metrics | Model comparison, confusion matrix, feature importance |

## Part C — Build Plan by Phase

Today is Friday 11 December and the viva is Wednesday 16 December, so the plan fits into five working days.

### Phase 0 — Setup (Day 1, 11 Dec)

1. Create the GitHub repository and add all members.
2. Create the folder structure: data/, ml/, backend/, frontend/, database/, docs/.
3. Install SQL Server Express (or Developer edition) and SSMS locally.
4. Create a Python virtual environment and install pandas, numpy, scikit-learn, matplotlib, joblib, fastapi, uvicorn, sqlalchemy and pymssql. Save them in requirements.txt.
5. Download the dataset into data/.

### Phase 1 — Data Preprocessing and EDA (Day 1, 11 Dec)

1. Load the CSV with Pandas and check shape, data types, missing values and duplicates.
2. Drop names and emails.
3. Fill missing numeric values with the median and missing categorical values with the most frequent value.
4. Create the target column at\_risk from Grade (D or F → 1, otherwise 0) and check class balance.
5. Produce EDA charts with Matplotlib: grade distribution, attendance vs total score, study hours vs score, department comparison, and a correlation heatmap. Save them in docs/ for the report.
6. Record observations, for example which features relate most strongly to risk and whether departments differ much.

### Phase 2 — Machine Learning (Day 2, 12 Dec)

1. Choose the feature list (no leakage columns) and split the data 80/20 with stratification and random\_state=42.
2. Build a scikit-learn Pipeline with a ColumnTransformer that encodes categorical columns and scales numeric columns where needed, so the API uses exactly the same preprocessing.
3. Train four models: DecisionTreeClassifier(criterion="entropy", max\_depth around 5, class\_weight="balanced"), RandomForestClassifier(n\_estimators=100, max\_depth around 10, class\_weight="balanced"), GaussianNB, and LogisticRegression(max\_iter=1000).
4. Evaluate each with accuracy, precision, recall, F1, a confusion matrix and stratified 10-fold cross-validation.
5. Select the best model, giving most weight to recall and F1 for the at-risk class, because missing a struggling student is worse than a false alarm.
6. Export the Decision Tree's top levels as text rules with export\_text and save Random Forest feature importances.
7. Save the chosen pipeline with Joblib and save all metrics as JSON.
8. Run the model on all students to produce a predicted label and probability for each.

### Phase 3 — Database (Day 2, 12 Dec)

Create database/schema.sql with these tables:

| Table | Contents |
| --- | --- |
| Students | Cleaned student attributes (no names or emails) |
| Predictions | student\_id, model\_name, risk\_label, risk\_probability, predicted\_at |
| DepartmentQuality | department, computed metrics, status, fired rules, computed\_at |
| Recommendations | target (student or department), target\_id, rule\_id, message |
| ModelMetrics | model\_name, accuracy, precision, recall, f1, cv\_mean, cv\_std, confusion matrix |

Write a load script that inserts the cleaned data and the predictions into SQL Server using SQLAlchemy.

### Phase 4 — Knowledge Base, Recommendations and Backend (Day 3, 13 Dec)

Knowledge base for department quality. The system first TELLs the knowledge base facts about each department (at-risk rate, average attendance, average participation, average stress, average study hours), then applies forward chaining:

- R1: IF at-risk rate > 25% THEN alert HighAcademicRisk.
- R2: IF average attendance < 75% THEN alert LowAttendance.
- R3: IF average participation is below the overall average by a set margin THEN alert LowParticipation.
- R4: IF average stress ≥ 7 THEN alert WellbeingConcern.
- R5: IF average study hours are below the agreed minimum THEN alert LowStudyEngagement.
- R6 (derived): IF 2 or more alerts THEN status Critical; IF exactly 1 alert THEN Warning; otherwise Good.

Set the final thresholds after EDA so they suit the data scale, and record them in the report. Each alert maps to a department recommendation (for example, LowAttendance → introduce attendance monitoring and early contact with absent students).

Student recommendation rules:

- IF attendance < 75% THEN recommend attendance counselling.
- IF midterm score is below the passing level THEN recommend remedial sessions.
- IF assignment average is low THEN recommend assignment support and deadline planning.
- IF study hours are low THEN recommend a structured weekly study plan.
- IF stress ≥ 8 OR sleep < 5 hours THEN recommend a wellbeing referral.
- IF predicted At Risk with probability ≥ 0.7 THEN mark as priority for an advisor meeting.

Backend tasks:

1. Create backend/db.py for the SQL Server connection, reading credentials from environment variables.
2. Create backend/rules.py for the knowledge base and recommendation rules.
3. Create backend/main.py with the endpoints listed in Part B, input validation with Pydantic models, and CORS settings.
4. Load the Joblib model once at startup.
5. Test every endpoint in FastAPI's built-in /docs page.

### Phase 5 — Frontend (Day 4, 14 Dec)

1. Build index.html with a sidebar for the five pages and simple, consistent CSS.
2. Write app.js to call the API with fetch() and render tables and Chart.js charts.
3. Build the Predict Risk form with input validation and a clear result card showing the risk label, probability and recommendations.
4. Add loading and error messages so the page never looks broken while the server is waking up.
5. Let FastAPI serve the frontend folder with StaticFiles, so the whole site runs from one link.

### Phase 6 — Free Live Deployment (Day 4, 14 Dec)

Database on Azure SQL Database:

1. Sign up for Azure for Students with your university email. At the time of writing it gives free credit without a credit card, and Azure SQL Database has a free offer for small databases. Check Azure's current terms before signing up.
2. Create an Azure SQL Database using the free offer and set it to pause, not charge, when free limits run out.
3. Run schema.sql and the load script against the Azure database.
4. In the server's networking settings, allow the backend's outbound IP addresses. Render shows these in its dashboard.

Backend and frontend on Render:

1. Push the code to GitHub.
2. On Render, create a free Web Service from the repository.
3. Build command: pip install -r requirements.txt.
4. Start command: uvicorn backend.main:app --host 0.0.0.0 --port $PORT.
5. Add environment variables for the database server, name, user and password. Never commit passwords to GitHub.
6. Use pymssql for the connection. It installs from pip and does not need the Microsoft ODBC driver, which Render's free environment does not include.
7. Keep the saved model small (for example, limit Random Forest depth) to fit within the free tier's memory.

Important notes:

- Render's free services sleep after a period of inactivity, so the first visit can take up to about a minute. Open the site a few minutes before the viva.
- Keep a fully working local copy (local SQL Server and uvicorn) as a backup, since the viva is in the lab and internet may be unreliable.
- Alternative frontend host: GitHub Pages or Netlify can host the frontend folder if you prefer a separate deployment; in that case set CORS on the backend to allow that domain.

### Phase 7 — Testing, Report, Video and Viva Preparation (Day 5, 15 Dec)

1. Test all pages and endpoints, including invalid form input.
2. Add comments and docstrings to all code, and write a README with setup steps and the live link.
3. Fill the report template: problem, objectives, PEAS description, dataset, preprocessing, EDA charts, model comparison table, confusion matrix, knowledge-base rules, architecture diagram, screenshots and conclusion. Make sure every number in the report matches the real output.
4. Record the demo video with the PPT template, showing each page and a live prediction.
5. Rehearse viva answers (see the checklist below).
6. After the viva, push the final version to GitHub and share the link as instructed.

## Part D — Team Split and Schedule

### Suggested Roles

| Member | Main responsibility | Also helps with |
| --- | --- | --- |
| Ibrahim Usman (Leader) | Data preprocessing, EDA, ML training and evaluation | Integration, report results section |
| M. Abdullah | SQL Server schema, FastAPI backend, knowledge-base rules, deployment | API documentation |
| Rao M. Aashir Hayat | Frontend dashboard and charts | Report writing, demo video |

### Day-by-Day Schedule

| Day | Date | Work |
| --- | --- | --- |
| 1 | Fri 11 Dec | Phase 0 setup, Phase 1 preprocessing and EDA |
| 2 | Sat 12 Dec | Phase 2 ML, Phase 3 database |
| 3 | Sun 13 Dec | Phase 4 knowledge base, recommendations and API; frontend skeleton starts |
| 4 | Mon 14 Dec | Phase 5 frontend, Phase 6 deployment |
| 5 | Tue 15 Dec | Phase 7 testing, report, video and rehearsal |
| Viva | Wed 16 Dec | Demonstration and viva; GitHub submission afterwards |

If time runs short, cut the optional K-Means stretch goal and the separate frontend hosting first. Never cut model evaluation or the report.

## Part E — Viva Preparation Checklist

Be ready to explain:

- Why this is an AI project: it uses supervised learning for prediction and a knowledge-based agent for reasoning, and can be described with PEAS.
- PEAS: Performance (correctly identify at-risk students and weak departments), Environment (student and department records), Actuators (alerts, recommendations, dashboard), Sensors (database records and form inputs).
- How entropy and information gain choose the Decision Tree's splits, and why the tree is easy to interpret.
- Why Random Forest usually beats a single tree (many trees on random samples and features, majority vote, less overfitting).
- Why Final\_Score, Total\_Score and Grade are excluded (data leakage) and what that does to accuracy.
- Why recall on the at-risk class matters more than plain accuracy.
- What K-fold cross-validation shows that a single split cannot.
- How the department rules use forward chaining to derive new facts (alerts, then status) from known facts.
- The limitations: one dataset, thresholds set by the team, predictions support rather than replace staff judgement.
