# create_db.py – chạy 1 lần để tạo database nếu chưa có
from sqlalchemy import create_engine, text

# URL kết nối tới master (không phải FoodFast_Central_1)
MASTER_URL = "mssql+pyodbc://sa:123@DESKTOP-RLO0VO2\\T90/master?driver=ODBC Driver 17 for SQL Server&TrustServerCertificate=yes"

engine = create_engine(MASTER_URL)

with engine.connect() as conn:
    conn.execute(text("IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'FoodFast_Central_1') CREATE DATABASE [FoodFast_Central_1]"))
    conn.commit()  # Quan trọng: phải commit khi tạo DB

print("Database FoodFast_Central_1 đã sẵn sàng!")