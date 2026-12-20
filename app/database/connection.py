
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.logging_config import setup_logging


# ==========================================
# LOGGING
# ==========================================

setup_logging()
logger = logging.getLogger("smart_city.database")


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    logger.critical("DATABASE_URL is missing from environment configuration.")
    raise ValueError("DATABASE_URL is not configured.")


# ==========================================
# CREATE DATABASE ENGINE
# ==========================================

try:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )

    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    logger.info("Database connection configuration created successfully.")

except Exception:
    logger.exception("Failed to create database engine.")
    raise
