
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

# Development / application database
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Test database (optional outside the test environment)
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

test_engine = None
TestSessionLocal = None

if TEST_DATABASE_URL:
    test_engine = create_engine(TEST_DATABASE_URL)

    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

Base = declarative_base()
