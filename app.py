import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Sales & Revenue Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- TITLE & DESCRIPTION ---
st.title("📊 Sales & Revenue Analytics Dashboard")
st.markdown("An interactive business intelligence portal to analyze product performance, revenue trends, and regional sales metrics.")
st.markdown("---")

# --- DATA LOADING ---
@st.cache_data
def load_data():
    # If sample_data.csv doesn't exist, we fallback to generating a dummy dataset
    try:
        df = pd.read_csv("sample_data.csv")
        df['Date'] = pd.to_datetime(df['Date'])
    except FileNotFoundError:
        # Generate clean mock data dynamically if file is missing
        import numpy as np
        np.random.seed(42)
        dates = pd.date_range(start="2025-01-01", end="2025-12-31", freq="D")
        products = ['Cloud AI Suite', 'ML Edge Appliance', 'Data Pipeline API', 'DevOps Automator']
        regions = ['North America', 'Europe', 'Asia-Pacific', 'Latin America']
        
        data = {
            'Date': np.random.choice(dates, 500),
            'Product': np.random.choice(products, 500),
            'Region': np.random.choice(regions, 500),
            'Units Sold': np.random.randint(1, 20, 500),
            'Unit Price': np.random.choice([150, 450, 80, 200], 500)
        }
        df = pd.DataFrame(data)
        df['Revenue'] = df['Units Sold'] * df['Unit Price']
        df['COGS'] = df['Revenue'] * np.random.uniform(0.4, 0.6, 500) # Cost of goods sold
        df.to_csv("sample_data.csv", index=False)
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("🎛️ Filter Control Panel")

# Upload layout alternative
uploaded_file = st.sidebar.file_uploader("Upload your Excel/CSV file", type=["csv", "xlsx"])
if uploaded_file is not None:
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    df['Date'] = pd.to_datetime(df['Date'])

# Interactive Slicers
region_filter = st.sidebar.multiselect("Select Region:", options=df["Region"].unique(), default=df["Region"].unique())
product_filter = st.sidebar.multiselect("Select Product:", options=df["Product"].unique(), default=df["Product"].unique())

# Filtered DataFrame
filtered_df = df[df["Region"].isin(region_filter) & df["Product"].isin(product_filter)]

# --- MAIN KPI CARDS ---
total_revenue = filtered_df["Revenue"].sum()
total_units = filtered_df["Units Sold"].sum()
avg_order_value = filtered_df["Revenue"].mean() if not filtered_df.empty else 0
gross_profit = (filtered_df["Revenue"].sum() - filtered_df["COGS"].sum())
margin = (gross_profit / total_revenue) * 100 if total_revenue > 0 else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="Total Revenue", value=f"${total_revenue:,.2f}")
with col2:
    st.metric(label="Units Sold", value=f"{total_units:,}")
with col3:
    st.metric(label="Avg Order Value", value=f"${avg_order_value:,.2f}")
with col4:
    st.metric(label="Gross Profit Margin", value=f"{margin:.1f}%")

st.markdown("---")

# --- CHARTS & VISUALIZATIONS ---
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📈 Revenue Trend Over Time")
    # Change 'M' to 'ME' for Month-End frequency grouping
    trend_df = filtered_df.resample('ME', on='Date').sum().reset_index()
    fig_trend = px.line(trend_df, x='Date', y='Revenue', markers=True, 
                        title="Monthly Revenue Stream", template="plotly_white")
    st.plotly_chart(fig_trend, use_container_width=True)

with chart_col2:
    st.subheader("🏆 Top Performing Products")
    product_df = filtered_df.groupby("Product")["Revenue"].sum().reset_index().sort_values(by="Revenue", ascending=True)
    fig_product = px.bar(product_df, x="Revenue", y="Product", orientation='h',
                         title="Revenue Contribution by Product", template="plotly_white",
                         color="Revenue", color_continuous_scale="Viridis")
    st.plotly_chart(fig_product, use_container_width=True)

# --- GEOGRAPHIC DISTRIBUTION ---
st.subheader("🌍 Regional Revenue Distribution")
region_df = filtered_df.groupby("Region")["Revenue"].sum().reset_index()
fig_region = px.pie(region_df, values="Revenue", names="Region", hole=0.4,
                    color_discrete_sequence=px.colors.sequential.RdBu)
st.plotly_chart(fig_region, use_container_width=True)

# --- DATA PREVIEW TABLE ---
st.subheader("📋 Transaction Log Preview")
st.dataframe(filtered_df.sort_values(by="Date", ascending=False).head(100), use_container_width=True)