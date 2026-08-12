from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "student-manager-secret-key"

DATABASE = "database.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    # Login users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Students table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT UNIQUE NOT NULL,
            course TEXT NOT NULL,
            year TEXT NOT NULL,
            email TEXT
        )
    """)

    # Create default login
    existing_user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        ("admin",)
    ).fetchone()

    if existing_user is None:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("admin", "admin123")
        )

    conn.commit()
    conn.close()


# ---------------- LOGIN REQUIRED ----------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)

    return wrapper


# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()

        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("dashboard"))

        return render_template(
            "index.html",
            login_error="Invalid username or password"
        )

    return render_template("index.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():

    conn = get_db()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        dashboard=True,
        students=students,
        total_students=total_students,
        username=session["username"]
    )


# ---------------- ADD STUDENT ----------------

@app.route("/add_student", methods=["POST"])
@login_required
def add_student():

    name = request.form["name"]
    roll_no = request.form["roll_no"]
    course = request.form["course"]
    year = request.form["year"]
    email = request.form["email"]

    conn = get_db()

    try:
        conn.execute("""
            INSERT INTO students
            (name, roll_no, course, year, email)
            VALUES (?, ?, ?, ?, ?)
        """, (name, roll_no, course, year, email))

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()

        return redirect(
            url_for("dashboard", error="Roll number already exists")
        )

    conn.close()

    return redirect(url_for("dashboard"))


# ---------------- DELETE STUDENT ----------------

@app.route("/delete_student/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


# ---------------- EDIT STUDENT ----------------

@app.route("/edit_student/<int:student_id>", methods=["POST"])
@login_required
def edit_student(student_id):

    name = request.form["name"]
    roll_no = request.form["roll_no"]
    course = request.form["course"]
    year = request.form["year"]
    email = request.form["email"]

    conn = get_db()

    try:
        conn.execute("""
            UPDATE students
            SET name = ?,
                roll_no = ?,
                course = ?,
                year = ?,
                email = ?
            WHERE id = ?
        """, (name, roll_no, course, year, email, student_id))

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()

        return redirect(
            url_for("dashboard", error="Roll number already exists")
        )

    conn.close()

    return redirect(url_for("dashboard"))


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)