# Viva Preparation

Use these prompts to explain the project in your own words before reading the answer cues.

1. **What problem does the project address?**  
   Explain why duplicates, missing values, invalid values, and inconsistent labels should be handled before comparing repayment outcomes.

2. **Why is the dataset synthetic?**  
   It is reproducible, safe to share, and lets the project intentionally include data-quality issues. Its results do not represent real lending.

3. **Why are there separate borrower and loan tables?**  
   Borrower attributes and loan attributes are separate entities; a foreign key connects each loan to its borrower.

4. **How do you define the default rate?**  
   Charged Off count divided by Fully Paid plus Charged Off count. Current loans have unresolved outcomes and are excluded.

5. **How does the fixed seed help?**  
   It makes generation repeatable so another run can recreate the same input data and verify the workflow.

6. **What happens to duplicate rows?**  
   The cleaning step keeps one row per borrower or loan key and records the number removed.

7. **How are missing or invalid numeric values handled?**  
   Values outside the allowed range are treated as missing, then imputed with the valid column median; the cleaning log records repair counts.

8. **What is the purpose of SQLite and SQL in this project?**  
   SQLite stores the cleaned entities with keys and constraints; SQL answers grouped questions and provides an independent KPI check.

9. **What does the descriptive risk band mean?**  
   It groups records using transparent credit-score and debt-to-income rules. It is not a trained model, individual risk score, or lending recommendation.

10. **What are the main limitations?**  
    Outcomes are generated from simple assumptions, the data is not representative, and segment associations do not establish causes. The project is descriptive rather than predictive.

## Code walkthrough order

Explain the project in pipeline order: `src/01_generate_data.py` creates reproducible raw tables; `src/02_clean_data.py` repairs them and writes an audit log; `sql/schema.sql` defines the relational model; `sql/load_and_sql.py` loads it and exports query results; `src/04_analysis_charts.py` calculates KPIs and charts; `app/streamlit_app.py` filters and displays the results; and `tests/test_pipeline.py` checks reproducibility, cleaning, and SQL/Python consistency.
