# %% [markdown]
# # Healthcare Workforce Mental Health SQL Project
#
# This notebook-style script analyzes a synthetic healthcare workforce mental health
# dataset with SQL. It is designed for Kaggle, GitHub, and local portfolio use.
#
# Main questions:
#
# 1. Which roles and departments show the highest stress and burnout?
# 2. How does burnout affect job satisfaction and turnover intention?
# 3. Which workplace factors are linked to mental-health absences?
# 4. Do employees with EAP access show lower burnout or absenteeism?
# 5. Which employees fall into critical turnover-risk segments?

# %%
import os
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import matplotlib.pyplot as plt
    import seaborn as sns

    HAS_PLOTTING = True
except ImportError:
    HAS_PLOTTING = False
    plt = None
    sns = None

try:
    from IPython.display import display
except ImportError:
    display = print

pd.set_option("display.max_columns", 120)
pd.set_option("display.float_format", lambda value: f"{value:,.2f}")

if HAS_PLOTTING:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["figure.figsize"] = (12, 6)

try:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
except NameError:
    PROJECT_ROOT = Path.cwd()

OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# %% [markdown]
# ## 1. Load the Dataset
#
# The script looks in:
#
# - `HEALTHCARE_MH_CSV` environment variable
# - `data/` inside this repo
# - `/kaggle/input` inside Kaggle
# - the original local path used while preparing this project

# %%
def snake_case(column_name: str) -> str:
    column_name = column_name.strip().lower()
    column_name = re.sub(r"[^a-z0-9]+", "_", column_name)
    return column_name.strip("_")


def find_dataset() -> Path:
    candidates = []

    env_path = os.getenv("HEALTHCARE_MH_CSV")
    if env_path:
        candidates.append(Path(env_path))

    candidates.extend((PROJECT_ROOT / "data").glob("*.csv"))

    kaggle_root = Path("/kaggle/input")
    if kaggle_root.exists():
        candidates.extend(kaggle_root.rglob("*.csv"))

    local_source = Path(
        "/Users/alismac/Documents/ITVEDANT/SQL/kaggle/"
        "Healthcare workforce Mental health Dataset/"
        "Healthcare Workforce Mental Health Dataset.csv"
    )
    if local_source.exists():
        candidates.append(local_source)

    valid = [path for path in candidates if path.exists()]
    if not valid:
        raise FileNotFoundError(
            "Could not find the dataset. Put the CSV in data/ or set HEALTHCARE_MH_CSV."
        )

    scored = []
    for path in valid:
        name = path.name.lower()
        score = sum(token in name for token in ["healthcare", "workforce", "mental"])
        scored.append((score, path))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[0][1]


csv_path = find_dataset()
print("Dataset file:", csv_path)

raw = pd.read_csv(csv_path)
print("Raw shape:", raw.shape)
display(raw.head())

# %% [markdown]
# ## 2. Clean and Prepare Fields

# %%
df = raw.copy()
df.columns = [snake_case(column) for column in df.columns]

numeric_columns = ["stress_level", "job_satisfaction", "mental_health_absences"]
for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["high_stress_flag"] = (df["stress_level"] >= 7).astype(int)
df["low_satisfaction_flag"] = (df["job_satisfaction"] <= 2).astype(int)
df["burnout_often_flag"] = (df["burnout_frequency"] == "Often").astype(int)
df["turnover_flag"] = (df["turnover_intention"] == "Yes").astype(int)
df["eap_flag"] = (df["access_to_eaps"] == "Yes").astype(int)

df["risk_segment"] = np.select(
    [
        (df["stress_level"] >= 7)
        & (df["job_satisfaction"] <= 2)
        & (df["burnout_frequency"] == "Often"),
        (df["stress_level"] >= 7)
        & ((df["job_satisfaction"] <= 2) | (df["burnout_frequency"] == "Often")),
        (df["stress_level"] >= 7) | (df["burnout_frequency"] == "Often"),
    ],
    ["Critical", "High", "Moderate"],
    default="Lower",
)

