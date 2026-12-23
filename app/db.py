"""SQLite database operations for the Expense Tracker."""

import sqlite3
from pathlib import Path
from typing import Any

from flask import current_app


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection configured with Row factory."""
    db_path = Path(current_app.config["DATABASE_PATH"])
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize the database schema if it does not already exist."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    amount REAL NOT NULL CHECK (amount > 0),
                    category TEXT NOT NULL,
                    expense_date TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
    finally:
        conn.close()


def add_expense(
    name: str,
    amount: float,
    category: str,
    expense_date: str,
    description: str = "",
) -> int:
    """Insert a new expense record and return its generated ID."""
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO expenses (name, amount, category, expense_date, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, amount, category, expense_date, description),
            )
            return int(cursor.lastrowid)
    finally:
        conn.close()


def get_all_expenses() -> list[dict[str, Any]]:
    """Return all expenses ordered from newest date to oldest."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name, amount, category, expense_date, description, created_at
            FROM expenses
            ORDER BY expense_date DESC, id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_total_expenses() -> float:
    """Calculate the total sum of all recorded expenses."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COALESCE(SUM(amount), 0.0) AS total FROM expenses"
        ).fetchone()
        return float(row["total"])
    finally:
        conn.close()


def get_category_totals() -> list[dict[str, Any]]:
    """Return expense totals and counts grouped by category."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                category,
                COALESCE(SUM(amount), 0.0) AS total,
                COUNT(*) AS count
            FROM expenses
            GROUP BY category
            ORDER BY total DESC, category ASC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def delete_expense(expense_id: int) -> bool:
    """Delete an expense by ID. Returns True if a row was deleted."""
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                "DELETE FROM expenses WHERE id = ?",
                (expense_id,),
            )
            return cursor.rowcount > 0
    finally:
        conn.close()
