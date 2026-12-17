import asyncio
from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.people import User


async def main():
    name = input("Full name: ")
    email = input("Email: ")
    password = getpass("Password: ")
    async with SessionLocal() as db:
        db.add(User(full_name=name, email=email, password_hash=hash_password(password)))
        await db.commit()
    print("Created.")


asyncio.run(main())
