from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.router import router as auth_router
from app.core.database import get_db
from app.users.router import router as users_router

app = FastAPI(title="Faculty Results")

app.include_router(auth_router)

app.include_router(auth_router)

app.include_router(users_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/hello/{name}")
async def greet(name: str):
    return {"message": f"hello {name}"}


@app.get("/db-check")
async def db_check(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT 1"))
    return {"database": result.scalar_one()}
