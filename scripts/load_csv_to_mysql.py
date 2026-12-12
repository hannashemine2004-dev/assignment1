import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# Read the CSV file
df = pd.read_csv("data/retail_sales_dataset.csv")
print("Rows in CSV:", len(df))

# Make column names simple (no spaces, small letters)
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# Connect to MySQL
password = quote_plus("YOUR_MYSQL_PASSWORD")
engine = create_engine(f"mysql+pymysql://root:{password}@localhost:3306/assignmentsales")

# Create the table and put the data in it
df.to_sql("retail_sales", engine, if_exists="replace", index=False)
print("Done! Table retail_sales created.")