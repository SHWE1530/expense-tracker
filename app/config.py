"""Application configuration settings."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Base configuration for the Expense Tracker application."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH", str(BASE_DIR / "data" / "expenses.db")
    )
    CATEGORIES = (
        "Food",
        "Transport",
        "Utilities",
        "Entertainment",
        "Healthcare",
        "Shopping",
        "Other",
    )
