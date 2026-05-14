-- ============================================================
-- HIRING FUNNEL INTELLIGENCE — SQL Analysis Queries
-- Database : hiring_data.db  (SQLite)
-- Table    : candidates
-- Author   : Anisha Tiwary
-- ============================================================

-- ─── Q1: Stage-wise Funnel Summary ───────────────────────────
-- Count of candidates reaching each funnel stage
SELECT
    'Application'  AS stage, COUNT(*) AS count FROM candidates
UNION ALL SELECT 'Screening',  SUM(reached_screening)  FROM candidates
UNION ALL SELECT 'Assessment', SUM(reached_assessment) FROM candidates
UNION ALL SELECT 'Interview',  SUM(reached_interview)  FROM candidates
UNION ALL SELECT 'Offer',      SUM(reached_offer)      FROM candidates
UNION ALL SELECT 'Hired',      SUM(hired)              FROM candidates;


-- ─── Q2: Conversion Rate Between Consecutive Stages ─────────
WITH stages AS (
    SELECT
        COUNT(*)                                          AS total_apps,
        ROUND(SUM(reached_screening)  * 100.0 / COUNT(*), 2) AS app_to_screen_pct,
        ROUND(SUM(reached_assessment) * 100.0 / NULLIF(SUM(reached_screening), 0), 2)  AS screen_to_assess_pct,
        ROUND(SUM(reached_interview)  * 100.0 / NULLIF(SUM(reached_assessment), 0), 2) AS assess_to_interview_pct,
        ROUND(SUM(reached_offer)      * 100.0 / NULLIF(SUM(reached_interview), 0), 2)  AS interview_to_offer_pct,
        ROUND(SUM(hired)              * 100.0 / NULLIF(SUM(reached_offer), 0), 2)       AS offer_to_hire_pct
    FROM candidates
)
SELECT * FROM stages;


-- ─── Q3: Top 15% Shortlisted Candidates per Role ─────────────
WITH ranked AS (
    SELECT
        candidate_id, role, department, source,
        composite_score,
        NTILE(100) OVER (PARTITION BY role ORDER BY composite_score DESC) AS percentile
    FROM candidates
)
SELECT *
FROM ranked
WHERE percentile <= 15
ORDER BY role, composite_score DESC;


-- ─── Q4: Recruitment Source Effectiveness ────────────────────
SELECT
    source,
    COUNT(*)                                              AS total_applications,
    SUM(reached_screening)                                AS screened,
    SUM(reached_interview)                                AS interviewed,
    SUM(hired)                                            AS hired,
    ROUND(SUM(hired) * 100.0 / COUNT(*), 2)              AS hire_rate_pct,
    ROUND(SUM(reached_screening) * 100.0 / COUNT(*), 2)  AS screen_rate_pct,
    ROUND(AVG(composite_score), 2)                        AS avg_candidate_score
FROM candidates
GROUP BY source
ORDER BY hire_rate_pct DESC;


-- ─── Q5: Department-wise KPI Summary ─────────────────────────
SELECT
    department,
    COUNT(*)                                              AS total_candidates,
    SUM(shortlisted)                                      AS shortlisted,
    SUM(hired)                                            AS hired,
    ROUND(SUM(hired) * 100.0 / COUNT(*), 2)              AS hire_rate_pct,
    ROUND(AVG(composite_score), 2)                        AS avg_score,
    ROUND(AVG(CASE WHEN hired = 1 THEN time_to_hire_days END), 1) AS avg_time_to_hire_days
FROM candidates
GROUP BY department
ORDER BY hire_rate_pct DESC;


-- ─── Q6: Critical Drop-off — Pre-Interview Loss by Role ──────
SELECT
    role,
    COUNT(*)                                                  AS applicants,
    SUM(reached_interview)                                    AS reached_interview,
    COUNT(*) - SUM(reached_interview)                         AS dropped_before_interview,
    ROUND((COUNT(*) - SUM(reached_interview)) * 100.0 / COUNT(*), 2) AS pre_interview_loss_pct
FROM candidates
GROUP BY role
HAVING pre_interview_loss_pct > 40
ORDER BY pre_interview_loss_pct DESC;


-- ─── Q7: Weekly Application & Hire Trend ─────────────────────
SELECT
    strftime('%W', application_date)         AS iso_week,
    COUNT(*)                                 AS applications,
    SUM(hired)                               AS hired,
    ROUND(SUM(hired) * 100.0 / COUNT(*), 2) AS hire_rate_pct
FROM candidates
GROUP BY iso_week
ORDER BY iso_week;


-- ─── Q8: Offer Acceptance Rate ────────────────────────────────
SELECT
    SUM(reached_offer)                                    AS total_offers,
    SUM(hired)                                            AS accepted,
    ROUND(SUM(hired) * 100.0 / NULLIF(SUM(reached_offer), 0), 2) AS offer_acceptance_rate_pct
FROM candidates;


-- ─── Q9: Top Scoring Candidates (Composite Score) ────────────
SELECT
    candidate_id, role, department, source,
    years_experience,
    composite_score,
    skill_match_score,
    assessment_performance,
    hired
FROM candidates
ORDER BY composite_score DESC
LIMIT 50;


-- ─── Q10: Score Distribution by Role (Percentile Buckets) ────
SELECT
    role,
    ROUND(MIN(composite_score), 1)                          AS min_score,
    ROUND(MAX(composite_score), 1)                          AS max_score,
    ROUND(AVG(composite_score), 1)                          AS avg_score,
    COUNT(CASE WHEN composite_score >= 80 THEN 1 END)       AS high_scorers_80plus,
    COUNT(CASE WHEN composite_score BETWEEN 60 AND 79 THEN 1 END) AS mid_scorers_60_79,
    COUNT(CASE WHEN composite_score < 60 THEN 1 END)        AS low_scorers_below_60
FROM candidates
GROUP BY role
ORDER BY avg_score DESC;
