import sqlite3
import pandas as pd

# Load cleaned CSV into SQLite
df = pd.read_csv('data/cleaned_customer_orders.csv')
conn = sqlite3.connect(':memory:')
df.to_sql('customer_orders', conn, index=False, if_exists='replace')

# Read and split queries from churn_analysis.sql
with open('sql/churn_analysis.sql', 'r') as f:
    queries = [q.strip() for q in f.read().split(';') if q.strip()]

contract_df = pd.read_sql_query(queries[0], conn)
cohort_df = pd.read_sql_query(queries[1], conn)

print("\n--- REVENUE AT RISK BY CONTRACT ---")
print(contract_df)

print("\n--- TENURE COHORT TRENDS ---")
print(cohort_df)

# Export summary CSVs for the Excel scorecard
contract_df.to_csv('data/sql_contract_summary.csv', index=False)
cohort_df.to_csv('data/sql_cohort_summary.csv', index=False)
conn.close()