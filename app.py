"""
Medicine Reminder App
---------------------
This is the main Flask application file.
It handles:
  - User registration, login, and logout (using sessions)
  - Adding, editing, deleting, and viewing medicine reminders
  - Connecting to the SQLite database

Beginner note: Flask is a "micro" web framework. That means it gives us
just the basics (routing, templates, sessions) and lets us decide how
to organize everything else. Here, we keep all our routes in this one
file to keep things simple for learning purposes.
"""

import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash

# ---------------------------------------------------------------------------
# APP SETUP
# ---------------------------------------------------------------------------

app = Flask(__name__)

# The secret key is used by Flask to securely sign session cookies.
# In a real production app, this should be a long random value kept secret
# (for example, loaded from an environment variable). For learning purposes,
# a fixed string is fine here.
app.secret_key = "medicine-reminder-secret-key-change-this-in-production"

DATABASE = "database.db"


# ---------------------------------------------------------------------------
# DATABASE HELPERS
# ---------------------------------------------------------------------------

def get_db():
    """
    Returns a connection to the SQLite database.

    We store the connection on Flask's special 'g' object, which is a
    place to keep data that is only valid for the current request.
    This means we don't open a brand-new connection every single time
    we need one within the same request - we reuse it.
    """
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        # This makes rows behave like dictionaries (row["column_name"])
        # instead of plain tuples (row[0], row[1], ...), which is much
        # easier to read in our templates and code.
        g.db.row_factory = sqlite3.Row
        # Enforce foreign key constraints (so medicines are linked properly to users)
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    """Automatically closes the database connection after each request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """
    Creates the database tables if they don't already exist.
    This runs once when the app starts.
    """
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Table to store registered users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Table to store medicine reminders, linked to a user
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            dosage TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            notes TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    db.commit()
    db.close()


# ---------------------------------------------------------------------------
# AUTH HELPER (a simple "decorator" to protect pages that need login)
# ---------------------------------------------------------------------------

def login_required(view_function):
    """
    This is a decorator. Putting @login_required above a route function
    means: "Before running this page's code, check if the user is logged in.
    If not, send them to the login page instead."

    Beginner note: a decorator is just a function that wraps another
    function to add extra behavior, without changing the original
    function's code.
    """
    from functools import wraps

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)

    return wrapped_view


# ---------------------------------------------------------------------------
# ROUTES: HOME
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Public landing page. If already logged in, go straight to dashboard."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


# ---------------------------------------------------------------------------
# ROUTES: REGISTER
# ---------------------------------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # --- Basic validation ---
        if not name or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        db = get_db()

        # Check if the email is already registered
        existing_user = db.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()

        if existing_user:
            flash("An account with this email already exists.", "error")
            return render_template("register.html")

        # Never store plain-text passwords! We hash them first.
        # A hash is a one-way scrambled version of the password - it can't
        # be reversed back into the original password.
        hashed_password = generate_password_hash(password)

        db.execute(
            "INSERT INTO users (name, email, password, created_at) VALUES (?, ?, ?, ?)",
            (name, email, hashed_password, datetime.now().isoformat()),
        )
        db.commit()

        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------------------------------------------------------------------
# ROUTES: LOGIN
# ---------------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        # check_password_hash compares the entered password with the
        # stored hash, without ever needing to know the original password.
        if user is None or not check_password_hash(user["password"], password):
            flash("Invalid email or password.", "error")
            return render_template("login.html")

        # Save the logged-in user's info in the session (a secure cookie).
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]

        flash(f"Welcome back, {user['name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


# ---------------------------------------------------------------------------
# ROUTES: LOGOUT
# ---------------------------------------------------------------------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# ROUTES: DASHBOARD
# ---------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    medicines = db.execute(
        "SELECT * FROM medicines WHERE user_id = ? ORDER BY date ASC, time ASC",
        (session["user_id"],),
    ).fetchall()

    # We calculate "now" here and pass it to the template so the page can
    # compare each medicine's date/time against the current moment to
    # decide whether it is upcoming, due, or overdue.
    now = datetime.now()

    return render_template(
        "dashboard.html",
        medicines=medicines,
        user_name=session.get("user_name"),
        current_date=now.strftime("%Y-%m-%d"),
        current_time=now.strftime("%H:%M"),
    )


# ---------------------------------------------------------------------------
# ROUTES: ADD MEDICINE
# ---------------------------------------------------------------------------

@app.route("/add_medicine", methods=["GET", "POST"])
@login_required
def add_medicine():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        dosage = request.form.get("dosage", "").strip()
        date = request.form.get("date", "").strip()
        time = request.form.get("time", "").strip()
        notes = request.form.get("notes", "").strip()

        if not name or not dosage or not date or not time:
            flash("Please fill in medicine name, dosage, date, and time.", "error")
            return render_template("add_medicine.html")

        db = get_db()
        db.execute(
            """INSERT INTO medicines (user_id, name, dosage, date, time, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (session["user_id"], name, dosage, date, time, notes, datetime.now().isoformat()),
        )
        db.commit()

        flash("Medicine reminder added successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("add_medicine.html")


# ---------------------------------------------------------------------------
# ROUTES: EDIT MEDICINE
# ---------------------------------------------------------------------------

@app.route("/edit_medicine/<int:medicine_id>", methods=["GET", "POST"])
@login_required
def edit_medicine(medicine_id):
    db = get_db()

    # Make sure the medicine belongs to the logged-in user before
    # allowing them to view or edit it. This prevents one user from
    # editing another user's medicines just by guessing an ID in the URL.
    medicine = db.execute(
        "SELECT * FROM medicines WHERE id = ? AND user_id = ?",
        (medicine_id, session["user_id"]),
    ).fetchone()

    if medicine is None:
        flash("Medicine not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        dosage = request.form.get("dosage", "").strip()
        date = request.form.get("date", "").strip()
        time = request.form.get("time", "").strip()
        notes = request.form.get("notes", "").strip()

        if not name or not dosage or not date or not time:
            flash("Please fill in medicine name, dosage, date, and time.", "error")
            return render_template("edit_medicine.html", medicine=medicine)

        db.execute(
            """UPDATE medicines
               SET name = ?, dosage = ?, date = ?, time = ?, notes = ?
               WHERE id = ? AND user_id = ?""",
            (name, dosage, date, time, notes, medicine_id, session["user_id"]),
        )
        db.commit()

        flash("Medicine reminder updated successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("edit_medicine.html", medicine=medicine)


# ---------------------------------------------------------------------------
# ROUTES: DELETE MEDICINE
# ---------------------------------------------------------------------------

@app.route("/delete_medicine/<int:medicine_id>", methods=["POST"])
@login_required
def delete_medicine(medicine_id):
    db = get_db()
    db.execute(
        "DELETE FROM medicines WHERE id = ? AND user_id = ?",
        (medicine_id, session["user_id"]),
    )
    db.commit()

    flash("Medicine reminder deleted.", "success")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------------------
# ROUTES: VIEW MEDICINE DETAILS
# ---------------------------------------------------------------------------

@app.route("/medicine/<int:medicine_id>")
@login_required
def view_medicine(medicine_id):
    db = get_db()
    medicine = db.execute(
        "SELECT * FROM medicines WHERE id = ? AND user_id = ?",
        (medicine_id, session["user_id"]),
    ).fetchone()

    if medicine is None:
        flash("Medicine not found.", "error")
        return redirect(url_for("dashboard"))

    return render_template("view_medicine.html", medicine=medicine)


# ---------------------------------------------------------------------------
# RUN THE APP
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()  # Make sure tables exist before the app starts
    app.run(debug=True)
