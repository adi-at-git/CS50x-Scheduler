import os
from flask import Flask, flash, jsonify, redirect, render_template, request, session
from cs50 import SQL
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import teacher_required, login_required, create_timetable, apology



app = Flask(__name__)
db = SQL("sqlite:///finale.db")
@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)




@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        name = request.form.get("name")
        usertype = request.form.get("user_type")
        password = request.form.get("password")
        if not username or not name or not usertype or not password:
            return apology("All fields are required")
        if usertype=="teacher":
            subject = request.form.get("subject")
            if not subject:
                return apology("Subject is required for teacher registration")
            if len(db.execute("SELECT * FROM students")) ==  0:
                return apology("No students registered. Please register students first.")
        confirmation = request.form.get("confirmation")


        if password != confirmation:
            return apology("Confirmation does not match password")
        if len(db.execute("SELECT * FROM students WHERE username = ?", username)) > 0:
            return apology("Username is already taken")
        if len(db.execute("SELECT * FROM teachers WHERE username = ?", username)) > 0:
            return apology("Username is already taken")

        hashed_pw= generate_password_hash(password)
        section= len(db.execute("SELECT * FROM students")) // 50  # Calculate section number based on number of students



        if usertype == "teacher":

            db.execute("INSERT INTO teachers (name, username, password,subject) VALUES (?, ?, ?,?)", name, username, hashed_pw, subject)
            days = ['0', '1', '2', '3', '4', '5']
            for day in days:
                db.execute("INSERT INTO teacher_timetables (username, day) VALUES (?, ?)", username, day)


            create_timetable("teacher", username= username , subject=subject)

        elif usertype == "student":
            db.execute("INSERT INTO students (name, username, password,section) VALUES (?, ?, ?, ?)", name, username, hashed_pw, section)


            # if number of students is a multiple of 50, a new section is created. thus a unique timetable is created for each section.
            student_count = len(db.execute("SELECT * FROM students"))
            print("student count is", student_count)
            if student_count % 50 == 1:
                print("is this condition running")

                days = ['0', '1', '2', '3', '4', '5']
                for day in days:
                    print("atleast this runs")
                    db.execute("INSERT INTO timetables (section, day) VALUES (?, ?)", section, day)


                create_timetable("student", section=section)


        return render_template("login.html")

    return render_template("register.html")



@app.route("/", methods=["GET"])
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        rows = db.execute("SELECT * FROM teachers WHERE username = ?;", request.form.get("username"))
        rows2 = db.execute("SELECT * FROM students WHERE username = ?;", request.form.get("username"))

        if not(rows or rows2):
            return apology("invalid username. Recheck spelling or register to get started.", 403)

        password = request.form.get("password")

        if rows:
            if not check_password_hash(rows[0]["password"], password):
                return apology("incorrect password", 403)
            session["user_id"] = rows[0]["username"]
            session["user_type"] = "teacher"

        elif rows2:
            if not check_password_hash(rows2[0]["password"], password):
                return apology("incorrect password", 403)
            session["user_id"] = rows2[0]["username"]
            session["user_type"] = "student"

        return redirect("/timetable")
    return render_template("login.html")

@app.route("/timetable")
@login_required
def timetable():
    if session["user_type"] == "teacher":

        timetable = db.execute("SELECT * FROM teacher_timetables WHERE username = (select username from teachers where username=?) ", session["user_id"])
        if not timetable:
            return apology("No timetable found for this teacher")
        return render_template("timetablet.html", timetable= timetable)

    elif session["user_type"] == "student":
        timetable = db.execute("SELECT * FROM timetables WHERE section= (select section from students where username=?)", session["user_id"])
        if not timetable:
            return apology("No timetable found for this student")
        return render_template("timetable.html", timetable=timetable)





@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")