display(df.head())

# %% [markdown]
# ## 3. Data Quality Profile

# %%
profile = pd.DataFrame(
    {
        "metric": [
            "rows",
            "columns",
            "unique_employees",
            "employee_types",
            "departments",
            "workplace_factors",
            "missing_values",
            "duplicate_employee_ids",
        ],
        "value": [
            len(df),
            df.shape[1],
            df["employee_id"].nunique(),
            df["employee_type"].nunique(),
            df["department"].nunique(),
            df["workplace_factor"].nunique(),
            int(df.isna().sum().sum()),
            int(df["employee_id"].duplicated().sum()),
        ],
    }
)

display(profile)
display(df[numeric_columns].describe())

# %% [markdown]
# ## 4. Create SQLite Table

# %%
conn = sqlite3.connect(":memory:")
df.to_sql("healthcare_workforce", conn, index=False, if_exists="replace")


def run_sql(query: str) -> pd.DataFrame:
    return pd.read_sql_query(query, conn)


def show_sql(title: str, query: str, output_name: str | None = None) -> pd.DataFrame:
    print("\n" + title)
    result = run_sql(query)
    display(result)
    if output_name:
        result.to_csv(OUTPUT_DIR / f"{output_name}.csv", index=False)
    return result

# %% [markdown]
# ## Question 1: What is the overall mental-health risk profile?

# %%
overall_kpis = show_sql(
    "Overall workforce KPIs",
    """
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
    FROM healthcare_workforce;
    """,
    "overall_kpis",
)

# %% [markdown]
# ## Question 2: Which departments are most at risk?

# %%
department_risk = show_sql(
    "Department risk ranking",
    """
    SELECT
        department,
        COUNT(*) AS employees,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
        ROUND(AVG(CASE WHEN risk_segment = 'Critical' THEN 1 ELSE 0 END) * 100.0, 2)
            AS critical_risk_pct
    FROM healthcare_workforce
    GROUP BY department
    ORDER BY critical_risk_pct DESC, avg_stress DESC;
    """,
    "department_risk",
)

# %% [markdown]
# ## Question 3: Which job roles are most at risk?

# %%
role_risk = show_sql(
    "Employee role risk ranking",
    """
    SELECT
        employee_type,
        COUNT(*) AS employees,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
        ROUND(AVG(CASE WHEN risk_segment = 'Critical' THEN 1 ELSE 0 END) * 100.0, 2)
            AS critical_risk_pct
    FROM healthcare_workforce
    GROUP BY employee_type
    ORDER BY critical_risk_pct DESC, avg_stress DESC;
    """,
    "role_risk",
)

# %% [markdown]
# ## Question 4: How does burnout affect satisfaction, absences, and turnover?

# %%
burnout_impact = show_sql(
    "Burnout impact",
    """
    SELECT
        burnout_frequency,
        COUNT(*) AS employees,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
    FROM healthcare_workforce
    GROUP BY burnout_frequency
    ORDER BY
        CASE burnout_frequency
            WHEN 'Often' THEN 1
            WHEN 'Occasionally' THEN 2
            ELSE 3
        END;
    """,
    "burnout_impact",
)

# %% [markdown]
# ## Question 5: Which workplace factors contribute most to absences?

# %%
workplace_factor_risk = show_sql(
    "Workplace factor risk ranking",
    """
    SELECT
        workplace_factor,
        COUNT(*) AS employees,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
    FROM healthcare_workforce
    GROUP BY workplace_factor
    ORDER BY avg_absences DESC, avg_stress DESC;
    """,
    "workplace_factor_risk",
)

# %% [markdown]
# ## Question 6: Does EAP access relate to lower absenteeism?

