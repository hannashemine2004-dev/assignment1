# Retail Sales Data Pipeline & Analytics

End-to-end data engineering project: **Python, MySQL, AWS S3, Snowflake & Streamlit**

Built by Hanna as a course assignment.

## Project Overview

This project takes a retail sales dataset from Kaggle and moves it through a complete data pipeline: it is loaded into MySQL, exported to an AWS S3 bucket, loaded into Snowflake, cleaned and transformed with SQL, and finally shown in an interactive Streamlit dashboard running inside Snowflake.

## Architecture

```
Kaggle CSV  ->  MySQL  ->  AWS S3  ->  Snowflake  ->  Clean table + KPIs  ->  Streamlit dashboard
              (Python)   (Python)   (Stage + COPY INTO)     (SQL)            (Streamlit in Snowflake)
```

## Tech Stack

| Layer | Tool |
|---|---|
| Source data | Kaggle retail sales dataset (CSV) |
| Staging database | MySQL |
| Scripting | Python (pandas, mysql-connector, boto3) |
| Cloud storage | AWS S3 (Singapore region) with an IAM role for Snowflake access |
| Data warehouse | Snowflake (storage integration, external stage, `COPY INTO`) |
| Dashboard | Streamlit in Snowflake |

## Pipeline Steps

1. **Pick the dataset.** The Kaggle retail sales dataset (`retail_sales_dataset.csv`, 1,000 rows).
2. **Load into MySQL.** A Python script loads the CSV into the `retail_sales` table in the `assignmentsales` database.
3. **Export to S3.** A Python script reads the MySQL table and uploads it to S3 as a CSV (`retail_sales/retail_sales.csv`).
4. **Load into Snowflake.** A storage integration (`s3_int`) and an external stage (`s3_stage`) let Snowflake read the file from S3. `COPY INTO` loads it into `retail_db.raw.retail_sales_raw`.
5. **Clean and transform.** SQL creates `retail_db.clean.orders` with `order_date`, `order_month` and `age_group` columns, then KPI queries are run.
6. **Visualise.** A Streamlit dashboard reads the clean table and shows KPIs, charts and filters.

## Dashboard

The dashboard has five KPI cards, sidebar filters (date range, product category, gender, age group) and three tabs: Overview, Products and Customers.

### Key results

- **Total orders:** 1,000
- **Total revenue:** 456,000
- **Average order value:** 456
- **Units sold:** 2,514
- **Customers:** 1,000 (every customer ordered once, so there are no repeat customers)
- **Product categories:** Electronics, Clothing and Beauty

### Screenshots

**Filters and KPIs**

![Filters and KPIs](DashboardImages/Dashboard_filters.png)

**Overview**

![Overview](DashboardImages/Dashboard_overview.png)

**Products**

![Products](DashboardImages/Dashboard_products.png)

**Customers**

![Customers](DashboardImages/Dashboard_customers.png)

> Note: the last point on the monthly trend chart is a single day (1 Jan 2024), so it looks like a drop. It is a partial month, not a real fall in sales.

## Project Structure

```
assignment1
├── DashboardImages/      Dashboard screenshots
├── data/                 Source dataset (retail_sales_dataset.csv)
├── scripts/              Python scripts (MySQL load, S3 upload, Streamlit apps)
├── sql/
│   └── snowflake_setup.sql   Snowflake integration, stage, COPY INTO, clean table, KPIs
├── .gitignore
└── README.md
```

## How to Run

1. Install the requirements: `pip install pandas mysql-connector-python boto3 streamlit`
2. Load the CSV into MySQL, then run the S3 upload script. Use your own MySQL and AWS credentials. Do not commit them.
3. In Snowflake, run `sql/snowflake_setup.sql`. Replace the placeholders (for example `YOUR_AWS_ACCOUNT_ID`) with your own values.
4. Create a Streamlit app in a Snowflake Workspace, paste in `scripts/streamlit_app.py` and click **Run**.

## Security

Credentials (AWS keys, Snowflake password, `secrets.toml`) are not stored in this repository. They are excluded with `.gitignore`.