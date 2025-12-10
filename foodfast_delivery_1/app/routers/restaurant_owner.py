from fastapi import APIRouter

router = APIRouter(prefix="/owner", tags=["Restaurant Owner"])

@router.get("/")
def owner_dashboard():
    return {"message": "Trang quản lý nhà hàng"}