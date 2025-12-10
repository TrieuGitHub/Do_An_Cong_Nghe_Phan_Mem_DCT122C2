from fastapi import APIRouter

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/")
def read_products():
    return {"message": "Danh sách sản phẩm - Đang phát triển"}