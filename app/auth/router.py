from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role, require_role_in_department
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models.people import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.email == form.username))
    user = result.scalar_one_or_none()

    if user is None or not user.is_active or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@router.get("/admin-check")
async def admin_check(user: User = Depends(require_role("ADMIN"))):
    return {"message": f"Welcome, admin {user.full_name}"}


@router.get("/hod-check")
async def hod_check(user: User = Depends(require_role("HOD"))):
    return {"message": f"Welcome, HOD {user.full_name}"}


@router.get("/departments/{department_id}/hod-check")
async def dept_hod_check(
    department_id: int,
    user: User = Depends(require_role_in_department("HOD")),
):
    return {"message": f"HOD access to department {department_id}"}
