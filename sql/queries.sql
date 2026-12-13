-- Q1. What are the overall portfolio counts, default rate, and average loan amount?
SELECT COUNT(*) AS total_loans,
       SUM(CASE WHEN loan_status <> 'Current' THEN 1 ELSE 0 END) AS resolved_loans,
       SUM(CASE WHEN loan_status = 'Current' THEN 1 ELSE 0 END) AS current_loans,
       SUM(default_flag) AS defaults,
       ROUND(100.0 * SUM(default_flag) /
             NULLIF(SUM(CASE WHEN loan_status <> 'Current' THEN 1 ELSE 0 END), 0), 2) AS default_rate_pct,
       ROUND(AVG(loan_amount), 2) AS average_loan_amount
FROM fact_loan;

-- Q2. How do default rates vary by stated loan purpose?
SELECT purpose, COUNT(*) AS resolved_loans, SUM(default_flag) AS defaults,
       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan
WHERE loan_status <> 'Current'
GROUP BY purpose ORDER BY default_rate_pct DESC;

-- Q3. How do default rates vary by borrower region? (JOIN)
SELECT b.region, COUNT(*) AS resolved_loans, SUM(l.default_flag) AS defaults,
       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan AS l
JOIN dim_borrower AS b USING (borrower_id)
WHERE l.loan_status <> 'Current'
GROUP BY b.region ORDER BY default_rate_pct DESC;

-- Q4. How do default rates vary by loan term?
SELECT term_months, COUNT(*) AS resolved_loans, SUM(default_flag) AS defaults,
       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan
WHERE loan_status <> 'Current'
GROUP BY term_months ORDER BY term_months;

-- Q5. How do default rates vary by borrower credit-score band? (JOIN + CASE)
SELECT CASE
           WHEN b.credit_score >= 720 THEN '720+'
           WHEN b.credit_score >= 650 THEN '650-719'
           ELSE 'Below 650'
       END AS credit_score_band,
       COUNT(*) AS resolved_loans, SUM(l.default_flag) AS defaults,
       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan AS l
JOIN dim_borrower AS b USING (borrower_id)
WHERE l.loan_status <> 'Current'
GROUP BY credit_score_band ORDER BY credit_score_band;

-- Q6. How do default rates vary by debt-to-income band? (JOIN + CASE)
SELECT CASE
           WHEN b.debt_to_income_ratio < 20 THEN 'Below 20%'
           WHEN b.debt_to_income_ratio < 40 THEN '20-39.99%'
           ELSE '40%+'
       END AS dti_band,
       COUNT(*) AS resolved_loans, SUM(l.default_flag) AS defaults,
       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan AS l
JOIN dim_borrower AS b USING (borrower_id)
WHERE l.loan_status <> 'Current'
GROUP BY dti_band ORDER BY dti_band;

-- Q7. How does the default rate change by application month?
SELECT SUBSTR(application_date, 1, 7) AS application_month,
       COUNT(*) AS resolved_loans, SUM(default_flag) AS defaults,
       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) AS default_rate_pct
FROM fact_loan
WHERE loan_status <> 'Current'
GROUP BY application_month ORDER BY application_month;
