# app/routers/restaurant.py
from fastapi import APIRouter, Depends
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/restaurant", tags=["restaurant"])

@router.get("/menu")
def get_restaurant_menu(restaurant_id: str):
    # Sẽ làm sau nếu cần
    return {"message": "Chức năng quản lý nhà hàng"}