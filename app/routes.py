"""HTTP route handlers for the Expense Tracker."""

from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app import db
from app.validators import validate_expense_input

main_bp = Blueprint("main", __name__)


def _dashboard_context(form_data: dict | None = None) -> dict:
    """Build template context for the main expense dashboard."""
    return {
        "expenses": db.get_all_expenses(),
        "total_expenses": db.get_total_expenses(),
        "category_totals": db.get_category_totals(),
        "categories": current_app.config["CATEGORIES"],
        "default_date": date.today().isoformat(),
        "form_data": form_data or {},
    }


@main_bp.get("/health")
def health():
    """Health check endpoint for container and uptime monitoring."""
    return {"status": "ok"}, 200


@main_bp.get("/")
def index():
    """Render the main expense tracker dashboard."""
    return render_template("index.html", **_dashboard_context())


@main_bp.post("/expenses")
def create_expense():
    """Validate and save a new expense."""
    cleaned_data, errors = validate_expense_input(
        name=request.form.get("name", ""),
        amount_raw=request.form.get("amount", ""),
        category=request.form.get("category", ""),
        expense_date=request.form.get("expense_date", ""),
        description=request.form.get("description", ""),
        allowed_categories=current_app.config["CATEGORIES"],
    )

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("index.html", **_dashboard_context(request.form)), 400

    try:
        db.add_expense(**cleaned_data)
        flash(f"Added expense '{cleaned_data['name']}' (${cleaned_data['amount']:.2f}).", "success")
    except Exception:
        current_app.logger.exception("Failed to insert expense")
        flash("Could not save the expense due to a database error.", "error")
        return render_template("index.html", **_dashboard_context(request.form)), 500

    return redirect(url_for("main.index"))


@main_bp.post("/expenses/<int:expense_id>/delete")
def remove_expense(expense_id: int):
    """Delete an existing expense by ID."""
    try:
        deleted = db.delete_expense(expense_id)
        if deleted:
            flash("Expense deleted successfully.", "success")
        else:
            flash("Expense not found.", "error")
    except Exception:
        current_app.logger.exception("Failed to delete expense %s", expense_id)
        flash("Could not delete the expense due to a database error.", "error")

    return redirect(url_for("main.index"))
