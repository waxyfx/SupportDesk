import argparse
from getpass import getpass

from sqlalchemy import select

from app import models
from app.auth.security import password_hasher
from app.database import SessionLocal
from app.users.models import User
from app.users.schemas import UserCreate


def main():
    parser = argparse.ArgumentParser(description="Create an administrator account")
    parser.add_argument("email")
    arguments = parser.parse_args()
    password = getpass("Password: ")
    if password != getpass("Repeat password: "):
        raise SystemExit("Passwords do not match")
    data = UserCreate(email=arguments.email, password=password)
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == data.email.lower())) is not None:
            raise SystemExit("Email already exists; no changes made")
        user = User(
            email=data.email.lower(),
            hashed_password=password_hasher.hash(data.password),
            role="admin",
        )
        db.add(user)
        db.commit()
    print("Administrator created")


if __name__ == "__main__":
    main()
