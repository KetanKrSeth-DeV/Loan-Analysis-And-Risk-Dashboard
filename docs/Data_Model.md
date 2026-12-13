# Data Model

```mermaid
erDiagram
    DIM_BORROWER ||--o{ FACT_LOAN : "borrower_id"
    DIM_BORROWER {
        string borrower_id PK
        int age
        decimal annual_income
        int employment_length_years
        int credit_score
        decimal debt_to_income_ratio
        string home_ownership
        string region
    }
    FACT_LOAN {
        string loan_id PK
        string borrower_id FK
        date application_date
        decimal loan_amount
        int term_months
        decimal interest_rate
        string purpose
        string loan_status
        int default_flag
    }
```

`dim_borrower` stores borrower attributes. `fact_loan` stores each loan and references its borrower with a foreign key. The generated coursework sample has one loan per borrower, while the schema allows a borrower to be referenced by more than one loan. Primary keys prevent duplicate entity IDs; checks constrain age, income, employment duration, score, debt-to-income ratio, loan amount, rate, term, status, and default flag.
