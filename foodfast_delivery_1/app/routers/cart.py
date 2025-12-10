# app/routers/cart.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models import User, Product, CartItem
from app.schemas.cart import CartItemCreate, CartItemResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/cart", tags=["cart"])

@router.post("/", response_model=CartItemResponse)
def add_to_cart(
    item_in: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == item_in.product_id).first()
    if not product or not product.is_available:
        raise HTTPException(404, "Sản phẩm không tồn tại hoặc không khả dụng")

    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == item_in.product_id
    ).first()

    if cart_item:
        cart_item.quantity += item_in.quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_id=item_in.product_id,
            quantity=item_in.quantity
        )
        db.add(cart_item)
    db.commit()
    db.refresh(cart_item)

    return {
        "id": str(cart_item.id),
        "product_id": cart_item.product_id,
        "quantity": cart_item.quantity,
        "product_name": product.name,
        "price": product.price,
        "image_url": product.image_url
    }

@router.get("/", response_model=list[CartItemResponse])
def get_cart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    result = []
    for item in items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        result.append({
            "id": str(item.id),
            "product_id": item.product_id,
            "quantity": item.quantity,
            "product_name": product.name,
            "price": product.price,
            "image_url": product.image_url
        })
    return result

@router.delete("/{product_id}")
def remove_from_cart(product_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product_id
    ).first()
    if not item:
        raise HTTPException(404, "Không tìm thấy món trong giỏ")
    db.delete(item)
    db.commit()
    return {"message": "Đã xóa khỏi giỏ hàng"}