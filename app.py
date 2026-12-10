"""Library Management System - Flask backend (Python) talking to MySQL."""
import os
from datetime import date, timedelta
import mysql.connector
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

LOAN_DAYS = 14        # days a book can be kept
FINE_PER_DAY = 2      # rupees per late day

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "your_password"),   # <-- change this
    "database": os.getenv("DB_NAME", "library_db"),
}


def query(sql, params=(), fetch=False, one=False):
    """Run a SQL statement. Returns rows (dicts) for SELECT, else lastrowid."""
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if fetch:
            rows = cur.fetchall()
            return (rows[0] if rows else None) if one else rows
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close()
        conn.close()


# ---------- Page ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- Books ----------
@app.get("/api/books")
def list_books():
    q = f"%{request.args.get('q', '')}%"
    rows = query("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s ORDER BY title",
                 (q, q), fetch=True)
    return jsonify(rows)


@app.post("/api/books")
def add_book():
    d = request.json
    copies = int(d.get("copies", 1))
    try:
        query("INSERT INTO books (title, author, isbn, total_copies, available_copies) "
              "VALUES (%s,%s,%s,%s,%s)",
              (d["title"], d["author"], d.get("isbn") or None, copies, copies))
    except mysql.connector.IntegrityError:
        return jsonify(error="A book with this ISBN already exists."), 400
    return jsonify(message="Book added."), 201


@app.delete("/api/books/<int:book_id>")
def delete_book(book_id):
    query("DELETE FROM books WHERE id=%s", (book_id,))
    return jsonify(message="Book deleted.")


# ---------- Members ----------
@app.get("/api/members")
def list_members():
    return jsonify(query("SELECT * FROM members ORDER BY name", fetch=True))


@app.post("/api/members")
def add_member():
    d = request.json
    try:
        query("INSERT INTO members (name, email, phone) VALUES (%s,%s,%s)",
              (d["name"], d["email"], d.get("phone")))
    except mysql.connector.IntegrityError:
        return jsonify(error="A member with this email already exists."), 400
    return jsonify(message="Member added."), 201


# ---------- Issue / Return ----------
@app.get("/api/issues")
def list_issues():
    rows = query("""SELECT i.*, b.title, m.name AS member
                    FROM issues i JOIN books b ON b.id=i.book_id
                    JOIN members m ON m.id=i.member_id
                    ORDER BY i.return_date IS NOT NULL, i.due_date""", fetch=True)
    for r in rows:
        for k in ("issue_date", "due_date", "return_date"):
            r[k] = r[k].isoformat() if r[k] else None
        r["fine"] = float(r["fine"] or 0)
    return jsonify(rows)


@app.post("/api/issue")
def issue_book():
    d = request.json
    book = query("SELECT available_copies FROM books WHERE id=%s", (d["book_id"],), True, True)
    if not book or book["available_copies"] < 1:
        return jsonify(error="No copies of this book are available."), 400
    today = date.today()
    query("INSERT INTO issues (book_id, member_id, issue_date, due_date) VALUES (%s,%s,%s,%s)",
          (d["book_id"], d["member_id"], today, today + timedelta(days=LOAN_DAYS)))
    query("UPDATE books SET available_copies = available_copies - 1 WHERE id=%s", (d["book_id"],))
    return jsonify(message=f"Book issued. Due in {LOAN_DAYS} days.")


@app.post("/api/return/<int:issue_id>")
def return_book(issue_id):
    row = query("SELECT * FROM issues WHERE id=%s AND return_date IS NULL", (issue_id,), True, True)
    if not row:
        return jsonify(error="This issue record is not open."), 404
    late_days = max((date.today() - row["due_date"]).days, 0)
    fine = late_days * FINE_PER_DAY
    query("UPDATE issues SET return_date=%s, fine=%s WHERE id=%s", (date.today(), fine, issue_id))
    query("UPDATE books SET available_copies = available_copies + 1 WHERE id=%s", (row["book_id"],))
    return jsonify(message=f"Book returned. Fine: ₹{fine}")


# ---------- Dashboard numbers ----------
@app.get("/api/stats")
def stats():
    s = query("""SELECT
        (SELECT COUNT(*) FROM books) AS titles,
        (SELECT COUNT(*) FROM members) AS members,
        (SELECT COUNT(*) FROM issues WHERE return_date IS NULL) AS issued,
        (SELECT COUNT(*) FROM issues WHERE return_date IS NULL AND due_date < CURDATE()) AS overdue""",
              fetch=True, one=True)
    return jsonify(s)


if __name__ == "__main__":
    app.run(debug=True)
