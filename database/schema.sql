-- -- Schema for EduQualityDB. Safe to re-run: tables are dropped and recreated.
-- -- No GO statements and no semicolons inside comments (load_data.py splits on semicolons).

-- DROP TABLE IF EXISTS Recommendations;
-- DROP TABLE IF EXISTS DepartmentQuality;
-- DROP TABLE IF EXISTS Predictions;
-- DROP TABLE IF EXISTS ModelMetrics;
-- DROP TABLE IF EXISTS Students;

-- CREATE TABLE Students (
--     student_id            VARCHAR(10)   NOT NULL PRIMARY KEY,
--     gender                VARCHAR(10)   NOT NULL,
--     age                   INT           NOT NULL,
--     department            VARCHAR(30)   NOT NULL,
--     attendance            DECIMAL(6,2)  NOT NULL,
--     midterm_score         DECIMAL(6,2)  NOT NULL,
--     final_score           DECIMAL(6,2)  NOT NULL,
--     assignments_avg       DECIMAL(6,2)  NOT NULL,
--     quizzes_avg           DECIMAL(6,2)  NOT NULL,
--     participation_score   DECIMAL(6,2)  NOT NULL,
--     projects_score        DECIMAL(6,2)  NOT NULL,
--     total_score           DECIMAL(8,4)  NOT NULL,
--     grade                 CHAR(1)       NOT NULL,
--     study_hours_per_week  DECIMAL(6,2)  NOT NULL,
--     extracurricular       VARCHAR(3)    NOT NULL,
--     internet_access       VARCHAR(3)    NOT NULL,
--     parent_education      VARCHAR(20)   NOT NULL,
--     family_income         VARCHAR(10)   NOT NULL,
--     stress_level          INT           NOT NULL,
--     sleep_hours           DECIMAL(4,1)  NOT NULL,
--     at_risk               BIT           NOT NULL
-- );

-- CREATE INDEX IX_Students_Department ON Students (department);

-- CREATE TABLE Predictions (
--     prediction_id      INT IDENTITY(1,1) PRIMARY KEY,
--     student_id         VARCHAR(10)   NOT NULL REFERENCES Students(student_id),
--     model_name         VARCHAR(40)   NOT NULL,
--     risk_probability   DECIMAL(5,4)  NOT NULL,
--     predicted_at_risk  BIT           NOT NULL,
--     risk_level         VARCHAR(10)   NOT NULL,
--     predicted_at       DATETIME2     NOT NULL DEFAULT SYSDATETIME()
-- );

-- CREATE INDEX IX_Predictions_Student ON Predictions (student_id);

-- CREATE TABLE DepartmentQuality (
--     department          VARCHAR(30)   NOT NULL PRIMARY KEY,
--     students            INT           NOT NULL,
--     at_risk_rate        DECIMAL(6,2)  NOT NULL,
--     avg_attendance      DECIMAL(6,2)  NOT NULL,
--     avg_participation   DECIMAL(6,2)  NOT NULL,
--     avg_study_hours     DECIMAL(6,2)  NOT NULL,
--     avg_stress          DECIMAL(4,2)  NOT NULL,
--     status              VARCHAR(10)   NOT NULL,
--     alerts_json         NVARCHAR(MAX) NULL,
--     computed_at         DATETIME2     NOT NULL DEFAULT SYSDATETIME()
-- );

-- CREATE TABLE Recommendations (
--     recommendation_id  INT IDENTITY(1,1) PRIMARY KEY,
--     target_type        VARCHAR(12)   NOT NULL,
--     target_id          VARCHAR(30)   NOT NULL,
--     rule_id            VARCHAR(10)   NOT NULL,
--     message            NVARCHAR(400) NOT NULL,
--     created_at         DATETIME2     NOT NULL DEFAULT SYSDATETIME()
-- );

-- CREATE INDEX IX_Recommendations_Target ON Recommendations (target_type, target_id);

-- CREATE TABLE ModelMetrics (
--     model_name            VARCHAR(40)   NOT NULL PRIMARY KEY,
--     is_selected           BIT           NOT NULL,
--     cv_accuracy           DECIMAL(6,4)  NOT NULL,
--     cv_precision          DECIMAL(6,4)  NOT NULL,
--     cv_recall             DECIMAL(6,4)  NOT NULL,
--     cv_f1                 DECIMAL(6,4)  NOT NULL,
--     cv_f1_std             DECIMAL(6,4)  NOT NULL,
--     cv_roc_auc            DECIMAL(6,4)  NOT NULL,
--     test_accuracy         DECIMAL(6,4)  NOT NULL,
--     test_precision        DECIMAL(6,4)  NOT NULL,
--     test_recall           DECIMAL(6,4)  NOT NULL,
--     test_f1               DECIMAL(6,4)  NOT NULL,
--     test_roc_auc          DECIMAL(6,4)  NOT NULL,
--     confusion_matrix_json NVARCHAR(200) NOT NULL,
--     best_params_json      NVARCHAR(400) NOT NULL
-- );


