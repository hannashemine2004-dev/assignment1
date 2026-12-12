-- =====================================================================
-- Retail Sales Data Pipeline: Snowflake setup
-- Flow: MySQL -> S3 (Python) -> Snowflake (stage + COPY INTO) -> clean table -> Streamlit
-- Replace the placeholders (YOUR_...) with your own values before running.
-- =====================================================================

-- 1. Database, schemas and warehouse -----------------------------------
CREATE DATABASE IF NOT EXISTS retail_db;
CREATE SCHEMA IF NOT EXISTS retail_db.raw;
CREATE SCHEMA IF NOT EXISTS retail_db.clean;

USE DATABASE retail_db;
USE SCHEMA raw;

-- 2. Storage integration (lets Snowflake read the S3 bucket) -----------
-- The role snowflake_s3_role must exist in AWS IAM with read access to the bucket.
CREATE OR REPLACE STORAGE INTEGRATION s3_int
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::YOUR_AWS_ACCOUNT_ID:role/snowflake_s3_role'
  STORAGE_ALLOWED_LOCATIONS = ('s3://snowflake-sales-bucket-02/retail_sales/');

-- Copy STORAGE_AWS_IAM_USER_ARN and STORAGE_AWS_EXTERNAL_ID from this output
-- into the trust policy of snowflake_s3_role in AWS.
DESC INTEGRATION s3_int;

-- 3. File format and external stage ------------------------------------
CREATE OR REPLACE FILE FORMAT retail_db.raw.csv_format
  TYPE = 'CSV'
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  SKIP_HEADER = 1;

CREATE OR REPLACE STAGE retail_db.raw.s3_stage
  URL = 's3://snowflake-sales-bucket-02/retail_sales/'
  STORAGE_INTEGRATION = s3_int
  FILE_FORMAT = retail_db.raw.csv_format;

-- Check that Snowflake can see the file
LIST @retail_db.raw.s3_stage;

-- 4. Raw table and load from S3 ----------------------------------------
CREATE OR REPLACE TABLE retail_db.raw.retail_sales_raw (
    transaction_id   INT,
    date             DATE,
    customer_id      STRING,
    gender           STRING,
    age              INT,
    product_category STRING,
    quantity         INT,
    price_per_unit   NUMBER(10,2),
    total_amount     NUMBER(12,2)
);

COPY INTO retail_db.raw.retail_sales_raw
  FROM @retail_db.raw.s3_stage
  FILE_FORMAT = (FORMAT_NAME = retail_db.raw.csv_format)
  ON_ERROR = 'CONTINUE';

SELECT COUNT(*) AS raw_rows FROM retail_db.raw.retail_sales_raw;  -- expect 1000

-- 5. Clean table (used by the Streamlit dashboard) ----------------------
CREATE OR REPLACE TABLE retail_db.clean.orders AS
SELECT
    transaction_id,
    date                         AS order_date,
    DATE_TRUNC('month', date)    AS order_month,
    customer_id,
    gender,
    age,
    CASE
        WHEN age < 25  THEN 'Under 25'
        WHEN age <= 34 THEN '25-34'
        WHEN age <= 44 THEN '35-44'
        WHEN age <= 54 THEN '45-54'
        ELSE '55+'
    END                          AS age_group,
    INITCAP(TRIM(product_category)) AS product_category,
    quantity,
    price_per_unit,
    total_amount
FROM retail_db.raw.retail_sales_raw
WHERE transaction_id IS NOT NULL
  AND total_amount IS NOT NULL;

SELECT COUNT(*) AS clean_rows FROM retail_db.clean.orders;  -- expect 1000

-- 6. KPI queries --------------------------------------------------------
-- Total sales and number of orders
SELECT SUM(total_amount) AS total_sales,
       COUNT(*)          AS total_orders,
       AVG(total_amount) AS avg_order_value
FROM retail_db.clean.orders;

-- Sales by product category
SELECT product_category,
       SUM(total_amount) AS revenue,
       SUM(quantity)     AS units_sold
FROM retail_db.clean.orders
GROUP BY product_category
ORDER BY revenue DESC;

-- Monthly sales trend
SELECT order_month,
       SUM(total_amount) AS revenue
FROM retail_db.clean.orders
GROUP BY order_month
ORDER BY order_month;

-- Sales by age group and gender
SELECT age_group, gender, SUM(total_amount) AS revenue
FROM retail_db.clean.orders
GROUP BY age_group, gender
ORDER BY age_group, gender;

-- Repeat customers (customers with more than one order)
SELECT COUNT(*) AS repeat_customers
FROM (
    SELECT customer_id
    FROM retail_db.clean.orders
    GROUP BY customer_id
    HAVING COUNT(*) > 1
);
