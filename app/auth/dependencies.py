import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.models.people import Role, User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise error

    user = await db.get(User, user_id)
    if user is None or not user.is_active:
        raise error
    return user


def require_role(*allowed: str):
    async def checker(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        result = await db.execute(
            select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == current_user.id, UserRole.is_active.is_(True))
        )
        my_roles = set(result.scalars())

        if not my_roles & set(allowed):
            raise HTTPException(status_code=403, detail="You do not have permission to do this")
        return current_user

    return checker


def require_role_in_department(*allowed: str):
    async def checker(
        department_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        result = await db.execute(
            select(UserRole.id)
            .join(Role, Role.id == UserRole.role_id)
            .where(
                UserRole.user_id == current_user.id,
                UserRole.is_active.is_(True),
                Role.name.in_(allowed),
                or_(
                    UserRole.scope_type == "FACULTY",
                    (UserRole.scope_type == "DEPARTMENT") & (UserRole.scope_id == department_id),
                ),
            )
            .limit(1)
        )
        if result.first() is None:
            raise HTTPException(status_code=403, detail="You do not have permission to do this")
        return current_user

    return checker
