"""
app.py - Smart Student Management System (Flask + MySQL)
This file is a complete, ready-to-run Flask application file.
It includes:
- Compatibility shim for pkgutil.get_loader (only if missing)
- Flask app creation using a fixed import_name to avoid __main__.__spec__ issues
- MySQL integration via flask_mysqldb
- Student CRUD, marks management, ranking, stats, CSV export
- Simple admin login (session-based)
- Input validation and comments throughout
"""

# -------------------------
# Compatibility shim (must be before importing Flask)
# -------------------------
# Some Python installations or environments may not expose pkgutil.get_loader.
# Flask internals call pkgutil.get_loader during initialization. If get_loader
# is missing, provide a small shim that uses importlib to find a loader.
import importlib
import pkgutil

if not hasattr(pkgutil, "get_loader"):
    def _shim_get_loader(name):
        # importlib.util.find_spec may raise ValueError for __main__ with no spec.
        try:
            spec = importlib.util.find_spec(name)
            return spec.loader if spec else None
        except ValueError:
            return None
    pkgutil.get_loader = _shim_get_loader

# -------------------------
# Standard imports
# -------------------------
from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response
from flask_mysqldb import MySQL
import csv
import io
from functools import wraps

# -------------------------
# Flask app creation
# -------------------------
# Use a fixed import_name (project name) instead of __name__ to avoid issues
# when running the module as __main__ in some environments.
app = Flask(
    "smart_student_system",
    template_folder="templates",
    static_folder="static"
)
app.secret_key = "change-this-secret-key"  # change for production

# -------------------------
# MySQL configuration (XAMPP defaults)
# -------------------------
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = ""     # set your MySQL root password here if any
app.config["MYSQL_DB"] = "studentdb"

mysql = MySQL(app)

# -------------------------
# Helper functions
# -------------------------
def grade(avg):
    """Return grade letter for average."""
    if avg >= 75:
        return "A"
    if avg >= 65:
        return "B"
    if avg >= 50:
        return "C"
    if avg >= 40:
        return "D"
    return "F"

def require_login(func):
    """Decorator to require admin login for protected routes."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in as admin to access that page.")
            return redirect(url_for("login", next=request.path))
        return func(*args, **kwargs)
    return wrapper

def fetch_all_students(program_filter=None):
    """Return list of (student_id, full_name, program)."""
    cur = mysql.connection.cursor()
    if program_filter and program_filter != "All":
        cur.execute("SELECT student_id, full_name, program FROM students WHERE program=%s", (program_filter,))
    else:
        cur.execute("SELECT student_id, full_name, program FROM students")
    rows = cur.fetchall()
    cur.close()
    return rows

def compute_student_stats(students):
    """
    Given students (list of tuples), compute total, average, grade for each.
    Returns list of dicts.
    """
    cur = mysql.connection.cursor()
    enriched = []
    for s in students:
        sid = s[0]
        cur.execute("SELECT mark FROM marks WHERE student_id=%s", (sid,))
        marks = [r[0] for r in cur.fetchall()]
        total = sum(marks) if marks else 0
        avg = total / len(marks) if marks else 0
        enriched.append({
            "student_id": sid,
            "full_name": s[1],
            "program": s[2],
            "total": total,
            "average": round(avg, 2),
            "grade": grade(avg)
        })
    cur.close()
    return enriched

def class_statistics(ranked):
    """Return (class_avg, highest, lowest) from ranked list of dicts."""
    averages = [r["average"] for r in ranked] if ranked else []
    class_avg = round(sum(averages) / len(averages), 2) if averages else 0
    highest = max(averages) if averages else 0
    lowest = min(averages) if averages else 0
    return class_avg, highest, lowest

# -------------------------
# Routes
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    """Simple admin login using users table (demo: plain text password)."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        cur = mysql.connection.cursor()
        cur.execute("SELECT password FROM users WHERE username=%s", (username,))
        row = cur.fetchone()
        cur.close()
        if row and row[0] == password:
            session["logged_in"] = True
            session["username"] = username
            flash("Logged in successfully.")
            next_url = request.args.get("next") or url_for("index")
            return redirect(next_url)
        flash("Invalid credentials.")
        return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("index"))

