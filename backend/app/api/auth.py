from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext
from app.database.db import get_db_session
from app.models.models import User
from app.schemas.auth import LoginRequest, LoginResponse

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db_session)):
    # 1. Cari user berdasarkan email
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalars().first()

    # 2. Validasi User & Password
    if not user:
        raise HTTPException(status_code=400, detail="Email tidak ditemukan")
    
    if not pwd_context.verify(payload.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Password salah")

    # 3. Login Sukses -> Kembalikan Data User
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "token": "fake-jwt-token-for-now" # Nanti kita ganti dengan JWT asli
    }