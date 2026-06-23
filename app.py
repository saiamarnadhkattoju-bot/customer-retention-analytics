import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set page config
st.set_page_config(
    page_title="Customer Engagement & Retention Dashboard",
    page_icon="📊",
    layout="wide"
)

# Title and Context
st.title("📊 Customer Engagement & Product Utilization Analytics")
st.subheader("Retention Strategy & Churn Optimization Portal")
st.markdown("---")

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv('European_Bank (1).csv')
    return df

try:
    df = load_data()
except:
    st.error("Please place the 'European_Bank (1).csv' file in the same directory as this script.")
    st.stop()

# ----------------- SIDEBAR FILTERS -----------------
st.sidebar.header("🕹️ Dashboard Controls")

# Geography Filter
geo_list = ['All'] + list(df['Geography'].unique())
selected_geo = st.sidebar.selectbox("Select Country/Geography", geo_list)

# Gender Filter
gender_list = ['All'] + list(df['Gender'].unique())
selected_gender = st.sidebar.selectbox("Select Gender", gender_list)

# Product Count Slider
min_prod, max_prod = int(df['NumOfProducts'].min()), int(df['NumOfProducts'].max())
selected_prods = st.sidebar.slider("Number of Products Held", min_prod, max_prod, (min_prod, max_prod))

# Filter Application
filtered_df = df.copy()
if selected_geo != 'All':
    filtered_df = filtered_df[filtered_df['Geography'] == selected_geo]
if selected_gender != 'All':
    filtered_df = filtered_df[filtered_df['Gender'] == selected_gender]
filtered_df = filtered_df[(filtered_df['NumOfProducts'] >= selected_prods[0]) & (filtered_df['NumOfProducts'] <= selected_prods[1])]

# ----------------- KEY METRICS PANEL -----------------
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_cust = len(filtered_df)
    st.metric("Total Bank Customers", f"{total_cust:,}")

with col2:
    overall_churn = filtered_df['Exited'].mean() * 100 if total_cust > 0 else 0
    st.metric("Overall Churn Rate", f"{overall_churn:.2f}%")

with col3:
    active_churn = filtered_df[filtered_df['IsActiveMember'] == 1]['Exited'].mean() * 100 if len(filtered_df[filtered_df['IsActiveMember'] == 1]) > 0 else 0
    st.metric("Active Member Churn", f"{active_churn:.2f}%")

with col4:
    inactive_churn = filtered_df[filtered_df['IsActiveMember'] == 0]['Exited'].mean() * 100 if len(filtered_df[filtered_df['IsActiveMember'] == 0]) > 0 else 0
    st.metric("Inactive Member Churn", f"{inactive_churn:.2f}%")

st.markdown("---")

# ----------------- VISUALIZATIONS -----------------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📦 Churn Rate by Product Depth")
    if total_cust > 0:
        prod_data = filtered_df.groupby('NumOfProducts')['Exited'].mean().reset_index()
        prod_data['Churn Rate (%)'] = prod_data['Exited'] * 100
        
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(data=prod_data, x='NumOfProducts', y='Churn Rate (%)', palette='viridis', ax=ax)
        ax.set_ylabel("Churn Rate (%)")
        ax.set_xlabel("Number of Products")
        st.pyplot(fig)
    else:
        st.warning("No data available for current selection.")

with col_right:
    st.subheader("🔔 Premium 'Silent Churn' Vulnerability")
    # Defining high value as accounts in the upper quartile of positive balances
    positive_bals = df[df['Balance'] > 0]['Balance']
    q3_threshold = positive_bals.quantile(0.75) if len(positive_bals) > 0 else 100000
    
    high_val_df = filtered_df[filtered_df['Balance'] >= q3_threshold]
    
    if len(high_val_df) > 0:
        hv_inactive = len(high_val_df[high_val_df['IsActiveMember'] == 0])
        hv_total = len(high_val_df)
        hv_disengagement = (hv_inactive / hv_total) * 100
        
        st.info(f"**Premium Threshold Set At:** ${q3_threshold:,.2f}")
        st.metric("High-Balance Disengagement Rate", f"{hv_disengagement:.2f}%")
        st.caption("Percentage of affluent clients who hold significant capital but have 0 active engagement flags.")
    else:
        st.warning("No high-balance data matches these filters.")

st.markdown("---")

# ----------------- OPERATIONAL MONITORING PANEL -----------------
st.subheader("⚠️ High-Risk Premium Target List")
st.markdown("Direct list of high-balance, inactive customers flagged for immediate retention intervention.")

at_risk_list = filtered_df[(filtered_df['Balance'] >= q3_threshold) & (filtered_df['IsActiveMember'] == 0) & (filtered_df['Exited'] == 0)]
if len(at_risk_list) > 0:
    st.dataframe(at_risk_list[['CustomerId', 'Surname', 'CreditScore', 'Balance', 'NumOfProducts', 'EstimatedSalary']].sort_values(by='Balance', ascending=False).head(50))
else:
    st.success("No at-risk premium customers found under the selected filters.")