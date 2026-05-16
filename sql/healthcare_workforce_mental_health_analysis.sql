-- Healthcare Workforce Mental Health SQL Portfolio Project
--
-- Expected table:
--   healthcare_workforce
--
-- Expected cleaned columns:
--   employee_id, employee_type, department, workplace_factor, stress_level,
--   burnout_frequency, job_satisfaction, access_to_eaps,
--   mental_health_absences, turnover_intention
--
-- The Kaggle notebook in this repo creates this SQLite table from the CSV.

-- 1. Dataset quality check
SELECT
    COUNT(*) AS rows,
    COUNT(DISTINCT employee_id) AS unique_employees,
    COUNT(DISTINCT employee_type) AS employee_types,
    COUNT(DISTINCT department) AS departments,
    COUNT(DISTINCT workplace_factor) AS workplace_factors,
    SUM(CASE WHEN employee_id IS NULL THEN 1 ELSE 0 END) AS missing_employee_id,
    SUM(CASE WHEN stress_level IS NULL THEN 1 ELSE 0 END) AS missing_stress_level,
    SUM(CASE WHEN burnout_frequency IS NULL THEN 1 ELSE 0 END) AS missing_burnout_frequency,
    SUM(CASE WHEN turnover_intention IS NULL THEN 1 ELSE 0 END) AS missing_turnover_intention
FROM healthcare_workforce;

-- 2. Overall workforce KPIs
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN stress_level >= 7 THEN 1 ELSE 0 END AS high_stress_flag,
        CASE WHEN job_satisfaction <= 2 THEN 1 ELSE 0 END AS low_satisfaction_flag,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag,
        CASE WHEN access_to_eaps = 'Yes' THEN 1 ELSE 0 END AS eap_flag
    FROM healthcare_workforce
)
SELECT
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_intention_pct,
    ROUND(AVG(eap_flag) * 100.0, 2) AS eap_access_pct,
    ROUND(AVG(high_stress_flag) * 100.0, 2) AS high_stress_pct,
    ROUND(AVG(low_satisfaction_flag) * 100.0, 2) AS low_satisfaction_pct
FROM workforce_flags;

-- 3. Department risk ranking
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag,
        CASE
            WHEN stress_level >= 7 AND job_satisfaction <= 2 AND burnout_frequency = 'Often' THEN 'Critical'
            WHEN stress_level >= 7 AND (job_satisfaction <= 2 OR burnout_frequency = 'Often') THEN 'High'
            WHEN stress_level >= 7 OR burnout_frequency = 'Often' THEN 'Moderate'
            ELSE 'Lower'
        END AS risk_segment
    FROM healthcare_workforce
)
SELECT
    department,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
    ROUND(AVG(CASE WHEN risk_segment = 'Critical' THEN 1 ELSE 0 END) * 100.0, 2) AS critical_risk_pct
FROM workforce_flags
GROUP BY department
ORDER BY critical_risk_pct DESC, avg_stress DESC;

-- 4. Employee role risk ranking
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag,
        CASE
            WHEN stress_level >= 7 AND job_satisfaction <= 2 AND burnout_frequency = 'Often' THEN 'Critical'
            WHEN stress_level >= 7 AND (job_satisfaction <= 2 OR burnout_frequency = 'Often') THEN 'High'
            WHEN stress_level >= 7 OR burnout_frequency = 'Often' THEN 'Moderate'
            ELSE 'Lower'
        END AS risk_segment
    FROM healthcare_workforce
)
SELECT
    employee_type,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
    ROUND(AVG(CASE WHEN risk_segment = 'Critical' THEN 1 ELSE 0 END) * 100.0, 2) AS critical_risk_pct
FROM workforce_flags
GROUP BY employee_type
ORDER BY critical_risk_pct DESC, avg_stress DESC;

-- 5. Burnout impact on satisfaction, absences, and turnover
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag
    FROM healthcare_workforce
)
SELECT
    burnout_frequency,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
FROM workforce_flags
GROUP BY burnout_frequency
ORDER BY
    CASE burnout_frequency
        WHEN 'Often' THEN 1
        WHEN 'Occasionally' THEN 2
        ELSE 3
    END;

-- 6. Workplace factors contributing to absences and turnover risk
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag
    FROM healthcare_workforce
)
SELECT
    workplace_factor,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
FROM workforce_flags
GROUP BY workplace_factor
ORDER BY avg_absences DESC, avg_stress DESC;

-- 7. EAP access comparison
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag
    FROM healthcare_workforce
)
SELECT
    access_to_eaps,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
FROM workforce_flags
GROUP BY access_to_eaps;

-- 8. Risk segmentation
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag,
        CASE
            WHEN stress_level >= 7 AND job_satisfaction <= 2 AND burnout_frequency = 'Often' THEN 'Critical'
            WHEN stress_level >= 7 AND (job_satisfaction <= 2 OR burnout_frequency = 'Often') THEN 'High'
            WHEN stress_level >= 7 OR burnout_frequency = 'Often' THEN 'Moderate'
            ELSE 'Lower'
        END AS risk_segment
    FROM healthcare_workforce
)
SELECT
    risk_segment,
    COUNT(*) AS employees,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM healthcare_workforce), 2) AS employee_pct,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
FROM workforce_flags
GROUP BY risk_segment
ORDER BY
    CASE risk_segment
        WHEN 'Critical' THEN 1
        WHEN 'High' THEN 2
        WHEN 'Moderate' THEN 3
        ELSE 4
    END;

-- 9. Turnover predictors by stress, satisfaction, and burnout flags
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN stress_level >= 7 THEN 1 ELSE 0 END AS high_stress_flag,
        CASE WHEN job_satisfaction <= 2 THEN 1 ELSE 0 END AS low_satisfaction_flag,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag
    FROM healthcare_workforce
)
SELECT
    high_stress_flag,
    low_satisfaction_flag,
    burnout_often_flag,
    COUNT(*) AS employees,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences
FROM workforce_flags
GROUP BY high_stress_flag, low_satisfaction_flag, burnout_often_flag
ORDER BY turnover_pct DESC, employees DESC;

-- 10. Department and workplace-factor matrix
WITH workforce_flags AS (
    SELECT
        *,
        CASE WHEN turnover_intention = 'Yes' THEN 1 ELSE 0 END AS turnover_flag,
        CASE WHEN burnout_frequency = 'Often' THEN 1 ELSE 0 END AS burnout_often_flag
    FROM healthcare_workforce
)
SELECT
    department,
    workplace_factor,
    COUNT(*) AS employees,
    ROUND(AVG(stress_level), 2) AS avg_stress,
    ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
    ROUND(AVG(mental_health_absences), 2) AS avg_absences,
    ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
    ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
FROM workforce_flags
GROUP BY department, workplace_factor
HAVING COUNT(*) >= 20
ORDER BY avg_stress DESC, burnout_often_pct DESC;

