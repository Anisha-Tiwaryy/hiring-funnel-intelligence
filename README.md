# Hiring Funnel Intelligence & Candidate Scoring System

An end-to-end hiring analytics system built to answer a question most recruitment teams struggle with: where exactly are we losing candidates, and why? This project processes 12,000+ candidate records across a five-stage hiring funnel, surfaces the three points where most drop-off happens, and ranks candidates using a weighted scoring model so shortlisting becomes data-driven rather than gut-based.

Built for both technical users (Python, SQL, SQLite) and non-technical stakeholders (Excel KPI tracker, interactive dashboard).

Live Dashboard: https://flashlearn-ai-ykzqhcmxrb8ceymfoajqgg.streamlit.app/

---

## What this project does

Most hiring pipelines are a black box. Candidates apply, some get hired, and nobody knows which stage is the bottleneck or which source actually produces good hires. This system makes that visible.

It tracks conversion at every stage from Application through Screening, Assessment, Interview, Offer, and Hire. It identifies where the 41% pre-interview candidate loss is concentrated. It scores every candidate across seven attributes and automatically flags the top 15% per role. And it exports everything into an Excel tracker and an interactive Streamlit dashboard designed to be readable by ops and product teams without any data background.

---

## Key numbers

| Metric | Value |
|--------|-------|
| Candidates analyzed | 12,000+ |
| Critical drop-off points | 3 |
| Pre-interview candidate loss | 41% |
| Shortlisting threshold | Top 15% per role |
| Scoring attributes | 7 |
| KPIs tracked | Offer acceptance rate, time-to-hire, week-on-week conversion |

---

## Hiring funnel

```
Application   Screening   Assessment   Interview   Offer   Hired
  12,000        7,440        5,282       4,120     2,266   1,886
                 62%          71%         78%       55%     83%
```

Three stages account for the bulk of pre-interview loss:

| Stage | Drop-off | Root cause | Fix |
|-------|----------|------------|-----|
| Application to Screening | 38% | Skill mismatch from vague JDs | ATS pre-screening and refined job descriptions |
| Screening to Assessment | 29% | Low assessment completion | Shorter tests and automated reminders |
| Assessment to Interview | 22% | Scheduling friction | Flexible slots and fast-tracking top scorers |

---

## Candidate scoring model

Each candidate receives a composite score out of 100, calculated as a weighted sum of seven normalized attributes.

| Attribute | Weight |
|-----------|--------|
| Skill match score | 28% |
| Assessment performance | 22% |
| Experience relevance | 18% |
| Communication quality | 12% |
| Response time score | 10% |
| Culture fit signal | 6% |
| Reference check score | 4% |

The top 15% of scorers within each role are flagged as shortlisted, cutting manual screening time significantly across hiring cycles.

---

## Dashboard preview

### Executive Summary
![Executive Summary](screenshots/page1_executive_summary.png)

### Funnel and Drop-off Analysis
![Drop-off Analysis](screenshots/page2_dropoff.png)

### Candidate Scoring and Shortlist
![Candidate Scoring](screenshots/page3_scoring.png)

### Source Effectiveness and Weekly Trends
![Source and Trends](screenshots/page4_trends.png)

---

## Project structure

```
hiring-funnel-intelligence/
├── hiring_funnel.py        Core pipeline: data generation, funnel analysis, scoring, exports
├── app.py                  Streamlit dashboard with 7 interactive views
├── sql/
│   └── analysis.sql        10 SQL queries covering funnel conversion, source ranking, trends
├── screenshots/            Dashboard preview images
├── requirements.txt
└── README.md
```

---

## Dashboard views

| View | Description |
|------|-------------|
| Funnel Overview | Stage-by-stage volume and conversion rate chart |
| Drop-off Analysis | Three critical drop-off points with root cause cards and source heatmap |
| Candidate Scoring | Weight distribution, score histogram, attribute averages |
| Shortlist | Top 15% candidates by role, filterable and downloadable |
| KPI Tracker | Nine headline KPIs, offer acceptance gauge, time-to-hire by department |
| Source Analysis | Source quality ranking and hire rate comparison |
| Weekly Trend | Week-on-week application volume and hire rate trend |

All views support role, department, and source filters from the sidebar.

---

## Excel tracker sheets

| Sheet | Contents |
|-------|----------|
| Candidates | First 5,000 records with funnel flags and scores |
| Funnel Summary | Stage counts, conversion rates, drop-off rates |
| Source Analysis | Source-wise quality scores and hire rates |
| KPI Dashboard | Nine headline KPIs with units |
| Weekly Trends | Week-level application, screen, and hire data |

---

## SQL queries included

Ten queries covering stage-wise conversion rates, top 15% shortlist per role, source effectiveness ranking, department KPI summary, pre-interview loss by role, weekly trends, offer acceptance rate, top scoring candidates, and score distribution bucketed by role.

---

## Tech stack

Python, Pandas, NumPy, Streamlit, Matplotlib, openpyxl, SQLite

---

## Author

Anisha Tiwary
B.Tech Electronics and Computer Science Engineering, KIIT University (2026)
LinkedIn: https://www.linkedin.com/in/anisha-tiwaryyy
GitHub: https://github.com/Anisha-Tiwaryy
