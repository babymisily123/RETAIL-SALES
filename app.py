import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Retail Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Retail Sales Dashboard")

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("retail_sales_clean.csv")

    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["Month"] = df["OrderDate"].dt.to_period("M").astype(str)

    return df

df = load_data()

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🔍 Filters")

# Date Range
min_date = df["OrderDate"].min()
max_date = df["OrderDate"].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Region
regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

# Category
categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

# Segment
segments = st.sidebar.multiselect(
    "Segment",
    options=sorted(df["Segment"].unique()),
    default=sorted(df["Segment"].unique())
)

# -----------------------------
# Apply Filters
# -----------------------------
filtered_df = df.copy()

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["OrderDate"] >= pd.to_datetime(start_date))
        & (filtered_df["OrderDate"] <= pd.to_datetime(end_date))
    ]

filtered_df = filtered_df[
    filtered_df["Region"].isin(regions)
]

filtered_df = filtered_df[
    filtered_df["Category"].isin(categories)
]

filtered_df = filtered_df[
    filtered_df["Segment"].isin(segments)
]

# -----------------------------
# KPI Cards
# -----------------------------
total_revenue = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["OrderID"].nunique()

aov = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Revenue", f"${total_revenue:,.0f}")
col2.metric("📈 Profit", f"${total_profit:,.0f}")
col3.metric("🛒 Orders", f"{total_orders:,}")
col4.metric("📦 AOV", f"${aov:,.2f}")

st.divider()

# -----------------------------
# Monthly Sales Trend
# -----------------------------
monthly_sales = (
    filtered_df.groupby("Month")["Sales"]
    .sum()
    .reset_index()
)

fig_monthly = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    title="Monthly Revenue Trend",
    markers=True
)

# -----------------------------
# Sales by Category
# -----------------------------
category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Sales", ascending=False)
)

fig_category = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    title="Sales by Category"
)

# -----------------------------
# Top Customers
# -----------------------------
top_customers = (
    filtered_df.groupby("CustomerName")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Sales", ascending=False)
    .head(10)
)

fig_customers = px.bar(
    top_customers,
    x="CustomerName",
    y="Sales",
    title="Top 10 Customers"
)

# -----------------------------
# Region Comparison
# -----------------------------
region_sales = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .reset_index()
)

fig_region = px.bar(
    region_sales,
    x="Region",
    y="Sales",
    title="Region Comparison"
)

# -----------------------------
# Charts Layout
# -----------------------------
c1, c2 = st.columns(2)

with c1:
    st.plotly_chart(fig_monthly, use_container_width=True)

with c2:
    st.plotly_chart(fig_category, use_container_width=True)

c3, c4 = st.columns(2)

with c3:
    st.plotly_chart(fig_customers, use_container_width=True)

with c4:
    st.plotly_chart(fig_region, use_container_width=True)

# -----------------------------
# Data Table
# -----------------------------
st.subheader("📋 Sales Data")

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=500
)

# -----------------------------
# Download Option
# -----------------------------
csv = filtered_df.to_csv(index=False)

st.download_button(
    label="⬇ Download Filtered Data",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)