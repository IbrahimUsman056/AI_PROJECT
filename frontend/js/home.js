"use strict";

Pages.home = async function (token) {
  const steps = [
    ["1", "Dataset", "5,000 student records from Kaggle: scores, attendance, study habits and background.", "CSV file"],
    ["2", "Preprocessing", "Remove names and emails, check data quality and create the at-risk label (final grade D or F).", "Python, Pandas"],
    ["3", "Machine learning", "Train four classifiers, tune them, compare with 10-fold cross-validation and keep the best.", "scikit-learn"],
    ["4", "Database", "Store students, predictions, department results and recommendations.", "SQL Server"],
    ["5", "Knowledge base", "IF-THEN rules turn data and predictions into department alerts and student recommendations.", "Forward chaining"],
    ["6", "Dashboard", "Staff browse results, filter students and run live predictions.", "FastAPI, HTML/CSS/JS"],
  ];
  const flow = steps.map(([n, title, text, tech], i) => `
    <div class="flow-step"><div class="flow-num">${n}</div><h4>${title}</h4><p>${text}</p><span class="chip">${tech}</span></div>
    ${i < steps.length - 1 ? '<div class="flow-arrow">&#10140;</div>' : ""}`).join("");

  const html = `
    <section class="hero">
      <h1>AI-Based Educational Quality Control System</h1>
      <p>A system that finds students who are likely to struggle <strong>while there is still time to help them</strong>, checks
      whether each department meets its quality targets, and suggests what to do next. It combines machine learning for
      prediction with a rule-based knowledge system for reasoning and recommendations.</p>
      <div class="btn-row">
        <a class="btn" href="#predict" style="text-decoration:none">Try a live prediction</a>
        <a class="btn ghost" href="#overview" style="text-decoration:none">Open the dashboard</a>
      </div>
    </section>

    <h2 class="section-title">The problem</h2>
    <div class="panel">
      <p class="sub" style="margin:0">Universities collect large amounts of student data, but struggling students usually become visible only when final
      results arrive, which is too late to help. Departments can also drift below their targets for attendance, participation
      or student wellbeing without anyone noticing. This project turns the data that already exists during the semester into
      early warnings and clear, explainable actions.</p>
    </div>

    <h2 class="section-title">How this project helps</h2>
    <div class="three">
      <div class="panel"><h3>Teachers and advisors</h3>
        <p class="sub" style="margin:0">See a ranked list of students by predicted risk, open any student to see the reasons, and get specific
        suggestions such as remedial sessions, attendance counselling or a wellbeing referral. A priority list marks the students
        who need a meeting first.</p></div>
      <div class="panel"><h3>Department heads and quality office</h3>
        <p class="sub" style="margin:0">Compare departments against targets for at-risk rate, attendance, participation, stress and study hours.
        Each alert names the rule that caused it and recommends an action, so every conclusion can be traced and explained.</p></div>
      <div class="panel"><h3>Students</h3>
        <p class="sub" style="margin:0">Students benefit through earlier support. Because the model only uses information available in the middle
        of the semester, help can start before final exams, when it can still change the outcome.</p></div>
    </div>

    <h2 class="section-title">The dataset</h2>
    <div class="cards">
      ${card("Students", "5,000", "records in the Kaggle dataset")}
      ${card("Original attributes", "23", "scores, attendance, habits, background")}
      ${card("Departments", "4", "Business, CS, Engineering, Mathematics")}
      ${card("Finished with D or F", "40.8%", "these students are labelled at risk", "bad")}
    </div>
    <div class="three">
      <div class="panel"><h3>Used by the model</h3>
        <p class="sub" style="margin:0">Attendance, midterm score, assignments, quizzes, participation, study hours, stress, sleep, age, gender,
        department, extracurricular activities, internet access, parent education and family income.</p></div>
      <div class="panel"><h3>Deliberately not used</h3>
        <p class="sub" style="margin:0">Final exam, project score, total score and grade. The grade is calculated from them, so using them would let the
        model copy the answer, and they are not known mid-semester anyway. The <a href="#ai">AI page</a> shows how much this changes the accuracy.</p></div>
      <div class="panel"><h3>Removed for privacy</h3>
        <p class="sub" style="margin:0">First names, last names and emails are removed before anything is stored. Students appear on this site only by ID.</p></div>
    </div>

    <h2 class="section-title">How it works: the flow</h2>
    <div class="flow">${flow}</div>

    <h2 class="section-title">What happens when you click "Predict"</h2>
    <div class="panel">
      <div class="mini-flow">
        <span>Enter mid-semester data</span><i>&#10140;</i>
        <span>Browser sends it to the FastAPI server</span><i>&#10140;</i>
        <span>Saved model returns a risk probability</span><i>&#10140;</i>
        <span>Knowledge base applies its rules</span><i>&#10140;</i>
        <span>Risk, reasons and recommendations are shown</span>
      </div>
    </div>

    <h2 class="section-title">AI techniques used</h2>
    <div class="panel">
      <p>
        <span class="chip">Logistic Regression</span> <span class="chip">Decision Tree (entropy)</span>
        <span class="chip">Random Forest</span> <span class="chip">Naive Bayes</span>
        <span class="chip">10-fold cross-validation</span> <span class="chip">Knowledge-based agent</span>
        <span class="chip">Forward chaining</span> <span class="chip">IF-THEN rules</span>
      </p>
      <p class="sub" style="margin:0">The whole system behaves like an intelligent agent. It <strong>perceives</strong> student and department data,
      <strong>decides</strong> using a trained model and a rule base, and <strong>acts</strong> by raising alerts and recommendations.</p>
    </div>

    <h2 class="section-title">Explore the site</h2>
    <div class="three">
      <a class="panel link-panel" href="#overview"><h3>Overview</h3><p class="muted" style="margin:0">Totals, grades and risk levels</p></a>
      <a class="panel link-panel" href="#students"><h3>Students</h3><p class="muted" style="margin:0">Search, filter and open student records</p></a>
      <a class="panel link-panel" href="#predict"><h3>Predict Risk</h3><p class="muted" style="margin:0">Run the model on a new student</p></a>
      <a class="panel link-panel" href="#departments"><h3>Department Quality</h3><p class="muted" style="margin:0">Targets, alerts and recommendations</p></a>
      <a class="panel link-panel" href="#ai"><h3>How the AI Works</h3><p class="muted" style="margin:0">Model comparison, accuracy and rules</p></a>
    </div>

    <div class="panel note-box">
      <h3>Please note</h3>
      <ul class="note-list">
        <li>Accuracy is about two-thirds, because mid-semester indicators only partly predict the final result in this dataset.</li>
        <li>Departments differ only slightly in this dataset, and the department targets are policy values set by the project team.</li>
        <li>Predictions support academic advisors and do not replace their judgement.</li>
      </ul>
    </div>`;
  render(token, html);
};