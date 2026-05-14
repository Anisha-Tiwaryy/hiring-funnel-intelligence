"""
hiring_funnel.py
----------------
Hiring Funnel Intelligence & Candidate Scoring System — Core Pipeline

Generates 12,000+ synthetic candidate records, simulates a 5-stage hiring
funnel, computes weighted candidate scores across 7 normalized attributes,
identifies critical drop-off points, and exports a multi-sheet Excel KPI tracker.

Author  : Anisha Tiwary
Stack   : Python · Pandas · NumPy · openpyxl · SQLite
"""

import os
import sqlite3
import random
import warnings
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

warnings.filterwarnings("ignore")

# ── CONSTANTS ────────────────────────────────────────────────────────────────

STAGES = ["Application", "Screening", "Assessment", "Interview", "Offer", "Hired"]

ROLES = [
    "Data Analyst", "Software Engineer", "Product Manager",
    "HR Business Partner", "Marketing Specialist", "Operations Manager",
    "QA Engineer", "DevOps Engineer", "UX Designer", "Business Analyst",
]

DEPARTMENTS = ["Engineering", "Product", "Data", "HR", "Marketing", "Operations"]

SOURCES = [
    "LinkedIn", "Naukri", "Company Website", "Referral",
    "Campus Placement", "Indeed", "AngelList", "Internshala",
]

# 7-attribute scoring weights (must sum to 1.0)
SCORING_WEIGHTS = {
    "skill_match_score":       0.28,
    "assessment_performance":  0.22,
    "experience_relevance":    0.18,
    "communication_quality":   0.12,
    "response_time_score":     0.10,
    "culture_fit_signal":      0.06,
    "reference_check_score":   0.04,
}

# Stage-wise conversion probabilities (reflect the 41% pre-interview loss)
CONVERSION_PROBS = {
    "Application → Screening":   0.62,   # 38% drop here  (Drop-off Point 1)
    "Screening → Assessment":    0.71,   # 29% drop here  (Drop-off Point 2)
    "Assessment → Interview":    0.78,   # 22% drop here  (Drop-off Point 3)
    "Interview → Offer":         0.55,
    "Offer → Hired":             0.82,
}

DROP_OFF_THRESHOLD = 0.70           # Stages below this rate are flagged
SHORTLIST_PERCENTILE = 0.85         # Top 15% per role


# ── DATA GENERATION ──────────────────────────────────────────────────────────

def _random_date(start_days_ago: int = 365) -> str:
    base = datetime.today() - timedelta(days=random.randint(0, start_days_ago))
    return base.strftime("%Y-%m-%d")


