# Data Dictionary

| Original Column | SQL Column | Type | Notes |
|---|---|---|---|
| Employee ID | employee_id | Text | Unique employee identifier |
| Employee Type | employee_type | Text | Healthcare workforce role |
| Department | department | Text | Employee department |
| Workplace Factor | workplace_factor | Text | Primary workplace challenge |
| Stress Level | stress_level | Integer | Workplace stress score |
| Burnout Frequency | burnout_frequency | Text | Never, Occasionally, Often |
| Job Satisfaction | job_satisfaction | Integer | Satisfaction score from 1 to 5 |
| Access to EAPs | access_to_eaps | Text | Yes or No |
| Mental Health Absences | mental_health_absences | Integer | Mental health-related absence days |
| Turnover Intention | turnover_intention | Text | Yes or No |

## Derived Fields

| Derived Field | Logic |
|---|---|
| high_stress_flag | `stress_level >= 7` |
| low_satisfaction_flag | `job_satisfaction <= 2` |
| burnout_often_flag | `burnout_frequency = 'Often'` |
| turnover_flag | `turnover_intention = 'Yes'` |
| eap_flag | `access_to_eaps = 'Yes'` |
| risk_segment | Critical, High, Moderate, or Lower based on stress, satisfaction, and burnout |

## Risk Segment Logic

| Segment | Definition |
|---|---|
| Critical | Stress level >= 7, job satisfaction <= 2, and burnout frequency = Often |
| High | Stress level >= 7 and either low satisfaction or frequent burnout |
| Moderate | Stress level >= 7 or frequent burnout |
| Lower | Does not meet the above risk rules |