@app.route("/")
def index():
    """Dashboard: ranking, stats, program filter."""
    program = request.args.get("program", "All")
    students = fetch_all_students(program_filter=program)
    enriched = compute_student_stats(students)
    ranked = sorted(enriched, key=lambda x: x["average"], reverse=True)
    for i, r in enumerate(ranked, start=1):
        r["rank"] = i
    class_avg, highest, lowest = class_statistics(ranked)

    # programs list for filter
    cur = mysql.connection.cursor()
    cur.execute("SELECT DISTINCT program FROM students")
    programs = [p[0] for p in cur.fetchall() if p[0]]
    cur.close()
    programs = ["All"] + programs

    top_performers = [r for r in ranked if r["average"] == highest] if ranked else []

    return render_template(
        "index.html",
        students=ranked,
        class_avg=class_avg,
        highest=highest,
        lowest=lowest,
        programs=programs,
        selected_program=program,
        top_performers=top_performers
    )

@app.route("/add", methods=["GET", "POST"])
@require_login
def add_student():
    """Add a student and their marks. Server-side validation included."""
    if request.method == "POST":
        sid = request.form.get("student_id", "").strip()
        name = request.form.get("full_name", "").strip()
        program = request.form.get("program", "").strip()
        subjects = request.form.getlist("subject[]")
        marks = request.form.getlist("mark[]")

        if not sid or not name:
            flash("Student ID and Full Name are required.")
            return redirect(url_for("add_student"))

        if len(subjects) < 3:
            flash("Please add at least 3 subjects.")
            return redirect(url_for("add_student"))

        # Validate marks
        try:
            marks_int = []
            for m in marks:
                m = m.strip()
                if m == "":
                    raise ValueError("Empty mark")
                mi = int(m)
                if mi < 0 or mi > 100:
                    raise ValueError("Mark out of range")
                marks_int.append(mi)
        except ValueError:
            flash("Marks must be whole numbers between 0 and 100.")
            return redirect(url_for("add_student"))

        cur = mysql.connection.cursor()
        try:
            cur.execute("INSERT INTO students(student_id, full_name, program) VALUES(%s,%s,%s)", (sid, name, program))
        except Exception:
            mysql.connection.rollback()
            cur.close()
            flash("Student ID must be unique. That ID already exists.")
            return redirect(url_for("add_student"))

        for subj, m in zip(subjects, marks_int):
            cur.execute("INSERT INTO marks(student_id, subject, mark) VALUES(%s,%s,%s)", (sid, subj.strip(), m))
        mysql.connection.commit()
        cur.close()
        flash("Student added successfully.")
        return redirect(url_for("index"))

    return render_template("add_student.html")

@app.route("/view/<sid>")
def view_student(sid):
    """View student report."""
    cur = mysql.connection.cursor()
    cur.execute("SELECT full_name, program FROM students WHERE student_id=%s", (sid,))
    student = cur.fetchone()
    if not student:
        cur.close()
        flash("Student not found.")
        return redirect(url_for("index"))

    cur.execute("SELECT id, subject, mark FROM marks WHERE student_id=%s", (sid,))
    rows = cur.fetchall()
    cur.close()

    marks = [r[2] for r in rows]
    total = sum(marks) if marks else 0
    avg = total / len(marks) if marks else 0
    g = grade(avg)

    return render_template("report.html", sid=sid, student=student, rows=rows, total=total, avg=round(avg, 2), grade=g)

