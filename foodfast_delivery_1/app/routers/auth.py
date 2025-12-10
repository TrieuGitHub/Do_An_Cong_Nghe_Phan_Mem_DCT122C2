# app/routers/auth.py

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

# Import từ project
from app.database.database import get_db
from app.models.user import User
from app.utils.security import (
    verify_password,
    get_password_hash,
    create_access_token
)
from app.schemas.user import (
    UserRegister,
    UserLogin,
    Token,
    UserOut
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

# ================================
# ĐĂNG KÝ - HỖ TRỢ TẠO ADMIN
# ================================
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    # Kiểm tra email đã tồn tại chưa
    existing_user = db.query(User).filter(User.email == user_in.email.lower()).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email đã được sử dụng. Vui lòng chọn email khác."
        )

    # Hash mật khẩu
    hashed_password = get_password_hash(user_in.password)

    # Tạo user mới
    new_user = User(
        email=user_in.email.lower(),
        password_hash=hashed_password,
        full_name=user_in.full_name.strip(),
        phone=user_in.phone,
        role=user_in.role  # "user" hoặc "admin"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# ================================
# ĐĂNG NHẬP - TRẢ VỀ JWT TOKEN
# ================================
@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # form_data.username chính là email
    user = db.query(User).filter(User.email == form_data.username.lower()).first()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Tạo token chứa id + role
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role,
            "email": user.email
        }
    )

    return Token(access_token=access_token, token_type="bearer")


# ================================
# LẤY THÔNG TIN USER HIỆN TẠI (bonus - dùng sau này)
# ================================
from fastapi import Header

@router.get("/me", response_model=UserOut)
def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    from app.utils.security import decode_token

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token không hợp lệ")

    token = authorization.split(" ")[1]
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token hết hạn hoặc không hợp lệ")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == UUID(user_id)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")

    return user