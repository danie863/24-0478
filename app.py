"""Cedar Grove — school student registration (Flask + SQLite)."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "registrations.db"

PHONE_RE = re.compile(
    r"^\+?[\d\s\-().]{7,20}$",
)
DIGIT_MIN = 7

app = Flask(__name__)
app.config["SECRET_KEY"] = "cedar-grove-dev-change-me"


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = sqlite3.connect(DATABASE)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_full_name TEXT NOT NULL,
            student_last_name TEXT NOT NULL,
            admission_number TEXT NOT NULL UNIQUE,
            kin_first_name TEXT NOT NULL,
            kin_full_name TEXT NOT NULL,
            kin_phone TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    db.commit()
    db.close()


def validate_phone(phone: str) -> str | None:
    cleaned = phone.strip()
    if not cleaned:
        return "Next of kin phone number is required."
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) < DIGIT_MIN:
        return f"Phone number must include at least {DIGIT_MIN} digits."
    if not PHONE_RE.match(cleaned):
        return "Enter a valid phone number (digits, spaces, +, -, or parentheses)."
    return None


def validate_registration(form: dict[str, str]) -> dict[str, str]:
    errors: dict[str, str] = {}
    required = {
        "student_full_name": "Student full name is required.",
        "student_last_name": "Student last name is required.",
        "admission_number": "Admission number is required.",
        "kin_first_name": "Next of kin first name is required.",
        "kin_full_name": "Next of kin full name is required.",
        "kin_phone": "Next of kin phone number is required.",
    }
    for field, message in required.items():
        if not form.get(field, "").strip():
            errors[field] = message

    if "kin_phone" not in errors:
        phone_error = validate_phone(form.get("kin_phone", ""))
        if phone_error:
            errors["kin_phone"] = phone_error

    admission = form.get("admission_number", "").strip()
    if admission and "admission_number" not in errors:
        if len(admission) < 2:
            errors["admission_number"] = "Admission number looks too short."

    return errors


@app.route("/", methods=["GET", "POST"])
def register():
    form_data = {
        "student_full_name": "",
        "student_last_name": "",
        "admission_number": "",
        "kin_first_name": "",
        "kin_full_name": "",
        "kin_phone": "",
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = {key: request.form.get(key, "").strip() for key in form_data}
        errors = validate_registration(form_data)

        if not errors:
            db = get_db()
            try:
                db.execute(
                    """
                    INSERT INTO students (
                        student_full_name,
                        student_last_name,
                        admission_number,
                        kin_first_name,
                        kin_full_name,
                        kin_phone
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        form_data["student_full_name"],
                        form_data["student_last_name"],
                        form_data["admission_number"],
                        form_data["kin_first_name"],
                        form_data["kin_full_name"],
                        form_data["kin_phone"],
                    ),
                )
                db.commit()
            except sqlite3.IntegrityError:
                errors["admission_number"] = (
                    "That admission number is already registered."
                )
            else:
                flash(
                    f"Registration saved for {form_data['student_full_name']} "
                    f"({form_data['admission_number']}).",
                    "success",
                )
                return redirect(url_for("register", registered=1))

    return render_template(
        "register.html",
        form=form_data,
        errors=errors,
        registered=request.args.get("registered") == "1",
    )


@app.route("/students")
def students():
    rows = get_db().execute(
        """
        SELECT
            id,
            student_full_name,
            student_last_name,
            admission_number,
            kin_first_name,
            kin_full_name,
            kin_phone,
            created_at
        FROM students
        ORDER BY datetime(created_at) DESC, id DESC
        """
    ).fetchall()
    return render_template("students.html", students=rows)


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
