import pandas as pd

# 1. Load the raw dataset
df = pd.read_csv('data/customer_orders.csv')

# 2. Fix blank spaces in TotalCharges and impute 0.0 for new (tenure = 0) customers
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].str.strip(), errors='coerce').fillna(0.0)

# 3. Verify zero duplicate customer IDs
assert df['customerID'].duplicated().sum() == 0, "Duplicates found!"

# 4. Standardize redundant service labels
cols = ['MultipleLines', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 
        'TechSupport', 'StreamingTV', 'StreamingMovies']
for col in cols:
    df[col] = df[col].replace({'No internet service': 'No', 'No phone service': 'No'})

# 5. Format binary/categorical flags
df['Churn_Flag'] = df['Churn'].map({'Yes': 1, 'No': 0})
df['SeniorCitizen'] = df['SeniorCitizen'].map({1: 'Yes', 0: 'No'})

# 6. Save the clean file
df.to_csv('data/cleaned_customer_orders.csv', index=False)
print("Done! Cleaned rows:", len(df), "| Remaining nulls:", df.isna().sum().sum())