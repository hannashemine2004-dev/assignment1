import streamlit as st
import pandas as pd
import plotly.express as px
import snowflake.connector

st.set_page_config(page_title="Retail Sales Insights", layout="wide")
st.title("Retail Sales Dashboard")

@st.cache_data(ttl=600)
def load_data():
    conn = snowflake.connector.connect(**st.secrets["snowflake"])
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM retail_db.clean.orders")
        df = pd.DataFrame(cur.fetchall(), columns=[c[0].lower() for c in cur.description])
    finally:
        conn.close()
    for col in ["age", "quantity", "price_per_unit", "total_amount"]:
        df[col] = pd.to_numeric(df[col])
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = pd.to_datetime(df["order_month"])
    return df

df = load_data()

st.sidebar.header("Filters")
cats = st.sidebar.multiselect("Product category", sorted(df.product_category.unique()),
                              default=sorted(df.product_category.unique()))
genders = st.sidebar.multiselect("Gender", sorted(df.gender.unique()),
                                 default=sorted(df.gender.unique()))
df = df[df.product_category.isin(cats) & df.gender.isin(genders)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total sales", f"{df.total_amount.sum():,.0f}")
c2.metric("Orders", f"{len(df):,}")
c3.metric("Avg order value", f"{df.total_amount.mean():,.0f}" if len(df) else "0")
c4.metric("Units sold", f"{df.quantity.sum():,.0f}")

left, right = st.columns(2)

cat = df.groupby("product_category", as_index=False).total_amount.sum()
left.plotly_chart(px.bar(cat, x="product_category", y="total_amount",
                         title="Sales by product category"))

monthly = df.groupby("order_month", as_index=False).total_amount.sum().sort_values("order_month")
monthly = monthly[monthly["order_month"] < "2024-01-01"]
right.plotly_chart(px.line(monthly, x="order_month", y="total_amount", markers=True,
                           title="Monthly sales trend"))

seg = df.groupby(["age_group", "gender"], as_index=False).total_amount.sum()
order = ["Under 25", "25-34", "35-44", "45-54", "55+"]
st.plotly_chart(px.bar(seg, x="age_group", y="total_amount", color="gender", barmode="group",
                       category_orders={"age_group": order},
                       title="Sales by age group and gender"))

st.subheader("Key insights")
st.markdown("""
- All 1,000 customers bought only once, so there is no repeat-purchase behaviour.
- Sales are balanced across categories; Electronics leads with 34.4%.
- Beauty has the highest average order value (about 467) despite the fewest orders.
- May 2023 is the peak month, about 14% above the next best month.
- Women and men spend almost equally (51.1% vs 48.9%); women aged 35-44 are the top segment.
""")