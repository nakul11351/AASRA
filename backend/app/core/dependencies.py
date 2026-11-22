from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.core.security import decode_access_token

# Swagger OAuth2 authentication endpoint
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token"
)


async def get_current_user(token: str = Depends(oauth2_scheme)):

    try:
        payload = decode_access_token(token)

        user_id = payload.get("sub")
        role = payload.get("role")

        if not user_id or not role:
            raise ValueError("Invalid token payload")

        return {
            "user_id": user_id,
            "role": role
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )


def require_roles(*allowed_roles):

    async def role_checker(
        user=Depends(get_current_user)
    ):

        if user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )

        return user

    return role_checker
