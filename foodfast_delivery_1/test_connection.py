# test_connection.py (phiên bản CHẠY ĐƯỢC NGAY với SQLAlchemy 2.0.44)
from app.database.database import engine
from sqlalchemy import text

if __name__ == "__main__":
    try:
        with engine.connect() as conn:
            # Cách 1: Dùng scalar() (tốt nhất)
            result = conn.execute(text("SELECT @@VERSION"))
            version = result.scalar()
            print("KẾT NỐI SQL SERVER THÀNH CÔNG!")
            print(version)

            # Cách 2: (cũng được) dùng fetchone()
            # result = conn.execute(text("SELECT @@VERSION"))
            # print(result.fetchone()[0])

        print("\nThử truy vấn database FoodFast_Central_1...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DB_NAME(), SYSTEM_USER"))
            db_name, user = result.fetchone()
            print(f"Database hiện tại: {db_name}")
            print(f"User đang kết nối: {user}")

    except Exception as e:
        print("Lỗi kết nối:", e)