DROP TABLE IF EXISTS Recommendations;
DROP TABLE IF EXISTS DepartmentQuality;
DROP TABLE IF EXISTS Predictions;
DROP TABLE IF EXISTS ModelMetrics;
DROP TABLE IF EXISTS Students;

CREATE TABLE Students (
    student_id VARCHAR(10) NOT NULL PRIMARY KEY,
    gender VARCHAR(10) NOT NULL,
    age INT NOT NULL,
    department VARCHAR(30) NOT NULL,
    attendance DECIMAL(6,2) NOT NULL,
    midterm_score DECIMAL(6,2) NOT NULL,
    final_score DECIMAL(6,2) NOT NULL,
    assignments_avg DECIMAL(6,2) NOT NULL,
    quizzes_avg DECIMAL(6,2) NOT NULL,
    participation_score DECIMAL(6,2) NOT NULL,
    projects_score DECIMAL(6,2) NOT NULL,
    total_score DECIMAL(8,4) NOT NULL,
    grade CHAR(1) NOT NULL,
    study_hours_per_week DECIMAL(6,2) NOT NULL,
    extracurricular VARCHAR(3) NOT NULL,
    internet_access VARCHAR(3) NOT NULL,
    parent_education VARCHAR(20) NOT NULL,
    family_income VARCHAR(10) NOT NULL,
    stress_level INT NOT NULL,
    sleep_hours DECIMAL(4,1) NOT NULL,
    at_risk BOOLEAN NOT NULL
);

CREATE INDEX IX_Students_Department ON Students (department);

CREATE TABLE Predictions (
    prediction_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(10) NOT NULL,
    model_name VARCHAR(40) NOT NULL,
    risk_probability DECIMAL(5,4) NOT NULL,
    predicted_at_risk BOOLEAN NOT NULL,
    risk_level VARCHAR(10) NOT NULL,
    predicted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_Predictions_Students
        FOREIGN KEY (student_id) REFERENCES Students(student_id)
);

CREATE INDEX IX_Predictions_Student ON Predictions (student_id);

CREATE TABLE DepartmentQuality (
    department VARCHAR(30) NOT NULL PRIMARY KEY,
    students INT NOT NULL,
    at_risk_rate DECIMAL(6,2) NOT NULL,
    avg_attendance DECIMAL(6,2) NOT NULL,
    avg_participation DECIMAL(6,2) NOT NULL,
    avg_study_hours DECIMAL(6,2) NOT NULL,
    avg_stress DECIMAL(4,2) NOT NULL,
    status VARCHAR(10) NOT NULL,
    alerts_json JSON NULL,
    computed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Recommendations (
    recommendation_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    target_type VARCHAR(12) NOT NULL,
    target_id VARCHAR(30) NOT NULL,
    rule_id VARCHAR(10) NOT NULL,
    message VARCHAR(400) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IX_Recommendations_Target
ON Recommendations (target_type, target_id);

CREATE TABLE ModelMetrics (
    model_name VARCHAR(40) NOT NULL PRIMARY KEY,
    is_selected BOOLEAN NOT NULL,
    cv_accuracy DECIMAL(6,4) NOT NULL,
    cv_precision DECIMAL(6,4) NOT NULL,
    cv_recall DECIMAL(6,4) NOT NULL,
    cv_f1 DECIMAL(6,4) NOT NULL,
    cv_f1_std DECIMAL(6,4) NOT NULL,
    cv_roc_auc DECIMAL(6,4) NOT NULL,
    test_accuracy DECIMAL(6,4) NOT NULL,
    test_precision DECIMAL(6,4) NOT NULL,
    test_recall DECIMAL(6,4) NOT NULL,
    test_f1 DECIMAL(6,4) NOT NULL,
    test_roc_auc DECIMAL(6,4) NOT NULL,
    confusion_matrix_json VARCHAR(200) NOT NULL,
    best_params_json VARCHAR(400) NOT NULL
);
