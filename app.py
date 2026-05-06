import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

conn = sqlite3.connect("finance.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    description TEXT,
    amount REAL,
    type TEXT
)
""")
conn.commit()


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        category = request.form["category"]
        description = request.form.get("description", "")
        amount = float(request.form["amount"])
        t_type = request.form["type"]

        cursor.execute(
            "INSERT INTO transactions (category, description, amount, type) VALUES (?, ?, ?, ?)",
            (category, description, amount, t_type)
        )
        conn.commit()

    cursor.execute("SELECT * FROM transactions")
    data = cursor.fetchall()

    balance = 0
    total_income = 0
    total_expense = 0
    category_data = {}
    suggestions = []

    for row in data:
        category = row[1]
        description = row[2]
        amount = row[3]
        t_type = row[4]

        if t_type == "income":
            balance += amount
            total_income += amount
        else:
            balance -= amount
            total_expense += amount
            category_data[category] = category_data.get(category, 0) + amount

    # Top category
    top_category = max(category_data, key=category_data.get) if category_data else ""

    # 🔥 REAL SUGGESTIONS
    if total_expense > total_income:
        suggestions.append("⚠️ You are spending more than you earn!")

    if top_category:
        suggestions.append(f"💡 Try to reduce spending on {top_category}")

    if total_income > 0:
        savings_rate = ((total_income - total_expense) / total_income) * 100

        if savings_rate > 30:
            suggestions.append("✅ Great savings habit!")
        elif savings_rate < 10:
            suggestions.append("⚠️ Very low savings, try to save more")

    # Chart data
    labels = list(category_data.keys())
    values = list(category_data.values())

    return render_template(
        "index.html",
        transactions=data,
        balance=balance,
        total_income=total_income,
        total_expense=total_expense,
        top_category=top_category,
        labels=labels,
        values=values,
        suggestions=suggestions
    )


@app.route("/delete/<int:id>")
def delete(id):
    cursor.execute("DELETE FROM transactions WHERE id=?", (id,))
    conn.commit()
    return redirect("/")


@app.route("/reset")
def reset():
    cursor.execute("DELETE FROM transactions")
    conn.commit()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)