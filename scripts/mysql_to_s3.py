import io
import boto3
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# ---- Change these 2 things ----
PASSWORD = "YOUR_MYSQL_PASSWORD"
BUCKET = "snowflake-sales-bucket-02"
# --------------------------------

# 1. Connect to MySQL
password = quote_plus(PASSWORD)
engine = create_engine(f"mysql+pymysql://root:{password}@localhost:3306/assignmentsales")

# 2. Read the table
df = pd.read_sql("SELECT * FROM retail_sales", engine)
print("Rows read from MySQL:", len(df))

# 3. Turn it into a CSV (kept in memory)
csv_data = io.StringIO()
df.to_csv(csv_data, index=False)

# 4. Upload to S3
s3 = boto3.client("s3")
s3.put_object(Bucket=BUCKET, Key="retail_sales/retail_sales.csv", Body=csv_data.getvalue())
print(f"Uploaded to s3://{BUCKET}/retail_sales/retail_sales.csv")