from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    echo=settings.sql_echo,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Original version (disabled)
# import os
#
# from dotenv import load_dotenv
# from sqlalchemy import create_engine
# from sqlalchemy.orm import DeclarativeBase, sessionmaker
#
# load_dotenv()
#
# DATABASE_URL = os.getenv("DATABASE_URL")
# if DATABASE_URL is None:
#     raise RuntimeError("DATABASE_URL не найден в .env")
#
# engine = create_engine(
#     DATABASE_URL,
#     echo=True,
# )
#
# SessionLocal = sessionmaker(
#     bind=engine,
#     autoflush=False,
#     autocommit=False,
# )
#
#
# class Base(DeclarativeBase):
#     pass
#
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()
