import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import accuracy_score, roc_auc_score, mean_absolute_error

# 1. Load cleaned data
df = pd.read_csv('data/cleaned_customer_orders.csv')

# 2. Churn Risk Modeling (Logistic Regression)
# Encode categorical Contract type so the model captures contract risk
X = pd.get_dummies(df[['tenure', 'MonthlyCharges', 'TotalCharges', 'Contract']], drop_first=True)
y = df['Churn_Flag']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = LogisticRegression(max_iter=1000)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
y_prob = clf.predict_proba(X_test)[:, 1]
print(f"Model Accuracy: {accuracy_score(y_test, y_pred):.2%}")
print(f"Model ROC-AUC Score: {roc_auc_score(y_test, y_prob):.3f}")

# Score every customer with Churn Probability & Revenue at Risk
df['Churn_Probability'] = np.round(clf.predict_proba(X)[:, 1], 4)
df['Revenue_At_Risk'] = np.round(df['MonthlyCharges'] * df['Churn_Probability'], 2)

# Flag High-Value At-Risk Accounts (Active customers with >60% churn risk & >$70/mo spend)
df['High_Value_Risk_Flag'] = np.where(
    (df['Churn_Flag'] == 0) & (df['Churn_Probability'] > 0.60) & (df['MonthlyCharges'] > 70),
    'High Risk - Action Required',
    'Standard'
)

flagged = df[df['High_Value_Risk_Flag'] == 'High Risk - Action Required']
print(f"Active High-Value Accounts Flagged for Retention: {len(flagged)}")
print(f"Monthly Revenue Protected if Retained: ${flagged['MonthlyCharges'].sum():,.2f}")

# 3. Revenue Trend & Pipeline Forecast (Linear Regression across Tenure Cohorts)
cohort_rev = df[df['tenure'] > 0].groupby('tenure')['MonthlyCharges'].sum().reset_index()
reg = LinearRegression()
reg.fit(cohort_rev[['tenure']], cohort_rev['MonthlyCharges'])

future_periods = pd.DataFrame({'tenure': [73, 74, 75]})
forecast_rev = reg.predict(future_periods)
forecast_df = pd.DataFrame({
    'Projected_Period': ['Next_Month_1 (M73)', 'Next_Month_2 (M74)', 'Next_Month_3 (M75)'],
    'Projected_Pipeline_Revenue': np.round(forecast_rev, 2)
})

print("\n--- 3-MONTH PIPELINE REVENUE FORECAST ---")
print(forecast_df)

# 4. Export scored dataset & forecast for Excel KPI Scorecard
df.to_csv('data/scored_customer_risk.csv', index=False)
forecast_df.to_csv('data/pipeline_revenue_forecast.csv', index=False)
print("\nSaved scored_customer_risk.csv and pipeline_revenue_forecast.csv in data/!")