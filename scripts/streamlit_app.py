import pandas as pd
import streamlit as st
from snowflake.snowpark.context import get_active_session

# ---------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------
CURRENCY = "₹"  # change to "$" if your dataset is in dollars
AGE_ORDER = ["Under 25", "25-34", "35-44", "45-54", "55+"]
BLUE = "#0052CC"

st.set_page_config(
    page_title="Retail Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
.stApp { background-color: #F7F8FC; }
h1, h2, h3 { color: #172B4D; }

.metric-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
    box-shadow: 0 2px 5px rgba(0,0,0,0.04);
}
.metric-label { color: #64748B; font-size: 14px; }
.metric-value {
    color: #172B4D;
    font-size: 26px;
    font-weight: 600;
    white-space: nowrap;
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------
# Data loading (runs inside Snowflake, so no password or secrets.toml)
# ---------------------------------------------------------------
session = get_active_session()


@st.cache_data(show_spinner="Loading data from Snowflake...")
def load_data() -> pd.DataFrame:
    df = session.sql("SELECT * FROM retail_db.clean.orders").to_pandas()
    df.columns = [c.lower() for c in df.columns]
    df["order_date"] = pd.to_datetime(df["order_date"])
    for col in ["total_amount", "quantity", "price_per_unit", "age"]:
        df[col] = pd.to_numeric(df[col])
    return df


def metric_card(label: str, value: str) -> str:
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """


df = load_data()

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
st.title("📊 Retail Sales Intelligence")
st.caption("Sales, customer and product performance analysis")

# ---------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------
st.sidebar.header("🔍 Dashboard Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
date_range = st.sidebar.date_input(
    "Select Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

categories = sorted(df["product_category"].dropna().unique())
genders = sorted(df["gender"].dropna().unique())
age_groups = [a for a in AGE_ORDER if a in df["age_group"].unique()]

sel_category = st.sidebar.multiselect("Product Category", categories, default=categories)
sel_gender = st.sidebar.multiselect("Gender", genders, default=genders)
sel_age = st.sidebar.multiselect("Age Group", age_groups, default=age_groups)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:
    start, end = min_date, max_date

filtered = df[
    (df["order_date"].dt.date >= start)
    & (df["order_date"].dt.date <= end)
    & (df["product_category"].isin(sel_category))
    & (df["gender"].isin(sel_gender))
    & (df["age_group"].isin(sel_age))
]

st.sidebar.markdown("---")
st.sidebar.caption(f"Records displayed: {len(filtered):,}")

if filtered.empty:
    st.warning("No records match the selected filters. Widen the date range or select more options.")
    st.stop()

# ---------------------------------------------------------------
# Business overview (KPI cards)
# ---------------------------------------------------------------
st.subheader("Business Overview")

total_orders = len(filtered)
total_revenue = filtered["total_amount"].sum()
avg_order_value = total_revenue / total_orders
units_sold = int(filtered["quantity"].sum())
total_customers = filtered["customer_id"].nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(metric_card("Total Orders", f"{total_orders:,}"), unsafe_allow_html=True)
c2.markdown(metric_card("Total Revenue", f"{CURRENCY}{total_revenue:,.2f}"), unsafe_allow_html=True)
c3.markdown(metric_card("Average Order Value", f"{CURRENCY}{avg_order_value:,.2f}"), unsafe_allow_html=True)
c4.markdown(metric_card("Units Sold", f"{units_sold:,}"), unsafe_allow_html=True)
c5.markdown(metric_card("Total Customers", f"{total_customers:,}"), unsafe_allow_html=True)

st.write("")

# ---------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------
tab_overview, tab_products, tab_customers = st.tabs(["📈 Overview", "🛍️ Products", "👥 Customers"])

# ---- Overview ----
with tab_overview:
    st.subheader("Sales Performance")
    left, right = st.columns([2, 1])

    with left:
        st.markdown("**Monthly Revenue Trend**")
        monthly = (
            filtered.groupby(filtered["order_date"].dt.to_period("M").dt.to_timestamp())["total_amount"]
            .sum()
            .rename("Revenue")
        )
        st.line_chart(monthly, color=BLUE)

    with right:
        st.markdown("**Revenue by Category**")
        by_cat = filtered.groupby("product_category")["total_amount"].sum().sort_values(ascending=False)
        st.bar_chart(by_cat, color=BLUE)

# ---- Products ----
with tab_products:
    st.subheader("Product Performance")
    left, right = st.columns(2)

    with left:
        st.markdown("**Revenue by Category**")
        st.bar_chart(
            filtered.groupby("product_category")["total_amount"].sum().sort_values(ascending=False),
            color=BLUE,
        )

    with right:
        st.markdown("**Units Sold by Category**")
        st.bar_chart(
            filtered.groupby("product_category")["quantity"].sum().sort_values(ascending=False),
            color=BLUE,
        )

    st.markdown("**Category Summary**")
    summary = (
        filtered.groupby("product_category")
        .agg(
            orders=("transaction_id", "count"),
            units_sold=("quantity", "sum"),
            revenue=("total_amount", "sum"),
            avg_price=("price_per_unit", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .round(2)
    )
    st.dataframe(summary)

# ---- Customers ----
with tab_customers:
    st.subheader("Customer Insights")
    left, right = st.columns(2)

    with left:
        st.markdown("**Revenue by Age Group**")
        by_age = (
            filtered.groupby("age_group")["total_amount"].sum().reindex(AGE_ORDER).dropna()
        )
        st.bar_chart(by_age, color=BLUE)

    with right:
        st.markdown("**Revenue by Gender**")
        st.bar_chart(filtered.groupby("gender")["total_amount"].sum(), color=BLUE)

    st.markdown("**Top 10 Customers by Spend**")
    top_customers = (
        filtered.groupby("customer_id")
        .agg(orders=("transaction_id", "count"), total_spent=("total_amount", "sum"))
        .sort_values("total_spent", ascending=False)
        .head(10)
    )
    st.dataframe(top_customers)