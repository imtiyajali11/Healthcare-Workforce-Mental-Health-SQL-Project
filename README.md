# Healthcare Workforce Mental Health SQL Project

## Project Overview

This project analyzes a synthetic healthcare workforce mental health dataset from Kaggle. The goal is to identify which roles, departments, and workplace conditions are most associated with high stress, burnout, mental-health absences, and turnover intention.

The analysis is SQL-first: the notebook loads the CSV, cleans column names, creates an in-memory SQLite table, and answers the case-study questions with SQL queries.

## Business Questions

1. Which job roles and departments experience the highest stress and burnout rates?
2. How does burnout frequency affect job satisfaction and turnover intention?
3. What workplace factors contribute most to mental health absences?
4. Do employees with access to Employee Assistance Programs show lower burnout and absenteeism rates?
5. Which employee groups should be prioritized for retention and mental-health interventions?

## Dataset

Source file expected:

`Healthcare Workforce Mental Health Dataset.csv`

The raw dataset is not committed in this repository. Download it from Kaggle, then place it in the local `data/` folder:

```text
data/Healthcare Workforce Mental Health Dataset.csv
```

The notebook also works in Kaggle by searching `/kaggle/input` for a CSV with `healthcare` or `mental` in the filename.

## Columns

| Column | Description |
|---|---|
| Employee ID | Unique employee identifier |
| Employee Type | Healthcare role |
| Department | Department or work area |
| Workplace Factor | Main workplace challenge |
| Stress Level | Workplace stress score from 1 to 10 |
| Burnout Frequency | Never, Occasionally, or Often |
| Job Satisfaction | Satisfaction score from 1 to 5 |
| Access to EAPs | Employee Assistance Program access |
| Mental Health Absences | Mental health-related absence days |
| Turnover Intention | Whether the employee is considering leaving |

## Key Findings

- The dataset contains 5,000 employee records with no missing values.
- Average stress level is 7.33 out of 10.
- 44.42% of employees report burnout often.
- 66.70% of employees report turnover intention.
- ICU, General Practice, and General Medicine show the highest critical-risk rates.
- Critical Care Nurses, Physicians in General Practice, and Registered Nurses have the highest combined stress, burnout, and low-satisfaction risk.
- Employees reporting burnout often have lower average job satisfaction, higher absence days, and a higher turnover rate than employees who never report burnout.
- Heavy Workload, Safety Concerns, and Work-Life Imbalance are the workplace factors most associated with absences and turnover risk.
- Employees with EAP access have materially fewer average mental-health absence days, though burnout and turnover rates are not lower in this synthetic sample.

## Project Structure

```text
.
├── README.md
├── requirements.txt
├── data/
│   └── .gitkeep
├── docs/
│   ├── data_dictionary.md
│   └── project_summary.md
├── notebooks/
│   └── healthcare_workforce_mental_health_sql_project.ipynb
├── outputs/
│   └── .gitkeep
├── sql/
│   └── healthcare_workforce_mental_health_analysis.sql
└── src/
    └── healthcare_workforce_analysis.py
```

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the Python analysis script:

```bash
python src/healthcare_workforce_analysis.py
```

Or open the notebook:

```text
notebooks/healthcare_workforce_mental_health_sql_project.ipynb
```

## Upload to GitHub

From the folder that contains this project:

```bash
cd healthcare-workforce-mental-health-sql
git init
git add .
git commit -m "Add healthcare workforce mental health SQL project"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```

Before pushing, make sure the raw Kaggle CSV is not staged. The `.gitignore` keeps `data/*.csv` out of Git by default.

## SQL Design Notes

The analysis creates a cleaned SQL table named `healthcare_workforce` with snake_case columns. It also adds derived flags:

- `high_stress_flag`: stress level >= 7
- `low_satisfaction_flag`: job satisfaction <= 2
- `burnout_often_flag`: burnout frequency = Often
- `turnover_flag`: turnover intention = Yes
- `eap_flag`: access to EAPs = Yes
- `risk_segment`: Critical, High, Moderate, or Lower

These derived fields make the SQL queries easier to read and suitable for dashboarding.

## Recommendations

- Prioritize ICU, General Medicine, and General Practice for retention and wellbeing interventions.
- Investigate Heavy Workload, Safety Concerns, and Work-Life Imbalance as operational drivers of burnout and absences.
- Expand EAP access and measure adoption, not only availability.
- Track employees with high stress, low satisfaction, and frequent burnout as a critical risk segment.

## Limitations

- The dataset is synthetic and should be used for portfolio, SQL, dashboarding, and analytics practice.
- Results show association, not causation.
- EAP access is binary; the data does not show EAP utilization, quality, or timing.
# Healthcare-Workforce-Mental-Health-SQL-Project

## Author
Imtiyaj Ali Shaikh