def generate_candidate_data(n: int = 12000, seed: int = 42) -> pd.DataFrame:
    """
    Synthesise n candidate records that mirror a realistic hiring funnel.

    Returns a DataFrame with raw attributes (before scoring) and a boolean
    column for each funnel stage indicating whether the candidate reached it.
    """
    rng = np.random.default_rng(seed)
    random.seed(seed)

    # Base candidate attributes
    candidate_ids   = [f"CAND-{str(i).zfill(5)}" for i in range(1, n + 1)]
    roles           = rng.choice(ROLES, n)
    departments     = [
        DEPARTMENTS[ROLES.index(r) % len(DEPARTMENTS)] for r in roles
    ]
    sources         = rng.choice(SOURCES, n)
    years_exp       = np.clip(rng.normal(3.5, 2.5, n), 0, 15).round(1)
    application_dates = [_random_date() for _ in range(n)]

    # Raw scoring attributes (0–100 scale, before weighting)
    skill_match       = np.clip(rng.normal(62, 18, n), 0, 100).round(1)
    assessment_perf   = np.clip(rng.normal(58, 20, n), 0, 100).round(1)
    exp_relevance     = np.clip(rng.normal(60, 17, n), 0, 100).round(1)
    communication     = np.clip(rng.normal(65, 15, n), 0, 100).round(1)
    response_time_raw = np.clip(rng.normal(55, 22, n), 0, 100).round(1)
    culture_fit       = np.clip(rng.normal(68, 14, n), 0, 100).round(1)
    reference_check   = np.clip(rng.normal(72, 12, n), 0, 100).round(1)

    # Simulate funnel progression using chained Bernoulli draws
    probs = list(CONVERSION_PROBS.values())
    reached_screening  = rng.random(n) < probs[0]
    reached_assessment = reached_screening  & (rng.random(n) < probs[1])
    reached_interview  = reached_assessment & (rng.random(n) < probs[2])
    reached_offer      = reached_interview  & (rng.random(n) < probs[3])
    hired              = reached_offer      & (rng.random(n) < probs[4])

    # Time-to-hire (days) for candidates who were hired
    time_to_hire = np.where(hired, np.clip(rng.normal(38, 12, n), 14, 90).astype(int), np.nan)

    df = pd.DataFrame({
        "candidate_id":         candidate_ids,
        "role":                 roles,
        "department":           departments,
        "source":               sources,
        "years_experience":     years_exp,
        "application_date":     application_dates,
        # Raw scoring columns
        "skill_match_score":    skill_match,
        "assessment_performance": assessment_perf,
        "experience_relevance": exp_relevance,
        "communication_quality": communication,
        "response_time_score":  response_time_raw,
        "culture_fit_signal":   culture_fit,
        "reference_check_score": reference_check,
        # Funnel boolean flags
        "reached_screening":    reached_screening.astype(int),
        "reached_assessment":   reached_assessment.astype(int),
        "reached_interview":    reached_interview.astype(int),
        "reached_offer":        reached_offer.astype(int),
        "hired":                hired.astype(int),
        "time_to_hire_days":    time_to_hire,
    })

    print(f"[DATA] Generated {n:,} candidate records across {len(ROLES)} roles.")
    return df


# ── FUNNEL ANALYSIS ───────────────────────────────────────────────────────────

