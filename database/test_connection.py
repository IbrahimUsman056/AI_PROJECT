"""Phase 0 - Checks that Python can reach SQL Server using the .env settings."""
import os
from pathlib import Path

import pymssql
from dotenv import load_dotenv

# Load .env from the project root
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

conn = pymssql.connect(
    server=os.getenv("DB_SERVER"),
    port=os.getenv("DB_PORT", "1433"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
)
cursor = conn.cursor()
cursor.execute("SELECT DB_NAME(), @@VERSION")
db_name, version = cursor.fetchone()
print(f"Connected to database: {db_name}")
print(version.splitlines()[0])
conn.close()