@app.route("/edit/<sid>", methods=["GET", "POST"])
@require_login
def edit_student(sid):
    """Edit marks: update, add, remove."""
    cur = mysql.connection.cursor()
    if request.method == "POST":
        mark_ids = request.form.getlist("mark_id[]")
        mark_values = request.form.getlist("mark_value[]")
        for mid, mv in zip(mark_ids, mark_values):
            try:
                mv_int = int(mv)
                if mv_int < 0 or mv_int > 100:
                    raise ValueError
            except:
                flash("Marks must be integers between 0 and 100.")
                return redirect(url_for("edit_student", sid=sid))
            cur.execute("UPDATE marks SET mark=%s WHERE id=%s", (mv_int, int(mid)))

        new_subject = request.form.get("new_subject", "").strip()
        new_mark = request.form.get("new_mark", "").strip()
        if new_subject and new_mark != "":
            try:
                nm = int(new_mark)
                if nm < 0 or nm > 100:
                    raise ValueError
                cur.execute("INSERT INTO marks(student_id, subject, mark) VALUES(%s,%s,%s)", (sid, new_subject, nm))
            except:
                flash("New mark must be integer between 0 and 100.")
                return redirect(url_for("edit_student", sid=sid))

        remove_ids = request.form.getlist("remove_id[]")
        for rid in remove_ids:
            cur.execute("DELETE FROM marks WHERE id=%s", (int(rid),))

        mysql.connection.commit()
        cur.close()
        flash("Student marks updated.")
        return redirect(url_for("view_student", sid=sid))

    cur.execute("SELECT id, subject, mark FROM marks WHERE student_id=%s", (sid,))
    rows = cur.fetchall()
    cur.close()
    return render_template("edit_student.html", sid=sid, rows=rows)

@app.route("/delete/<sid>")
@require_login
def delete_student(sid):
    """Delete student and marks."""
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM marks WHERE student_id=%s", (sid,))
    cur.execute("DELETE FROM students WHERE student_id=%s", (sid,))
    mysql.connection.commit()
    cur.close()
    flash("Student deleted.")
    return redirect(url_for("index"))

@app.route("/search", methods=["GET"])
def search():
    """Search students by id or name and show ranking/stats."""
    q = request.args.get("q", "").strip()
    program = request.args.get("program", "All")
    cur = mysql.connection.cursor()
    if q == "":
        if program == "All":
            cur.execute("SELECT student_id, full_name, program FROM students")
        else:
            cur.execute("SELECT student_id, full_name, program FROM students WHERE program=%s", (program,))
    else:
        if program == "All":
            cur.execute("SELECT student_id, full_name, program FROM students WHERE student_id=%s OR full_name LIKE %s", (q, f"%{q}%"))
        else:
            cur.execute("SELECT student_id, full_name, program FROM students WHERE (student_id=%s OR full_name LIKE %s) AND program=%s", (q, f"%{q}%", program))
    students = cur.fetchall()
    cur.close()

    enriched = compute_student_stats(students)
    ranked = sorted(enriched, key=lambda x: x["average"], reverse=True)
    for i, r in enumerate(ranked, start=1):
        r["rank"] = i
    class_avg, highest, lowest = class_statistics(ranked)

    cur = mysql.connection.cursor()
    cur.execute("SELECT DISTINCT program FROM students")
    programs = [p[0] for p in cur.fetchall() if p[0]]
    cur.close()
    programs = ["All"] + programs

    top_performers = [r for r in ranked if r["average"] == highest] if ranked else []

    return render_template("index.html", students=ranked, class_avg=class_avg, highest=highest, lowest=lowest,
                           programs=programs, selected_program=program, top_performers=top_performers)

@app.route("/export")
@require_login
def export_csv():
    """Export students and marks to CSV and return as download."""
    program = request.args.get("program", "All")
    students = fetch_all_students(program_filter=program)
    enriched = compute_student_stats(students)
    ranked = sorted(enriched, key=lambda x: x["average"], reverse=True)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Student ID", "Full Name", "Program", "Total", "Average", "Grade"])
    for i, r in enumerate(ranked, start=1):
        writer.writerow([i, r["student_id"], r["full_name"], r["program"], r["total"], r["average"], r["grade"]])
    output.seek(0)

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=students_export.csv"
    response.headers["Content-Type"] = "text/csv"
    return response

# -------------------------
# Run the app
# -------------------------
if __name__ == "__main__":
    # debug=True for development only
    app.run(debug=True)
