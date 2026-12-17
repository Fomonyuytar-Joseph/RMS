from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.auth.schemas import UserOut
from app.core.database import get_db
from app.core.security import hash_password
from app.models.academics import Department
from app.models.people import Role, User, UserRole
from app.users.schemas import GrantOut, RoleAssign, UserCreate

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserOut,
    status_code=201,
    dependencies=[Depends(require_role("ADMIN"))],
)
async def create_user(data: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="A user with this email already exists")

    user = User(
        full_name=data.full_name,
        email=data.email,
        phone=data.phone,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


ROLE_SCOPE = {
    "LECTURER": "DEPARTMENT",
    "HOD": "DEPARTMENT",
    "DEAN": "FACULTY",
    "SUPPORT_STAFF": "FACULTY",
    "ADMIN": "FACULTY",
}


@router.post(
    "/{user_id}/roles",
    response_model=GrantOut,
    status_code=201,
    dependencies=[Depends(require_role("ADMIN"))],
)
async def assign_role(user_id: int, data: RoleAssign, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    scope_type = ROLE_SCOPE[data.role]
    if scope_type == "DEPARTMENT":
        if data.department_id is None:
            raise HTTPException(status_code=422, detail="This role needs a department_id")
        department = await db.get(Department, data.department_id)
        if department is None or not department.is_active:
            raise HTTPException(status_code=404, detail="Department not found")
        scope_id = data.department_id
    else:
        if data.department_id is not None:
            raise HTTPException(
                status_code=422,
                detail="This role covers the whole faculty; leave department_id empty",
            )
        scope_id = None

    role = (await db.execute(select(Role).where(Role.name == data.role))).scalar_one()
    db.add(UserRole(user_id=user.id, role_id=role.id, scope_type=scope_type, scope_id=scope_id))
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="This user already has this role")

    return GrantOut(user_id=user.id, role=data.role, scope_type=scope_type, department_id=scope_id)