# %%
eap_comparison = show_sql(
    "EAP access comparison",
    """
    SELECT
        access_to_eaps,
        COUNT(*) AS employees,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(burnout_often_flag) * 100.0, 2) AS burnout_often_pct,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
    FROM healthcare_workforce
    GROUP BY access_to_eaps;
    """,
    "eap_comparison",
)

# %% [markdown]
# ## Question 7: How many employees fall into each risk segment?

# %%
risk_segments = show_sql(
    "Risk segmentation",
    """
    SELECT
        risk_segment,
        COUNT(*) AS employees,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM healthcare_workforce), 2)
            AS employee_pct,
        ROUND(AVG(stress_level), 2) AS avg_stress,
        ROUND(AVG(job_satisfaction), 2) AS avg_satisfaction,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct
    FROM healthcare_workforce
    GROUP BY risk_segment
    ORDER BY
        CASE risk_segment
            WHEN 'Critical' THEN 1
            WHEN 'High' THEN 2
            WHEN 'Moderate' THEN 3
            ELSE 4
        END;
    """,
    "risk_segments",
)

# %% [markdown]
# ## Question 8: Which combinations predict turnover intention?

# %%
turnover_predictors = show_sql(
    "Turnover predictors by stress, satisfaction, and burnout flags",
    """
    SELECT
        high_stress_flag,
        low_satisfaction_flag,
        burnout_often_flag,
        COUNT(*) AS employees,
        ROUND(AVG(turnover_flag) * 100.0, 2) AS turnover_pct,
        ROUND(AVG(mental_health_absences), 2) AS avg_absences
    FROM healthcare_workforce
    GROUP BY high_stress_flag, low_satisfaction_flag, burnout_often_flag
    ORDER BY turnover_pct DESC, employees DESC;
    """,
    "turnover_predictors",
)

# %% [markdown]
# ## 5. Visualizations

# %%
if HAS_PLOTTING:
    top_departments = department_risk.sort_values("critical_risk_pct", ascending=True)
    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=top_departments,
        y="department",
        x="critical_risk_pct",
        color="#4C78A8",
    )
    plt.title("Critical Risk Share by Department")
    plt.xlabel("Critical risk employees (%)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "critical_risk_by_department.png", dpi=160)
    plt.show()

    burnout_plot = burnout_impact.copy()
    plt.figure(figsize=(9, 5))
    sns.barplot(
        data=burnout_plot,
        x="burnout_frequency",
        y="turnover_pct",
        order=["Never", "Occasionally", "Often"],
        color="#F58518",
    )
    plt.title("Turnover Intention by Burnout Frequency")
    plt.xlabel("Burnout frequency")
    plt.ylabel("Turnover intention (%)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "turnover_by_burnout_frequency.png", dpi=160)
    plt.show()

    corr_columns = [
        "stress_level",
        "job_satisfaction",
        "mental_health_absences",
        "turnover_flag",
        "burnout_often_flag",
        "eap_flag",
    ]
    corr = df[corr_columns].corr(numeric_only=True)
    plt.figure(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap="vlag", center=0, fmt=".2f", linewidths=0.5)
    plt.title("Correlation Matrix")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "correlation_matrix.png", dpi=160)
    plt.show()
else:
    print("Plotting libraries are unavailable. Skipping charts.")
    corr = df[
        [
            "stress_level",
            "job_satisfaction",
            "mental_health_absences",
            "turnover_flag",
            "burnout_often_flag",
            "eap_flag",
        ]
    ].corr(numeric_only=True)
    display(corr)

# %% [markdown]
# ## Final Insights
#
# - Critical Care Nurses and ICU employees show the highest combined risk.
# - Frequent burnout is associated with lower satisfaction and higher turnover intention.
# - Heavy Workload, Safety Concerns, and Work-Life Imbalance are the strongest workplace-factor priorities.
# - EAP access is associated with fewer absence days in this sample, but not lower burnout or turnover.
# - The highest-risk segment is employees with high stress, low satisfaction, and frequent burnout.

