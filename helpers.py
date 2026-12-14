import requests
from flask import redirect, render_template, session, flash
from functools import wraps
from random import randint


def apology(message, code=400):
    def escape(s):
        for old, new in [
            ("-", "--"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s
    return render_template("apology.html", top=code, bottom=escape(message)), code

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

def teacher_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if session.get("user_type") != "teacher":
            flash("Access restricted to teachers only.")
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

from cs50 import SQL
import random


db = SQL("sqlite:///finale.db")

def create_timetable(user_type, username= None, subject=None, section=None):
    slots = ["10", "11", "12", "14", "15", "16"]
    if user_type== "student":
        teachers = db.execute("SELECT * FROM teachers")
        student= db.execute("SELECT * FROM timetables")
        # this above line fetches the timetable of all students. 6 days, 6 slots each day.
        for teacher in teachers:

            info=db.execute("SELECT * FROM teacher_timetables WHERE username = ?", teacher["username"])
            #this above line fetches the timetable of particular teacher. 6 days, 6 slots each day.
            tries= 0
            slotfilled= 0

            while tries <100 and slotfilled < 3:
                x= random.randint(0,5)
                slot= random.choice(slots)
                if info[x][slot] == None and student[x][slot] == None:
                    db.execute(f"UPDATE timetables SET \"{slot}\" = ? WHERE section = ? AND day = ?", teacher["subject"], section, str(x))
                    print("updated randomly")
                    db.execute(f"UPDATE teacher_timetables SET \"{slot}\"  = ? WHERE username = ? AND day = ?", section, teacher["username"], str(x))
                    print("updated randomly")
                    slotfilled += 1
                tries += 1

            y = 0
            # it may happen that it randomly cant find 3 common slots in 100 tries. in such case, a greedy insertion is done.
            while slotfilled < 3 and y< 6:

                for slot in slots:
                    if info[y][slot] == None and student[y][slot] == None:
                        db.execute(f"UPDATE timetables SET \"{slot}\" = ? WHERE section = ? AND day = ?", teacher["subject"], section, str(y))
                        db.execute(f"UPDATE teacher_timetables SET \"{slot}\" = ? WHERE username = ? AND day = ?", section, teacher["username"], str(y))
                        slotfilled += 1
                y += 1
                        #this will fill the slots in a greedy manner, one by one, until all 3 slots are filled. as y value increases, it will fill the slots in the next day.
                        # if this too doesnt fill the slots, then flash an error message.
                if slotfilled>= 3:
                    break


            if slotfilled < 3:
                flash("Could not fill all slots for teacher: " + teacher["username"] + ". Please try again.")
                return redirect("/timetable")

    elif user_type == "teacher":
        row = db.execute("SELECT COUNT(DISTINCT section) as count_section FROM students")
        count = row[0]["count_section"]

        for i in range(count):
            #this means for each section, we will create a timetable.
            tries=0
            slotfilled=0

            teacher = db.execute("SELECT * FROM teacher_timetables WHERE username = ?", username)
            print("updated greedy")
            section = db.execute("SELECT * FROM timetables WHERE section = ?", i)
            print("updated greedy")
            # this above line fetches the timetable of particular teacher. 6 days, 6 slots each day.
            #and the line for section fetches the timetable of particular section. 6 days, 6 slots each day.

            while tries < 100 and slotfilled < 3:
                x = random.randint(0, 5)
                slot= random.choice(slots)

                if teacher[x][slot] == None and section[x][slot] == None:
                    db.execute(f"UPDATE timetables SET \"{slot}\" = ? WHERE section = ? AND day = ?", subject, i, str(x))
                    print("updated randomly")
                    db.execute(f"UPDATE teacher_timetables SET \"{slot}\"  = ? WHERE username = ? AND day = ?", i, username, str(x))
                    print("updated randomly")
                    # this will update the timetable of the section and the teacher with the subject.
                    slotfilled += 1
                tries += 1

            y = 0
            # it may happen that it randomly cant find 3 common slots in 100 tries. in such case, a greedy insertion is done.
            while slotfilled < 3 and y < 6:

                for slot in slots:
                    if teacher[y][slot] == None and section[y][slot] == None:
                        db.execute(f"UPDATE timetables SET \"{slot}\" = ? WHERE section = ? AND day = ?", subject, i, str(y))
                        print("updated greedy")
                        db.execute(f"UPDATE teacher_timetables SET \"{slot}\" = ? WHERE username = ? AND day = ?", i, username, str(y))
                        print("updated greedy")
                        # this will update the timetable of the section and the teacher with the subject.
                        # this will fill the slots in a greedy manner, one by one, until all 3 slots are filled. as y value increases, it will fill the slots in the next day.
                        slotfilled += 1
                if slotfilled >= 3:
                    break
                y += 1
                        # this will fill the slots in a greedy manner, one by one, until all 3 slots are filled. as y value increases, it will fill the slots in the next day.
            if slotfilled < 3:
                flash("Could not fill all slots for section: " + str(i) + ". Please try again.")
                return redirect("/timetable")















