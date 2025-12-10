# app/database/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from urllib.parse import quote_plus

# Cấu hình kết nối SQL Server – chuẩn nhất 2025
SERVER = os.getenv("DB_SERVER", "localhost")
DATABASE = os.getenv("DB_NAME", "FoodFast_Central_1")
USERNAME = os.getenv("DB_USER", "sa")
PASSWORD = os.getenv("DB_PASSWORD", "YourStrongPassword")  # đổi thành pass của bạn

# Cách 1: Dùng Windows Authentication (nếu bạn dùng Windows login)
# DATABASE_URL = f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes&Encrypt=no"

# Cách 2: Dùng SQL Server Authentication (phổ biến nhất)
PASSWORD_ENCODED = quote_plus(PASSWORD)
DATABASE_URL = (
    f"mssql+pyodbc://{USERNAME}:{PASSWORD_ENCODED}@{SERVER}:1433/{DATABASE}"
    "?driver=ODBC+Driver+18+for+SQL+Server"
    "&Encrypt=yes&TrustServerCertificate=yes"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=False,              # bật True nếu muốn xem SQL log
    future=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()