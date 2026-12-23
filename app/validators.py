"""Input validation helpers for expense form submissions."""

import math
from datetime import datetime
from typing import Any


def validate_expense_input(
    name: str,
    amount_raw: str,
    category: str,
    expense_date: str,
    description: str,
    allowed_categories: tuple[str, ...],
) -> tuple[dict[str, Any], list[str]]:
    """Validate and sanitize expense form fields.

    Returns a tuple of (cleaned_data, errors).
    """
    errors: list[str] = []

    clean_name = (name or "").strip()
    if not clean_name:
        errors.append("Expense name is required.")
    elif len(clean_name) > 100:
        errors.append("Expense name must be 100 characters or fewer.")

    clean_amount = 0.0
    amount_text = (amount_raw or "").strip()
    if not amount_text:
        errors.append("Amount is required.")
    else:
        try:
            parsed = float(amount_text)
            if not math.isfinite(parsed) or parsed <= 0:
                errors.append("Amount must be a positive number greater than 0.")
            else:
                clean_amount = round(parsed, 2)
        except ValueError:
            errors.append("Amount must be a valid number.")

    clean_category = (category or "").strip()
    if not clean_category:
        errors.append("Category is required.")
    elif clean_category not in allowed_categories:
        errors.append("Selected category is invalid.")

    clean_date = (expense_date or "").strip()
    if not clean_date:
        errors.append("Date is required.")
    else:
        try:
            datetime.strptime(clean_date, "%Y-%m-%d")
        except ValueError:
            errors.append("Date must be in YYYY-MM-DD format.")

    clean_description = (description or "").strip()
    if len(clean_description) > 300:
        errors.append("Description must be 300 characters or fewer.")

    cleaned_data = {
        "name": clean_name,
        "amount": clean_amount,
        "category": clean_category,
        "expense_date": clean_date,
        "description": clean_description,
    }
    return cleaned_data, errors
