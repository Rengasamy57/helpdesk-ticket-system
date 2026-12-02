import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB = "tickets.db"

def get_db():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    count = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    if count == 0:
        samples = [
            ("Wifi not working", "Wifi is not connecting in lab 2.", "High"),
            ("Password reset", "Forgot my lab computer password.", "Low"),
            ("Printer not printing", "Printer in office shows paper jam.", "Medium"),
        ]
        for title, desc, pri in samples:
            db.execute(
                "INSERT INTO tickets (title, description, priority) VALUES (?, ?, ?)",
                (title, desc, pri),
            )
    db.commit()
    db.close()

@app.route("/")
def home():
    q = request.args.get("q", "")
    f = request.args.get("status", "")
    db = get_db()
    sql = "SELECT * FROM tickets"
    args = []
    if q or f:
        sql += " WHERE "
        parts = []
        if q:
            parts.append("title LIKE ?")
            args.append("%" + q + "%")
        if f:
            parts.append("status = ?")
            args.append(f)
        sql += " AND ".join(parts)
    sql += " ORDER BY id DESC"
    rows = db.execute(sql, args).fetchall()
    db.close()
    return render_template("index.html", tickets=rows, q=q, f=f)

@app.route("/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        title = request.form["title"]
        desc = request.form["description"]
        pri = request.form["priority"]
        db = get_db()
        db.execute(
            "INSERT INTO tickets (title, description, priority) VALUES (?, ?, ?)",
            (title, desc, pri),
        )
        db.commit()
        db.close()
        return redirect(url_for("home"))
    return render_template("new.html")

@app.route("/status/<int:tid>/<status>")
def change_status(tid, status):
    if status in ["Open", "In Progress", "Closed"]:
        db = get_db()
        db.execute("UPDATE tickets SET status = ? WHERE id = ?", (status, tid))
        db.commit()
        db.close()
    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
