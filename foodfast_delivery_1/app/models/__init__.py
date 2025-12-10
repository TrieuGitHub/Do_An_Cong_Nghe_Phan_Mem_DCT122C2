# app/models/__init__.py
from .base import Base  # CHỈ IMPORT BASE Ở ĐÂY

# KHÔNG import các model ở đây nữa (gây circular import)
# from .user import User        ← XÓA DÒNG NÀY
# from .order import Order      ← XÓA HẾT
# ...

__all__ = ["Base"]