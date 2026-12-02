import pandas as pd

# Load all generated outputs
scored_df = pd.read_csv('data/scored_customer_risk.csv')
contract_df = pd.read_csv('data/sql_contract_summary.csv')
cohort_df = pd.read_csv('data/sql_cohort_summary.csv')
forecast_df = pd.read_csv('data/pipeline_revenue_forecast.csv')

# Filter top high-risk accounts for the Retention Action List tab
action_list = scored_df[scored_df['High_Value_Risk_Flag'] == 'High Risk - Action Required'][
    ['customerID', 'Contract', 'tenure', 'MonthlyCharges', 'TotalCharges', 'Churn_Probability', 'Revenue_At_Risk']
].sort_values(by='Revenue_At_Risk', ascending=False)

# Create Executive KPI Summary table
kpi_summary = pd.DataFrame({
    'KPI Metric': [
        'Total Customers Analyzed',
        'Overall Historical Churn Rate (%)',
        'Total Monthly Recurring Revenue ($)',
        'High-Value Active Accounts Flagged',
        'Monthly Revenue Protected if Retained ($)',
        'Projected Next-Month Pipeline Revenue ($)'
    ],
    'Value': [
        len(scored_df),
        round(scored_df['Churn_Flag'].mean() * 100, 2),
        round(scored_df['MonthlyCharges'].sum(), 2),
        len(action_list),
        round(action_list['MonthlyCharges'].sum(), 2),
        forecast_df['Projected_Pipeline_Revenue'].iloc[0]
    ]
})

# Export multi-sheet Excel KPI Scorecard
output_file = 'Customer_Retention_Scorecard.xlsx'
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    kpi_summary.to_excel(writer, sheet_name='Executive_KPI_Summary', index=False)
    contract_df.to_excel(writer, sheet_name='Contract_Mix_Analysis', index=False)
    cohort_df.to_excel(writer, sheet_name='Tenure_Cohort_Trends', index=False)
    forecast_df.to_excel(writer, sheet_name='Pipeline_Forecast', index=False)
    action_list.to_excel(writer, sheet_name='High_Risk_Action_List', index=False)

print(f"Created {output_file} with 5 KPI tabs!")