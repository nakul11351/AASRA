from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.models.user import UserSignup, UserLogin
from app.database import users_collection
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


async def authenticate_user(email: str, password: str):
    user = await users_collection.find_one({"email": email})

    if not user or not verify_password(
        password, user["password"]
    ):
        return None

    return user


@router.post("/signup")
async def signup(user: UserSignup):

    existing_user = await users_collection.find_one(
        {"email": user.email}
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user_data = {
        "name": user.name,
        "email": user.email,
        "password": hash_password(user.password),
        "role": "PATIENT"
    }

    result = await users_collection.insert_one(user_data)

    return {
        "message": "Registration successful",
        "user_id": str(result.inserted_id)
    }


# JSON login: preserves your existing API
@router.post("/login")
async def login(user: UserLogin):

    existing_user = await authenticate_user(
        user.email,
        user.password
    )

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(
        str(existing_user["_id"]),
        existing_user["role"]
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": existing_user["role"]
    }


# OAuth2 login: used by Swagger Authorize
@router.post("/token")
async def login_for_swagger(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    existing_user = await authenticate_user(
        form_data.username,
        form_data.password
    )

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(
        str(existing_user["_id"]),
        existing_user["role"]
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }
