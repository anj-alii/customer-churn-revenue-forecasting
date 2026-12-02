import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Churn & Revenue Forecasting Analytics", layout="wide")

# Load datasets
scored_df = pd.read_csv('data/scored_customer_risk.csv')
contract_df = pd.read_csv('data/sql_contract_summary.csv')
cohort_df = pd.read_csv('data/sql_cohort_summary.csv')
forecast_df = pd.read_csv('data/pipeline_revenue_forecast.csv')

# --- SIDEBAR FILTERS ---
st.sidebar.header("🔍 Segment Filters")
selected_contracts = st.sidebar.multiselect(
    "Contract Type:",
    options=scored_df['Contract'].unique(),
    default=scored_df['Contract'].unique()
)
risk_threshold = st.sidebar.slider("High-Risk Threshold (%)", 0, 100, 60) / 100.0

filtered_df = scored_df[scored_df['Contract'].isin(selected_contracts)].copy()
filtered_df['Risk_Segment'] = filtered_df['Churn_Probability'].apply(
    lambda p: 'High Risk (>60%)' if p >= risk_threshold else ('Medium Risk (30–60%)' if p >= 0.30 else 'Low Risk (<30%)')
)

high_risk_df = filtered_df[
    (filtered_df['Churn_Flag'] == 0) &
    (filtered_df['Churn_Probability'] >= risk_threshold) &
    (filtered_df['MonthlyCharges'] > 70)
].sort_values(by='Revenue_At_Risk', ascending=False)

# --- HEADER & METRIC STRIP ---
st.title("📈 Commercial Churn & Revenue Forecasting Analytics")
st.caption("End-to-End SQL, Scikit-Learn & Plotly Commercial Risk Dashboard")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Active & Historical Accounts", f"{len(filtered_df):,}")
m2.metric("Churn Rate", f"{filtered_df['Churn_Flag'].mean()*100:.1f}%")
m3.metric("High-Value At-Risk Accounts", f"{len(high_risk_df):,}")
m4.metric("Monthly Revenue at Risk", f"${high_risk_df['MonthlyCharges'].sum():,.0f}")

st.divider()

# --- ROW 1: DONUT CHART & SCATTER PLOT ---
col1, col2 = st.columns([1, 1.4])

with col1:
    st.subheader("1. Portfolio Churn Risk Segmentation")
    seg_counts = filtered_df['Risk_Segment'].value_counts().reset_index()
    seg_counts.columns = ['Risk_Segment', 'Customers']
    fig_donut = px.pie(
        seg_counts,
        names='Risk_Segment',
        values='Customers',
        hole=0.52,
        color='Risk_Segment',
        color_discrete_map={
            'High Risk (>60%)': '#9333EA',
            'Medium Risk (30–60%)': '#C084FC',
            'Low Risk (<30%)': '#E9D5FF'
        }
    )
    fig_donut.update_traces(textposition='inside', textinfo='percent+label')
    fig_donut.update_layout(showlegend=False, margin=dict(t=20, b=20, l=10, r=10))
    st.plotly_chart(fig_donut, use_container_width=True)

with col2:
    st.subheader("2. Revenue Exposure Matrix (Spend vs. Churn Risk)")
    sample_df = filtered_df.sample(min(1000, len(filtered_df)), random_state=42)
    fig_scatter = px.scatter(
        sample_df,
        x='tenure',
        y='MonthlyCharges',
        color='Risk_Segment',
        size='Revenue_At_Risk',
        hover_data=['customerID', 'Contract', 'Churn_Probability'],
        labels={'tenure': 'Customer Tenure (Months)', 'MonthlyCharges': 'Monthly Spend ($)'},
        color_discrete_map={
            'High Risk (>60%)': '#7E22CE',
            'Medium Risk (30–60%)': '#A855F7',
            'Low Risk (<30%)': '#D8B4FE'
        }
    )
    fig_scatter.add_hline(y=70, line_dash="dash", line_color="#64748B", annotation_text="High-Value Threshold ($70/mo)")
    fig_scatter.update_layout(margin=dict(t=20, b=20, l=10, r=10))
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- ROW 2: REVENUE LEAKAGE BAR CHART & TENURE COHORT COMBO CHART ---
col3, col4 = st.columns(2)

with col3:
    st.subheader("3. Monthly Revenue Lost by Contract Type (SQL)")
    fig_contract = px.bar(
        contract_df,
        x='Contract',
        y='monthly_revenue_lost',
        color='churn_rate_pct',
        text_auto='$.2s',
        labels={'monthly_revenue_lost': 'Monthly Revenue Lost ($)', 'churn_rate_pct': 'Churn Rate (%)'},
        color_continuous_scale='Purples'
    )
    fig_contract.update_layout(margin=dict(t=20, b=20, l=10, r=10))
    st.plotly_chart(fig_contract, use_container_width=True)

with col4:
    st.subheader("4. Tenure Cohort Spend vs. Churn Rate (SQL)")
    fig_cohort = go.Figure()
    fig_cohort.add_trace(go.Bar(
        x=cohort_df['tenure_cohort'],
        y=cohort_df['avg_monthly_spend'],
        name='Avg Monthly Spend ($)',
        marker_color='#A855F7'
    ))
    fig_cohort.add_trace(go.Scatter(
        x=cohort_df['tenure_cohort'],
        y=cohort_df['churn_pct'],
        name='Churn Rate (%)',
        yaxis='y2',
        mode='lines+markers+text',
        text=cohort_df['churn_pct'].astype(str) + '%',
        textposition='top center',
        line=dict(color='#4C1D95', width=3)
    ))
    fig_cohort.update_layout(
        yaxis=dict(title='Avg Monthly Spend ($)'),
        yaxis2=dict(title='Churn Rate (%)', overlaying='y', side='right'),
        legend=dict(orientation='h', y=1.12),
        margin=dict(t=30, b=20, l=10, r=10)
    )
    st.plotly_chart(fig_cohort, use_container_width=True)

# --- ROW 3: PIPELINE FORECAST LINE CHART & ACTIONABLE RETENTION TABLE ---
col5, col6 = st.columns([1, 1.5])

with col5:
    st.subheader("5. 3-Month Pipeline Revenue Forecast")
    fig_forecast = px.line(
        forecast_df,
        x='Projected_Period',
        y='Projected_Pipeline_Revenue',
        markers=True,
        text='Projected_Pipeline_Revenue',
        labels={'Projected_Period': 'Forecast Horizon', 'Projected_Pipeline_Revenue': 'Projected Revenue ($)'}
    )
    fig_forecast.update_traces(line_color='#7C3AED', line_width=3, marker_size=10, textposition='top center')
    fig_forecast.update_layout(margin=dict(t=20, b=20, l=10, r=10))
    st.plotly_chart(fig_forecast, use_container_width=True)

with col6:
    st.subheader(f"6. Priority Retention Action List ({len(high_risk_df)} Accounts)")
    st.dataframe(
        high_risk_df[['customerID', 'Contract', 'tenure', 'MonthlyCharges', 'Churn_Probability', 'Revenue_At_Risk']].head(50),
        use_container_width=True,
        hide_index=True
    )