-- 1. Revenue at Risk & Churn Rate by Contract Type (Product Mix)
SELECT 
    Contract,
    COUNT(customerID) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_lost
FROM customer_orders
GROUP BY Contract
ORDER BY monthly_revenue_lost DESC;

-- 2. Customer Tenure Cohort & Purchasing Frequency Trends
SELECT 
    CASE 
        WHEN tenure <= 12 THEN '0-1 Year (New)'
        WHEN tenure <= 24 THEN '1-2 Years (Growing)'
        ELSE '2+ Years (Mature)'
    END AS tenure_cohort,
    COUNT(*) AS accounts,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_spend,
    ROUND(SUM(TotalCharges), 2) AS cumulative_revenue,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_pct
FROM customer_orders
GROUP BY tenure_cohort
ORDER BY churn_pct DESC;