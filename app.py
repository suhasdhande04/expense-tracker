import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
DB_PATH = "expenses.db"

CATEGORIES = ["Food", "Travel", "Books", "Rent", "Shopping", "Bills", "Other"]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                spent_on TEXT NOT NULL
            )"""
        )


@app.route("/")
def index():
    db = get_db()
    month = request.args.get("month", date.today().strftime("%Y-%m"))

    rows = db.execute(
        "SELECT * FROM expenses WHERE substr(spent_on, 1, 7) = ? ORDER BY spent_on DESC",
        (month,),
    ).fetchall()

    by_cat = db.execute(
        """SELECT category, SUM(amount) AS total FROM expenses
           WHERE substr(spent_on, 1, 7) = ?
           GROUP BY category ORDER BY total DESC""",
        (month,),
    ).fetchall()

    total = sum(r["amount"] for r in rows)
    return render_template(
        "index.html",
        expenses=rows,
        by_cat=by_cat,
        total=total,
        month=month,
        categories=CATEGORIES,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "Other")
    spent_on = request.form.get("spent_on") or date.today().isoformat()
    try:
        amount = float(request.form.get("amount", 0))
    except ValueError:
        amount = 0

    if title and amount > 0 and category in CATEGORIES:
        db = get_db()
        db.execute(
            "INSERT INTO expenses (title, amount, category, spent_on) VALUES (?, ?, ?, ?)",
            (title, amount, category, spent_on),
        )
        db.commit()
    return redirect(url_for("index", month=spent_on[:7]))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete(expense_id):
    db = get_db()
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
