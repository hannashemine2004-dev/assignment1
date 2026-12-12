import mysql.connector

# Connect to local MySQL server
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD",
    database="assignmentsales"
)

if conn.is_connected():
    print("Connected to MySQL!")

# Run a simple query
cursor = conn.cursor()
cursor.execute("SELECT VERSION()")
print("MySQL version:", cursor.fetchone()[0])

# Clean up
cursor.close()
conn.close()
