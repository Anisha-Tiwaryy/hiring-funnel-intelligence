"""
app.py
------
Hiring Funnel Intelligence & Candidate Scoring System — Streamlit Dashboard

Views:
  1. Funnel Overview       — waterfall chart + stage-wise conversion table
  2. Drop-off Analysis     — 3 critical points with root-cause + fix cards
  3. Candidate Scoring     — weight breakdown + score distribution histogram
  4. Shortlist             — top 15% per role, filterable table
  5. KPI Tracker           — 9 headline KPIs with delta indicators
  6. Source Analysis       — source quality ranking + funnel breakdown
  7. Weekly Trend          — week-on-week application & hire rate trend

Author  : Anisha Tiwary
Stack   : Streamlit · Pandas · Matplotlib · Python
"""

import warnings
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

warnings.filterwarnings("ignore")

from hiring_funnel import (
    generate_candidate_data,
    analyze_funnel,
    identify_dropoff_points,
    score_candidates,
    compute_kpis,
    source_effectiveness,
    STAGES,
    SCORING_WEIGHTS,
)

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Hiring Funnel Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #1a1a2e; }
  [data-testid="stSidebar"] * { color: #e0e0e0 !important; }
  .metric-box  { background:#f8f9fa; border-radius:10px; padding:1rem; text-align:center; border-top:4px solid #667eea; }
  .drop-card   { background:#fff5f5; border-left:5px solid #e53e3e; border-radius:6px; padding:1rem; margin:0.5rem 0; }
  .fix-card    { background:#f0fff4; border-left:5px solid #38a169; border-radius:6px; padding:0.8rem; margin:0.4rem 0; }
  .shortlist-badge { background:#667eea; color:white; padding:2px 9px; border-radius:12px; font-size:11px; font-weight:600; }
  h3 { color:#2d3748; }
</style>
""", unsafe_allow_html=True)

# ── DATA LOAD (cached) ────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_data():
    df          = generate_candidate_data(n=12000)
    funnel_df   = analyze_funnel(df)
    drop_offs   = identify_dropoff_points(funnel_df)
    df_scored   = score_candidates(df)
    kpis        = compute_kpis(df_scored)
    src_df      = source_effectiveness(df_scored)
    return df_scored, funnel_df, drop_offs, kpis, src_df


with st.spinner("⚙️  Loading 12,000+ candidate records…"):
    df, funnel_df, drop_offs, kpis, src_df = load_data()

# ── SIDEBAR ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🎯 Hiring Funnel Intelligence")
    st.markdown("*Candidate Scoring System*")
    st.markdown("---")

    view = st.radio("Navigate to", [
        "📊  Funnel Overview",
        "⚠️  Drop-off Analysis",
        "🏆  Candidate Scoring",
        "📋  Shortlist",
        "📈  KPI Tracker",
        "🔍  Source Analysis",
        "📅  Weekly Trend",
    ])

    st.markdown("---")
    st.markdown("**Filters**")
    role_filter = st.multiselect(
        "Role", df["role"].unique().tolist(), default=df["role"].unique().tolist()
    )
    dept_filter = st.multiselect(
        "Department", df["department"].unique().tolist(),
        default=df["department"].unique().tolist()
    )
    source_filter = st.multiselect(
        "Source", df["source"].unique().tolist(), default=df["source"].unique().tolist()
    )

df_f = df[
    df["role"].isin(role_filter) &
    df["department"].isin(dept_filter) &
    df["source"].isin(source_filter)
].copy()

# ── HEADER METRICS ────────────────────────────────────────────────────────────

st.title("🎯 Hiring Funnel Intelligence & Candidate Scoring System")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Candidates",  f"{len(df_f):,}")
c2.metric("Shortlisted",       f"{df_f['shortlisted'].sum():,}")
c3.metric("Hired",             f"{df_f['hired'].sum():,}")
c4.metric("Hire Rate",         f"{df_f['hired'].mean()*100:.1f}%")
c5.metric("Avg Score",         f"{df_f['composite_score'].mean():.1f}")

st.markdown("---")

# ═════════════════════════════════════════════════════════════════════════════
# VIEW 1 — FUNNEL OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════

if view == "📊  Funnel Overview":
    st.subheader("Hiring Funnel: Stage-wise Conversion")

    # Recompute funnel for filtered data
    filtered_funnel = analyze_funnel(df_f)

    # Waterfall / funnel bar chart
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Left: horizontal bar
    ax = axes[0]
    stages  = filtered_funnel["Stage"].tolist()
    counts  = filtered_funnel["Count"].tolist()
    colours = ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe", "#00f2fe"]
    bars = ax.barh(stages[::-1], counts[::-1], color=colours[::-1], height=0.6)
    ax.set_xlabel("Candidate Count", fontsize=11)
    ax.set_title("Funnel Volume by Stage", fontsize=13, fontweight="bold")
    for bar, count in zip(bars, counts[::-1]):
        ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height() / 2,
                f"{count:,}", va="center", fontsize=10)
    ax.set_xlim(0, counts[0] * 1.15)
    ax.spines[["top", "right"]].set_visible(False)

    # Right: conversion rate line
    ax2 = axes[1]
    conv_rates = filtered_funnel["Conversion_Rate"].tolist()
    x = range(len(stages))
    ax2.plot(list(x)[1:], conv_rates[1:], "o-", color="#667eea", linewidth=2.5, markersize=8)
    ax2.axhline(70, color="#e53e3e", linestyle="--", linewidth=1.2, label="70% threshold")
    ax2.set_xticks(list(x)[1:])
    ax2.set_xticklabels(stages[1:], rotation=15)
    ax2.set_ylabel("Conversion Rate (%)", fontsize=11)
    ax2.set_title("Stage Conversion Rates", fontsize=13, fontweight="bold")
    ax2.set_ylim(0, 110)
    ax2.legend(fontsize=9)
    ax2.spines[["top", "right"]].set_visible(False)
    for xi, yr in zip(list(x)[1:], conv_rates[1:]):
        ax2.annotate(f"{yr:.1f}%", (xi, yr + 2), ha="center", fontsize=9)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # Table
    st.markdown("#### Detailed Funnel Table")
    display_funnel = filtered_funnel.copy()
    display_funnel.columns = ["Stage", "Count", "Conversion Rate (%)", "Drop-off Rate (%)", "Dropped"]
    st.dataframe(display_funnel, use_container_width=True, hide_index=True)

    pre_interview_loss = (
        1 - df_f["reached_interview"].mean()
    ) * 100
    st.info(
        f"📌 **{pre_interview_loss:.1f}%** of candidates are lost before the Interview stage "
        f"— {int(len(df_f) * pre_interview_loss / 100):,} candidates out of {len(df_f):,} total."
    )


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 2 — DROP-OFF ANALYSIS
# ═════════════════════════════════════════════════════════════════════════════

elif view == "⚠️  Drop-off Analysis":
    st.subheader("Critical Drop-off Points")

    st.markdown(
        f"**{len(drop_offs)} critical drop-off points** were identified where stage "
        "conversion falls below the 70% target threshold."
    )

    for i, dp in enumerate(drop_offs, 1):
        with st.expander(
            f"Drop-off #{i} — {dp['stage']} Stage  |  "
            f"Conversion: {dp['conversion_rate']:.1f}%  |  "
            f"Lost: {dp['drop_off_count']:,} candidates",
            expanded=True,
        ):
            col1, col2 = st.columns([1, 2])
            with col1:
                fig, ax = plt.subplots(figsize=(3.5, 3.5))
                rate = dp["conversion_rate"]
                ax.pie(
                    [rate, 100 - rate],
                    labels=["Progressed", "Dropped"],
                    colors=["#667eea", "#fc8181"],
                    startangle=90,
                    autopct="%1.1f%%",
                    textprops={"fontsize": 11},
                )
                ax.set_title(dp["stage"], fontsize=12, fontweight="bold")
                st.pyplot(fig)
                plt.close()

            with col2:
                st.markdown(
                    f"<div class='drop-card'>"
                    f"<b>Issue:</b> {dp['drop_off_count']:,} candidates dropped at the "
                    f"<b>{dp['stage']}</b> stage.<br>"
                    f"Conversion rate: <b>{dp['conversion_rate']:.1f}%</b> (target: 70%+)"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div class='fix-card'>"
                    f"<b>✅ Recommended Action:</b><br>{dp['action']}"
                    f"</div>",
                    unsafe_allow_html=True,
                )

    # Source × stage heatmap
    st.markdown("#### Source-wise Drop-off Heatmap")
    pivot = df_f.groupby("source").agg(
        App=("candidate_id", "count"),
        Screen=("reached_screening", "sum"),
        Assess=("reached_assessment", "sum"),
        Interview=("reached_interview", "sum"),
        Offer=("reached_offer", "sum"),
        Hired=("hired", "sum"),
    )
    pct_pivot = (pivot.div(pivot["App"], axis=0) * 100).round(1)

    fig, ax = plt.subplots(figsize=(11, 5))
    im = ax.imshow(pct_pivot.values, cmap="RdYlGn", aspect="auto", vmin=0, vmax=100)
    ax.set_xticks(range(len(pct_pivot.columns)))
    ax.set_xticklabels(pct_pivot.columns, fontsize=10)
    ax.set_yticks(range(len(pct_pivot.index)))
    ax.set_yticklabels(pct_pivot.index, fontsize=10)
    for i in range(len(pct_pivot.index)):
        for j in range(len(pct_pivot.columns)):
            ax.text(j, i, f"{pct_pivot.values[i, j]:.0f}%",
                    ha="center", va="center", fontsize=9, fontweight="bold")
    plt.colorbar(im, ax=ax, label="% Progressed")
    ax.set_title("Stage Conversion Rate by Source (%)", fontsize=12, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 3 — CANDIDATE SCORING
# ═════════════════════════════════════════════════════════════════════════════

elif view == "🏆  Candidate Scoring":
    st.subheader("Weighted Candidate Scoring Model")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Scoring Weight Distribution")
        fig, ax = plt.subplots(figsize=(6, 6))
        labels = [k.replace("_", " ").title() for k in SCORING_WEIGHTS]
        sizes  = list(SCORING_WEIGHTS.values())
        colours = ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe", "#00f2fe", "#43e97b"]
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, autopct="%1.0f%%",
            colors=colours, startangle=140,
            textprops={"fontsize": 9},
        )
        for at in autotexts:
            at.set_fontsize(8)
        ax.set_title("7-Attribute Scoring Weights", fontsize=12, fontweight="bold")
        st.pyplot(fig)
        plt.close()

    with col2:
        st.markdown("#### Composite Score Distribution")
        fig, ax = plt.subplots(figsize=(6, 6))
        threshold = df_f.groupby("role")["composite_score"].quantile(0.85)
        shortlisted = df_f[df_f["shortlisted"] == 1]["composite_score"]
        not_listed  = df_f[df_f["shortlisted"] == 0]["composite_score"]
        ax.hist(not_listed, bins=40, color="#a0aec0", alpha=0.7, label="Not Shortlisted")
        ax.hist(shortlisted, bins=40, color="#667eea", alpha=0.9, label="Shortlisted (Top 15%)")
        ax.axvline(df_f["composite_score"].quantile(0.85), color="#e53e3e",
                   linestyle="--", linewidth=2, label="85th Percentile Threshold")
        ax.set_xlabel("Composite Score (0–100)", fontsize=11)
        ax.set_ylabel("Candidate Count", fontsize=11)
        ax.set_title("Score Distribution", fontsize=12, fontweight="bold")
        ax.legend(fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
        st.pyplot(fig)
        plt.close()

    # Per-attribute averages
    st.markdown("#### Average Score per Attribute (Filtered)")
    attr_avgs = {
        k.replace("_", " ").title(): df_f[k].mean()
        for k in SCORING_WEIGHTS
    }
    attr_df = pd.DataFrame(attr_avgs.items(), columns=["Attribute", "Avg Score"]).sort_values(
        "Avg Score", ascending=True
    )
    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.barh(attr_df["Attribute"], attr_df["Avg Score"],
                   color="#667eea", height=0.6)
    ax.set_xlim(0, 100)
    ax.axvline(70, color="#e53e3e", linestyle="--", linewidth=1.2)
    ax.set_xlabel("Average Score", fontsize=11)
    ax.set_title("Attribute-wise Average Scores (All Filtered Candidates)", fontsize=12, fontweight="bold")
    for bar, val in zip(bars, attr_df["Avg Score"]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}", va="center", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 4 — SHORTLIST
# ═════════════════════════════════════════════════════════════════════════════

elif view == "📋  Shortlist":
    st.subheader("Top 15% Shortlisted Candidates")

    shortlisted_df = df_f[df_f["shortlisted"] == 1].copy()
    shortlisted_df = shortlisted_df.sort_values("composite_score", ascending=False)

    c1, c2, c3 = st.columns(3)
    c1.metric("Shortlisted Candidates", f"{len(shortlisted_df):,}")
    c2.metric("Avg Composite Score", f"{shortlisted_df['composite_score'].mean():.1f}")
    c3.metric("% Shortlisted Who Were Hired",
              f"{shortlisted_df['hired'].mean()*100:.1f}%")

    # Role-wise shortlist count
    st.markdown("#### Shortlist Breakdown by Role")
    role_shortlist = shortlisted_df.groupby("role").agg(
        Shortlisted=("candidate_id", "count"),
        Avg_Score=("composite_score", "mean"),
        Hired=("hired", "sum"),
    ).reset_index().sort_values("Shortlisted", ascending=False)
    role_shortlist["Avg_Score"] = role_shortlist["Avg_Score"].round(1)
    st.dataframe(role_shortlist, use_container_width=True, hide_index=True)

    # Searchable table
    st.markdown("#### Shortlisted Candidate Records")
    search_role = st.selectbox("Filter by Role", ["All"] + sorted(df_f["role"].unique().tolist()))
    display_cols = [
        "candidate_id", "role", "department", "source",
        "years_experience", "composite_score",
        "skill_match_score", "assessment_performance",
        "hired",
    ]
    show_df = shortlisted_df if search_role == "All" else shortlisted_df[shortlisted_df["role"] == search_role]
    st.dataframe(show_df[display_cols].reset_index(drop=True), use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Download Shortlist CSV",
        data=shortlisted_df[display_cols].to_csv(index=False),
        file_name="shortlisted_candidates.csv",
        mime="text/csv",
    )


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 5 — KPI TRACKER
# ═════════════════════════════════════════════════════════════════════════════

elif view == "📈  KPI Tracker":
    st.subheader("Hiring KPI Tracker")

    filtered_kpis = compute_kpis(df_f)

    kpi_items = list(filtered_kpis.items())
    for row_start in range(0, len(kpi_items), 3):
        cols = st.columns(3)
        for col, (name, val) in zip(cols, kpi_items[row_start:row_start + 3]):
            col.metric(name, val)

    # Offer acceptance rate gauge
    st.markdown("#### Offer Acceptance Rate vs Benchmark")
    oar = filtered_kpis.get("Offer Acceptance Rate (%)", 0)
    fig, ax = plt.subplots(figsize=(6, 1.5))
    ax.barh(["Actual", "Benchmark"], [oar, 85],
            color=["#667eea" if oar >= 80 else "#fc8181", "#48bb78"], height=0.4)
    ax.set_xlim(0, 110)
    ax.axvline(80, color="#e53e3e", linestyle="--", linewidth=1)
    ax.set_xlabel("Offer Acceptance Rate (%)")
    ax.set_title("Offer Acceptance Rate vs 80% Benchmark", fontsize=11, fontweight="bold")
    for i, v in enumerate([oar, 85]):
        ax.text(v + 1, i, f"{v:.1f}%", va="center", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # Time-to-hire by department
    st.markdown("#### Time-to-Hire by Department")
    tth = df_f[df_f["hired"] == 1].groupby("department")["time_to_hire_days"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(8, 3.5))
    colours_tth = ["#667eea" if v <= 40 else "#fc8181" for v in tth.values]
    ax.barh(tth.index, tth.values, color=colours_tth, height=0.5)
    ax.axvline(40, color="#e53e3e", linestyle="--", linewidth=1.2, label="40-day target")
    ax.set_xlabel("Avg Days")
    ax.set_title("Average Time-to-Hire by Department", fontsize=11, fontweight="bold")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    for i, v in enumerate(tth.values):
        ax.text(v + 0.3, i, f"{v:.0f}d", va="center", fontsize=9)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 6 — SOURCE ANALYSIS
# ═════════════════════════════════════════════════════════════════════════════

elif view == "🔍  Source Analysis":
    st.subheader("Recruitment Source Effectiveness")

    src_filtered = source_effectiveness(df_f)

    # Quality score ranking
    st.markdown("#### Source Quality Ranking")
    fig, ax = plt.subplots(figsize=(10, 5))
    colours_src = plt.cm.RdYlGn(
        np.linspace(0.3, 0.9, len(src_filtered))
    )
    bars = ax.bar(src_filtered["source"], src_filtered["Quality_Score"],
                  color=colours_src)
    ax.set_xlabel("Source", fontsize=11)
    ax.set_ylabel("Quality Score", fontsize=11)
    ax.set_title("Source Quality Score (Composite: Hire Rate + Screen Rate + Volume)", fontsize=12, fontweight="bold")
    ax.set_xticklabels(src_filtered["source"], rotation=20, ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    for bar, val in zip(bars, src_filtered["Quality_Score"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                f"{val:.1f}", ha="center", fontsize=10, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # Table
    src_display = src_filtered.copy()
    st.dataframe(src_display, use_container_width=True, hide_index=True)

    # Hire rate by source
    st.markdown("#### Hire Rate vs Screen Rate by Source")
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(src_filtered))
    w = 0.35
    ax.bar(x - w / 2, src_filtered["Screen_Rate_%"], w, label="Screen Rate %", color="#667eea", alpha=0.85)
    ax.bar(x + w / 2, src_filtered["Hire_Rate_%"], w, label="Hire Rate %", color="#43e97b", alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(src_filtered["source"], rotation=20, ha="right")
    ax.set_ylabel("Rate (%)")
    ax.set_title("Screen Rate vs Hire Rate by Source", fontsize=12, fontweight="bold")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()


# ═════════════════════════════════════════════════════════════════════════════
# VIEW 7 — WEEKLY TREND
# ═════════════════════════════════════════════════════════════════════════════

elif view == "📅  Weekly Trend":
    st.subheader("Week-on-Week Funnel Trend")

    df_f["app_week"] = pd.to_datetime(df_f["application_date"]).dt.isocalendar().week
    weekly = df_f.groupby("app_week").agg(
        Applications=("candidate_id", "count"),
        Screened=("reached_screening", "sum"),
        Interviewed=("reached_interview", "sum"),
        Hired=("hired", "sum"),
    ).reset_index()
    weekly["Hire_Rate_%"]   = (weekly["Hired"] / weekly["Applications"] * 100).round(2)
    weekly["Screen_Rate_%"] = (weekly["Screened"] / weekly["Applications"] * 100).round(2)

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Volume trend
    ax = axes[0]
    ax.fill_between(weekly["app_week"], weekly["Applications"], alpha=0.25, color="#667eea")
    ax.plot(weekly["app_week"], weekly["Applications"], "o-", color="#667eea", label="Applications", linewidth=2)
    ax.plot(weekly["app_week"], weekly["Screened"], "s--", color="#764ba2", label="Screened", linewidth=1.5)
    ax.plot(weekly["app_week"], weekly["Hired"], "^-", color="#43e97b", label="Hired", linewidth=1.5)
    ax.set_ylabel("Candidate Count")
    ax.set_title("Weekly Application & Funnel Volume", fontsize=12, fontweight="bold")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)

    # Rate trend
    ax2 = axes[1]
    ax2.plot(weekly["app_week"], weekly["Hire_Rate_%"], "o-", color="#f5576c", label="Hire Rate %", linewidth=2)
    ax2.plot(weekly["app_week"], weekly["Screen_Rate_%"], "s--", color="#4facfe", label="Screen Rate %", linewidth=1.5)
    ax2.set_xlabel("ISO Week Number", fontsize=11)
    ax2.set_ylabel("Rate (%)")
    ax2.set_title("Weekly Hire Rate & Screen Rate", fontsize=12, fontweight="bold")
    ax2.legend(fontsize=9)
    ax2.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # Table
    st.markdown("#### Weekly Data Table")
    st.dataframe(weekly, use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Download Weekly Trend CSV",
        data=weekly.to_csv(index=False),
        file_name="weekly_trend.csv",
        mime="text/csv",
    )

# ── FOOTER ────────────────────────────────────────────────────────────────────

st.markdown("---")
st.caption("Hiring Funnel Intelligence | Built with Python · Pandas · Streamlit | Anisha Tiwary")
