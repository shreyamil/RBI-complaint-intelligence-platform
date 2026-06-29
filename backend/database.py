"""
Database connection setup.
Defaults to a local PostgreSQL DB. Override with the DATABASE_URL env var.
(For quick local testing without Postgres installed, you can set
 DATABASE_URL=sqlite:///./rbi.db -- the same SQLAlchemy code works as-is.)
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/rbi_complaints",
)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