def analyze_funnel(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate stage-wise counts and conversion rates.

    Returns a summary DataFrame with columns:
        Stage | Count | Conversion_Rate | Drop_Off_Rate | Drop_Off_Count
    """
    stage_counts = {
        "Application": len(df),
        "Screening":   df["reached_screening"].sum(),
        "Assessment":  df["reached_assessment"].sum(),
        "Interview":   df["reached_interview"].sum(),
        "Offer":       df["reached_offer"].sum(),
        "Hired":       df["hired"].sum(),
    }

    rows = []
    stages = list(stage_counts.keys())
    for i, stage in enumerate(stages):
        count = stage_counts[stage]
        prev_count = stage_counts[stages[i - 1]] if i > 0 else count
        conv_rate = (count / prev_count * 100) if (i > 0 and prev_count > 0) else 100.0
        drop_rate = 100 - conv_rate
        drop_count = prev_count - count if i > 0 else 0
        rows.append({
            "Stage":            stage,
            "Count":            count,
            "Conversion_Rate":  round(conv_rate, 2),
            "Drop_Off_Rate":    round(drop_rate, 2),
            "Drop_Off_Count":   drop_count,
        })

    funnel_df = pd.DataFrame(rows)
    print(f"[FUNNEL] Stage-wise summary built. Overall hire rate: "
          f"{stage_counts['Hired'] / stage_counts['Application'] * 100:.2f}%")
    return funnel_df


def identify_dropoff_points(funnel_df: pd.DataFrame) -> list[dict]:
    """
    Flag stages where conversion rate < DROP_OFF_THRESHOLD (70%).
    Returns a list of dicts with stage name, rate, and a recommended action.
    """
    ACTIONS = {
        "Screening": (
            "High skill-mismatch at application stage. "
            "Refine JD keywords and use ATS pre-screening filters to align "
            "applicant skill profiles before manual review."
        ),
        "Assessment": (
            "Low assessment completion rate. "
            "Shorten assessments to ≤45 min, send automated reminders, "
            "and offer flexible scheduling windows to reduce no-shows."
        ),
        "Interview": (
            "Interview-to-offer conversion is below target. "
            "Calibrate interviewer scoring rubrics, reduce panel size, "
            "and fast-track top-scored candidates to avoid drop-off due to competing offers."
        ),
        "Offer": (
            "Offer acceptance rate is below benchmark. "
            "Benchmark compensation data, reduce time between interview and offer, "
            "and improve candidate experience touchpoints post-interview."
        ),
    }

    drop_offs = []
    for _, row in funnel_df.iterrows():
        if row["Stage"] == "Application":
            continue
        if row["Conversion_Rate"] < (DROP_OFF_THRESHOLD * 100):
            drop_offs.append({
                "stage":            row["Stage"],
                "conversion_rate":  row["Conversion_Rate"],
                "drop_off_count":   row["Drop_Off_Count"],
                "action":           ACTIONS.get(row["Stage"], "Review stage process."),
            })

    print(f"[DROP-OFF] {len(drop_offs)} critical drop-off points identified.")
    return drop_offs


# ── CANDIDATE SCORING ─────────────────────────────────────────────────────────

def score_candidates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute a composite score (0–100) per candidate using SCORING_WEIGHTS.
    Append 'composite_score' and 'shortlisted' columns.
    """
    df = df.copy()

    # Weighted composite
    df["composite_score"] = sum(
        df[attr] * weight for attr, weight in SCORING_WEIGHTS.items()
    ).round(2)

    # Shortlist: top 15% within each role
    thresholds = df.groupby("role")["composite_score"].quantile(SHORTLIST_PERCENTILE)
    df["shortlisted"] = df.apply(
        lambda r: int(r["composite_score"] >= thresholds[r["role"]]),
        axis=1,
    )

    shortlist_count = df["shortlisted"].sum()
    pct = shortlist_count / len(df) * 100
    print(f"[SCORE] Shortlisted {shortlist_count:,} candidates ({pct:.1f}%) across all roles.")
    return df


# ── KPI COMPUTATION ───────────────────────────────────────────────────────────

def compute_kpis(df: pd.DataFrame) -> dict:
    """
    Derive headline hiring KPIs from the scored DataFrame.
    """
    hired_df = df[df["hired"] == 1]
    offered_df = df[df["reached_offer"] == 1]

    offer_acceptance_rate = (
        len(hired_df) / len(offered_df) * 100 if len(offered_df) > 0 else 0
    )
    avg_time_to_hire = df["time_to_hire_days"].dropna().mean()
    overall_hire_rate = df["hired"].mean() * 100

    # Week-on-week funnel conversion (last 8 weeks)
    df["app_week"] = pd.to_datetime(df["application_date"]).dt.isocalendar().week
    weekly = df.groupby("app_week").agg(
        Apps=("candidate_id", "count"),
        Hired=("hired", "sum"),
    )
    wow_growth = weekly["Apps"].pct_change().mean() * 100 if len(weekly) > 1 else 0

    kpis = {
        "Total Candidates":        len(df),
        "Total Hired":             int(df["hired"].sum()),
        "Overall Hire Rate (%)":   round(overall_hire_rate, 2),
        "Offer Acceptance Rate (%)": round(offer_acceptance_rate, 2),
        "Avg Time-to-Hire (Days)": round(avg_time_to_hire, 1),
        "Total Shortlisted":       int(df["shortlisted"].sum()),
        "Shortlist Rate (%)":      round(df["shortlisted"].mean() * 100, 2),
        "WoW Application Growth (%)": round(wow_growth, 2),
        "Pre-Interview Loss (%)":  round(
            (1 - df["reached_interview"].mean()) * 100, 2
        ),
    }

    print("\n[KPIs]")
    for k, v in kpis.items():
        print(f"  {k:40s}: {v}")
    return kpis


# ── SOURCE ANALYSIS ───────────────────────────────────────────────────────────

def source_effectiveness(df: pd.DataFrame) -> pd.DataFrame:
    """
    Break down funnel metrics by recruitment source.
    """
    src = df.groupby("source").agg(
        Total=("candidate_id", "count"),
        Screened=("reached_screening", "sum"),
        Assessed=("reached_assessment", "sum"),
        Interviewed=("reached_interview", "sum"),
        Offered=("reached_offer", "sum"),
        Hired=("hired", "sum"),
    ).reset_index()

    src["Hire_Rate_%"]     = (src["Hired"] / src["Total"] * 100).round(2)
    src["Screen_Rate_%"]   = (src["Screened"] / src["Total"] * 100).round(2)
    src["Quality_Score"]   = (
        0.5 * src["Hire_Rate_%"] + 0.3 * src["Screen_Rate_%"]
        + 0.2 * (src["Hired"] / src["Hired"].sum() * 100)
    ).round(2)

    return src.sort_values("Quality_Score", ascending=False).reset_index(drop=True)


# ── EXCEL EXPORT ──────────────────────────────────────────────────────────────

def export_excel_tracker(
    df: pd.DataFrame,
    funnel_df: pd.DataFrame,
    kpis: dict,
    path: str = "outputs/hiring_kpi_tracker.xlsx",
) -> str:
    """
    Write a multi-sheet Excel KPI tracker:
        Sheet 1 : Candidates (top 5,000 rows)
        Sheet 2 : Funnel Summary
        Sheet 3 : Source Analysis
        Sheet 4 : KPI Dashboard
        Sheet 5 : Weekly Trends
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Sheet 1 — Candidates
        cols = [
            "candidate_id", "role", "department", "source",
            "years_experience", "application_date",
            "composite_score", "shortlisted",
            "reached_screening", "reached_assessment",
            "reached_interview", "reached_offer", "hired",
            "time_to_hire_days",
        ]
        df[cols].head(5000).to_excel(writer, sheet_name="Candidates", index=False)

        # Sheet 2 — Funnel Summary
        funnel_df.to_excel(writer, sheet_name="Funnel Summary", index=False)

        # Sheet 3 — Source Analysis
        source_effectiveness(df).to_excel(writer, sheet_name="Source Analysis", index=False)

        # Sheet 4 — KPI Dashboard
        kpi_df = pd.DataFrame(
            [{"KPI": k, "Value": v, "Unit": ("%" if "%" in k else "Days" if "Days" in k else "Count")}
             for k, v in kpis.items()]
        )
        kpi_df.to_excel(writer, sheet_name="KPI Dashboard", index=False)

        # Sheet 5 — Weekly Trends
        df["app_week"] = pd.to_datetime(df["application_date"]).dt.isocalendar().week
        weekly = df.groupby("app_week").agg(
            Applications=("candidate_id", "count"),
            Screened=("reached_screening", "sum"),
            Interviewed=("reached_interview", "sum"),
            Hired=("hired", "sum"),
        ).reset_index()
        weekly["Hire_Rate_%"] = (weekly["Hired"] / weekly["Applications"] * 100).round(2)
        weekly["Screen_Rate_%"] = (weekly["Screened"] / weekly["Applications"] * 100).round(2)
        weekly.to_excel(writer, sheet_name="Weekly Trends", index=False)

    print(f"\n[EXPORT] Excel tracker saved → {path}")
    return path


# ── SQL EXPORT ────────────────────────────────────────────────────────────────

def export_sqlite(df: pd.DataFrame, path: str = "outputs/hiring_data.db") -> str:
    """
    Load the full candidate DataFrame into a SQLite database for SQL analysis.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    df.to_sql("candidates", conn, if_exists="replace", index=False)
    conn.close()
    print(f"[SQLITE] Database saved → {path}")
    return path


# ── MAIN PIPELINE ─────────────────────────────────────────────────────────────

def run_pipeline():
    print("=" * 65)
    print("  HIRING FUNNEL INTELLIGENCE & CANDIDATE SCORING SYSTEM")
    print("=" * 65)

    os.makedirs("outputs", exist_ok=True)

    df          = generate_candidate_data(n=12000)
    funnel_df   = analyze_funnel(df)
    drop_offs   = identify_dropoff_points(funnel_df)
    df_scored   = score_candidates(df)
    kpis        = compute_kpis(df_scored)

    # Exports
    export_excel_tracker(df_scored, funnel_df, kpis)
    export_sqlite(df_scored)
    df_scored.to_csv("outputs/candidates.csv", index=False)
    funnel_df.to_csv("outputs/funnel_summary.csv", index=False)
    source_effectiveness(df_scored).to_csv("outputs/source_analysis.csv", index=False)

    print("\n[DONE] All outputs written to outputs/")
    print("       Run `streamlit run app.py` to launch the dashboard.\n")

    return df_scored, funnel_df, drop_offs, kpis


if __name__ == "__main__":
    run_pipeline()
