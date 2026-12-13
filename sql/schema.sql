PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_borrower (
    borrower_id TEXT PRIMARY KEY,
    age INTEGER NOT NULL CHECK (age BETWEEN 18 AND 100),
    annual_income REAL NOT NULL CHECK (annual_income > 0),
    employment_length_years INTEGER NOT NULL CHECK (employment_length_years BETWEEN 0 AND 50),
    credit_score INTEGER NOT NULL CHECK (credit_score BETWEEN 300 AND 850),
    debt_to_income_ratio REAL NOT NULL CHECK (debt_to_income_ratio BETWEEN 0 AND 100),
    home_ownership TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_loan (
    loan_id TEXT PRIMARY KEY,
    borrower_id TEXT NOT NULL,
    application_date TEXT NOT NULL,
    loan_amount REAL NOT NULL CHECK (loan_amount > 0),
    term_months INTEGER NOT NULL CHECK (term_months IN (12, 24, 36, 48, 60)),
    interest_rate REAL NOT NULL CHECK (interest_rate BETWEEN 0.1 AND 40),
    purpose TEXT NOT NULL,
    loan_status TEXT NOT NULL CHECK (loan_status IN ('Fully Paid', 'Charged Off', 'Current')),
    default_flag INTEGER NOT NULL CHECK (default_flag IN (0, 1)),
    FOREIGN KEY (borrower_id) REFERENCES dim_borrower (borrower_id)
);

CREATE INDEX IF NOT EXISTS idx_fact_loan_date ON fact_loan (application_date);
CREATE INDEX IF NOT EXISTS idx_fact_loan_status ON fact_loan (loan_status);
CREATE INDEX IF NOT EXISTS idx_fact_loan_borrower ON fact_loan (borrower_id);
