# ============================================================================
#  SmartCampus - Student Attendance & Academic Performance Management System
#  PES University - UE26CS151A Internal Hackathon - Problem Statement 1
#
#  How to run : open this file in Python IDLE and press F5.
#  Libraries  : only csv, json and os (all built into Python).
#
#  Data files (created automatically inside the data/ folder):
#     data/students.csv    -> student_id, name, department, year, contact
#     data/attendance.json -> list of {"student_id", "date", "status"}
#     data/marks.csv       -> student_id, subject, marks
#     data/report.txt      -> summary report
#
#  File layout:
#     HELPER FUNCTIONS  - input checking and small calculations
#     SECTION A         - Student Management
#     SECTION B         - Attendance Management
#     SECTION C         - Academic Analytics (+ adding marks)
#     SECTION D         - Reports and Data Management
#     MAIN MENU         - menus that call everything above
# ============================================================================

import csv
import json
import os

# ----- Settings ---------------------------------------------------------------
PASS_MARK = 40              # marks below this = failed in that subject
MIN_ATTENDANCE = 75         # attendance % below this = low attendance
LOW_PERFORMANCE = 50        # average marks below this = low performance

# The data folder is placed next to this .py file
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")
STUDENTS_FILE = os.path.join(DATA_FOLDER, "students.csv")
ATTENDANCE_FILE = os.path.join(DATA_FOLDER, "attendance.json")
MARKS_FILE = os.path.join(DATA_FOLDER, "marks.csv")
REPORT_FILE = os.path.join(DATA_FOLDER, "report.txt")

STUDENT_COLUMNS = ["student_id", "name", "department", "year", "contact"]
MARKS_COLUMNS = ["student_id", "subject", "marks"]

# ----- All data is kept in these three lists while the program runs ---------
students = []      # each item: {"student_id": "S001", "name": ..., ...}
attendance = []    # each item: {"student_id": "S001", "date": ..., "status": ...}
marks = []         # each item: {"student_id": "S001", "subject": ..., "marks": 85}


# ============================================================================
# === HELPER FUNCTIONS ===
# ============================================================================

def get_text(prompt):
    # Keep asking until the user types something (not empty)
    while True:
        value = input(prompt).strip()
        if value != "":
            return value
        print("  ! This cannot be empty. Please try again.")


def get_whole_number(prompt, smallest, largest):
    # Keep asking until the user types a whole number between smallest and largest
    while True:
        value = input(prompt).strip()
        if value.isdigit() and smallest <= int(value) <= largest:
            return int(value)
        print("  ! Please enter a whole number from", smallest, "to", largest)


def get_contact(prompt):
    # A contact number must be exactly 10 digits
    while True:
        value = input(prompt).strip()
        if value.isdigit() and len(value) == 10:
            return value
        print("  ! Contact number must be exactly 10 digits.")


def is_valid_date(text):
    # Check that text is a real date in the format YYYY-MM-DD, e.g. 2026-12-23
    parts = text.split("-")
    if len(parts) != 3:
        return False
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return False
    if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
        return False

    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    if month < 1 or month > 12:
        return False

    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    max_day = days_in_month[month - 1]
    # February has 29 days in a leap year
    is_leap = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
    if month == 2 and is_leap:
        max_day = 29
    return 1 <= day <= max_day


def get_date(prompt):
    # Keep asking until the user types a valid date
    while True:
        value = input(prompt + " (YYYY-MM-DD): ").strip()
        if is_valid_date(value):
            return value
        print("  ! Invalid date. Example of a valid date: 2026-12-23")


def get_status(prompt):
    # Accept present/absent in any case, or just P / A
    while True:
        value = input(prompt + " (P = Present, A = Absent): ").strip().lower()
        if value == "p" or value == "present":
            return "Present"
        if value == "a" or value == "absent":
            return "Absent"
        print("  ! Please type P or A.")


def ask_yes_no(prompt):
    # Return True for yes, False for no
    while True:
        value = input(prompt + " (y/n): ").strip().lower()
        if value == "y" or value == "yes":
            return True
        if value == "n" or value == "no":
            return False
        print("  ! Please type y or n.")


def print_heading(title):
    print()
    print("=" * 70)
    print("  " + title)
    print("=" * 70)


def find_student(student_id):
    # Return the student dictionary with this ID, or None if not found
    student_id = student_id.strip().upper()
    for student in students:
        if student["student_id"] == student_id:
            return student
    return None


def get_student_name(student_id):
    # Return the name of a student, or "(unknown)" if the ID is not found
    student = find_student(student_id)
    if student is None:
        return "(unknown)"
    return student["name"]


def get_attendance_percentage(student_id):
    # Present days / total days * 100. Returns None if no attendance yet
    total_days = 0
    present_days = 0
    for record in attendance:
        if record["student_id"] == student_id:
            total_days = total_days + 1
            if record["status"] == "Present":
                present_days = present_days + 1
    if total_days == 0:
        return None          # avoids dividing by zero
    return present_days / total_days * 100


def get_average_marks(student_id):
    # Average of all subject marks of one student. Returns None if no marks yet
    total = 0
    count = 0
    for record in marks:
        if record["student_id"] == student_id:
            total = total + record["marks"]
            count = count + 1
    if count == 0:
        return None          # avoids dividing by zero
    return total / count


def show_percent(value):
    # Show a percentage like 82.5%, or "No data" when there is nothing yet
    if value is None:
        return "No data"
    return str(round(value, 1)) + "%"


def show_marks(value):
    if value is None:
        return "No marks"
    return str(round(value, 2))


# ============================================================================
# === SECTION A === Student Management
# ============================================================================

def print_student_table(student_list):
    # Print a list of students as a neat table
    print(f"{'ID':<8}{'Name':<22}{'Dept':<8}{'Year':<6}{'Contact':<12}")
    print("-" * 56)
    for s in student_list:
        print(f"{s['student_id']:<8}{s['name']:<22}{s['department']:<8}"
              f"{s['year']:<6}{s['contact']:<12}")


# A1. Add a new student
def add_student():
    print_heading("Add New Student")
    student_id = get_text("Student ID (e.g. S007): ").upper()
    if find_student(student_id) is not None:
        print("  ! Student ID", student_id, "already exists. Use a different ID.")
        return

    student = {
        "student_id": student_id,
        "name": get_text("Name: ").title(),
        "department": get_text("Department (e.g. CSE, AIML, ECE): ").upper(),
        "year": get_whole_number("Year (1-4): ", 1, 4),
        "contact": get_contact("Contact Number (10 digits): "),
    }
    students.append(student)
    save_students()
    print("  Student", student_id, "added successfully.")


# A2. Display all students
def display_all_students():
    print_heading("All Registered Students")
    if len(students) == 0:
        print("  No students registered yet.")
        return
    print_student_table(students)
    print("\n  Total students:", len(students))


# A3. Search by ID or name (case-insensitive, part of the name is enough)
def search_student():
    print_heading("Search Student")
    word = get_text("Enter Student ID or Name: ").lower()

    results = []
    for s in students:
        if s["student_id"].lower() == word or word in s["name"].lower():
            results.append(s)

    if len(results) == 0:
        print("  No matching student found.")
    else:
        print_student_table(results)
        print("\n ", len(results), "student(s) found.")


# A4. Update student details (press Enter to keep the old value)
def update_student():
    print_heading("Update Student")
    student = find_student(get_text("Student ID to update: "))
    if student is None:
        print("  ! Student not found.")
        return

    print("  Press Enter to keep the current value shown in [brackets].")

    new_name = input("Name [" + student["name"] + "]: ").strip()
    if new_name != "":
        student["name"] = new_name.title()

    new_dept = input("Department [" + student["department"] + "]: ").strip()
    if new_dept != "":
        student["department"] = new_dept.upper()

    while True:
        new_year = input("Year (1-4) [" + str(student["year"]) + "]: ").strip()
        if new_year == "":
            break
        if new_year.isdigit() and 1 <= int(new_year) <= 4:
            student["year"] = int(new_year)
            break
        print("  ! Year must be a whole number from 1 to 4.")

    while True:
        new_contact = input("Contact [" + student["contact"] + "]: ").strip()
        if new_contact == "":
            break
        if new_contact.isdigit() and len(new_contact) == 10:
            student["contact"] = new_contact
            break
        print("  ! Contact number must be exactly 10 digits.")

    save_students()
    print("  Student", student["student_id"], "updated successfully.")


# A5. Delete a student (also removes their attendance and marks)
def delete_student():
    print_heading("Delete Student")
    student = find_student(get_text("Student ID to delete: "))
    if student is None:
        print("  ! Student not found.")
        return

    print("  Student:", student["student_id"], "-", student["name"])
    print("  Their attendance records and marks will also be deleted.")
    if not ask_yes_no("  Are you sure?"):
        print("  Delete cancelled.")
        return

    student_id = student["student_id"]
    students.remove(student)

    # Keep only the attendance records of OTHER students
    kept_attendance = []
    for record in attendance:
        if record["student_id"] != student_id:
            kept_attendance.append(record)
    attendance.clear()
    attendance.extend(kept_attendance)

    # Keep only the marks of OTHER students
    kept_marks = []
    for record in marks:
        if record["student_id"] != student_id:
            kept_marks.append(record)
    marks.clear()
    marks.extend(kept_marks)

    save_all_data()
    print("  Student", student_id, "deleted.")


# A6. Department-wise student details
def display_department_wise():
    print_heading("Department-wise Student Details")
    if len(students) == 0:
        print("  No students registered yet.")
        return

    # Make a list of departments without repeats
    departments = []
    for s in students:
        if s["department"] not in departments:
            departments.append(s["department"])
    departments.sort()

    for dept in departments:
        dept_students = []
        for s in students:
            if s["department"] == dept:
                dept_students.append(s)
        print("\n  Department:", dept, "-", len(dept_students), "student(s)")
        print_student_table(dept_students)


# ============================================================================
# === SECTION B === Attendance Management
# ============================================================================

def attendance_already_marked(student_id, date):
    # B6. True if this student already has attendance on this date
    for record in attendance:
        if record["student_id"] == student_id and record["date"] == date:
            return True
    return False


# B1 + B2. Record attendance for one student
def record_attendance():
    print_heading("Record Attendance (one student)")
    student = find_student(get_text("Student ID: "))
    if student is None:
        print("  ! Student not found. Check the ID in 'Display all students'.")
        return

    date = get_date("Date")
    if attendance_already_marked(student["student_id"], date):
        print("  ! Attendance for", student["name"], "on", date, "is already recorded.")
        return

    status = get_status("Status")
    attendance.append({"student_id": student["student_id"],
                       "date": date, "status": status})
    save_attendance()
    print("  Marked", student["name"], "as", status, "on", date)


# B1 + B2. Record attendance for the whole class on one date
def record_class_attendance():
    print_heading("Record Attendance (whole class)")
    if len(students) == 0:
        print("  No students registered yet.")
        return

    date = get_date("Date")
    count = 0
    for student in students:
        if attendance_already_marked(student["student_id"], date):
            print("  ", student["student_id"], student["name"], "- already marked, skipped")
        else:
            status = get_status("  " + student["student_id"] + " " + student["name"])
            attendance.append({"student_id": student["student_id"],
                               "date": date, "status": status})
            count = count + 1
    save_attendance()
    print("  Attendance saved for", count, "student(s) on", date)


# B3. Attendance percentage for each student
def display_attendance_percentage():
    print_heading("Attendance Percentage of Each Student")
    if len(students) == 0:
        print("  No students registered yet.")
        return

    print(f"{'ID':<8}{'Name':<22}{'Present':<9}{'Total':<7}{'Attendance':<12}")
    print("-" * 58)
    for s in students:
        present = 0
        total = 0
        for record in attendance:
            if record["student_id"] == s["student_id"]:
                total = total + 1
                if record["status"] == "Present":
                    present = present + 1
        percent = get_attendance_percentage(s["student_id"])
        print(f"{s['student_id']:<8}{s['name']:<22}{present:<9}{total:<7}"
              f"{show_percent(percent):<12}")


def get_low_attendance_students():
    # Return a list of [student, percentage] for students below 75%
    result = []
    for s in students:
        percent = get_attendance_percentage(s["student_id"])
        if percent is not None and percent < MIN_ATTENDANCE:
            result.append([s, percent])
    return result


# B4. Students with attendance below 75%
def display_low_attendance():
    print_heading("Students with Attendance Below " + str(MIN_ATTENDANCE) + "%")
    low_list = get_low_attendance_students()
    if len(low_list) == 0:
        print("  No students below", str(MIN_ATTENDANCE) + "%. Great!")
        return

    print(f"{'ID':<8}{'Name':<22}{'Dept':<8}{'Attendance':<12}")
    print("-" * 50)
    for item in low_list:
        s = item[0]
        print(f"{s['student_id']:<8}{s['name']:<22}{s['department']:<8}"
              f"{show_percent(item[1]):<12}")


# B5. Attendance history of one student
def display_attendance_history():
    print_heading("Student-wise Attendance History")
    student = find_student(get_text("Student ID: "))
    if student is None:
        print("  ! Student not found.")
        return

    history = []
    for record in attendance:
        if record["student_id"] == student["student_id"]:
            history.append(record)

    print("  Student:", student["student_id"], "-", student["name"])
    if len(history) == 0:
        print("  No attendance recorded yet.")
        return

    # Show the oldest date first (YYYY-MM-DD text sorts correctly by date)
    dates = []
    for record in history:
        dates.append(record["date"])
    dates.sort()

    print(f"\n  {'Date':<14}{'Status':<10}")
    print("  " + "-" * 22)
    for date in dates:
        for record in history:
            if record["date"] == date:
                print(f"  {date:<14}{record['status']:<10}")

    percent = get_attendance_percentage(student["student_id"])
    print("\n  Overall attendance:", show_percent(percent))


# ============================================================================
# === SECTION C === Academic Analytics
# ============================================================================

# Helper: add or update the marks of one student in one subject
def add_marks():
    print_heading("Add / Update Marks")
    student = find_student(get_text("Student ID: "))
    if student is None:
        print("  ! Student not found.")
        return

    subject = get_text("Subject (e.g. Mathematics): ").title()
    score = get_whole_number("Marks (0-100): ", 0, 100)

    # If marks for this subject already exist, update them instead of adding again
    for record in marks:
        if record["student_id"] == student["student_id"] and record["subject"] == subject:
            print("  Old marks for", subject, "were", record["marks"])
            record["marks"] = score
            save_marks()
            print("  Marks updated to", score)
            return

    marks.append({"student_id": student["student_id"],
                  "subject": subject, "marks": score})
    save_marks()
    print("  Marks added:", student["name"], "-", subject, "-", score)


def display_all_marks():
    print_heading("All Marks")
    if len(marks) == 0:
        print("  No marks entered yet.")
        return
    print(f"{'ID':<8}{'Name':<22}{'Subject':<22}{'Marks':<6}")
    print("-" * 58)
    for record in marks:
        name = get_student_name(record["student_id"])
        print(f"{record['student_id']:<8}{name:<22}{record['subject']:<22}"
              f"{record['marks']:<6}")


def get_top_students(how_many):
    # Return the best students as a list of [student, average], highest first.
    # Simple method: pick the highest average, remove it, repeat.
    remaining = []
    for s in students:
        average = get_average_marks(s["student_id"])
        if average is not None:
            remaining.append([s, average])

    top = []
    while len(remaining) > 0 and len(top) < how_many:
        best = remaining[0]
        for item in remaining:
            if item[1] > best[1]:
                best = item
        top.append(best)
        remaining.remove(best)
    return top


# C1. Top 3 students by average marks
def display_top_3():
    print_heading("Top 3 Students (by average marks)")
    top = get_top_students(3)
    if len(top) == 0:
        print("  No marks entered yet.")
        return

    print(f"{'Rank':<6}{'ID':<8}{'Name':<22}{'Dept':<8}{'Average':<8}")
    print("-" * 52)
    rank = 1
    for item in top:
        s = item[0]
        print(f"{rank:<6}{s['student_id']:<8}{s['name']:<22}{s['department']:<8}"
              f"{show_marks(item[1]):<8}")
        rank = rank + 1


def get_class_average():
    # Average of every mark entered. Returns None if there are no marks
    if len(marks) == 0:
        return None
    total = 0
    for record in marks:
        total = total + record["marks"]
    return total / len(marks)


# C2. Class average
def display_class_average():
    print_heading("Class Average")
    average = get_class_average()
    if average is None:
        print("  No marks entered yet.")
        return
    print("  Number of mark entries :", len(marks))
    print("  Class average          :", show_marks(average), "out of 100")


# C3. Students who failed in a subject (marks below 40)
def display_failed_students():
    print_heading("Students Who Failed (marks below " + str(PASS_MARK) + ")")
    found = False
    for record in marks:
        if record["marks"] < PASS_MARK:
            if not found:
                print(f"{'ID':<8}{'Name':<22}{'Subject':<22}{'Marks':<6}")
                print("-" * 58)
                found = True
            name = get_student_name(record["student_id"])
            print(f"{record['student_id']:<8}{name:<22}{record['subject']:<22}"
                  f"{record['marks']:<6}")
    if not found:
        print("  No student has failed any subject.")


# C4. Subject-wise performance
def display_subject_wise():
    print_heading("Subject-wise Performance")
    if len(marks) == 0:
        print("  No marks entered yet.")
        return

    subjects = []
    for record in marks:
        if record["subject"] not in subjects:
            subjects.append(record["subject"])
    subjects.sort()

    print(f"{'Subject':<22}{'Students':<10}{'Average':<9}{'Highest':<9}"
          f"{'Lowest':<8}{'Failed':<7}")
    print("-" * 65)
    for subject in subjects:
        total = 0
        count = 0
        highest = 0
        lowest = 100
        failed = 0
        for record in marks:
            if record["subject"] == subject:
                score = record["marks"]
                total = total + score
                count = count + 1
                if score > highest:
                    highest = score
                if score < lowest:
                    lowest = score
                if score < PASS_MARK:
                    failed = failed + 1
        average = total / count
        print(f"{subject:<22}{count:<10}{show_marks(average):<9}{highest:<9}"
              f"{lowest:<8}{failed:<7}")


# C5. Low attendance (< 75%) AND low performance (< 50 average)
def display_at_risk_students():
    print_heading("Low Attendance AND Low Performance")
    print("  (attendance below", str(MIN_ATTENDANCE) + "% and average marks below",
          str(LOW_PERFORMANCE) + ")\n")
    found = False
    for s in students:
        percent = get_attendance_percentage(s["student_id"])
        average = get_average_marks(s["student_id"])
        if percent is not None and average is not None:
            if percent < MIN_ATTENDANCE and average < LOW_PERFORMANCE:
                if not found:
                    print(f"{'ID':<8}{'Name':<22}{'Dept':<8}{'Attendance':<12}"
                          f"{'Average':<8}")
                    print("-" * 58)
                    found = True
                print(f"{s['student_id']:<8}{s['name']:<22}{s['department']:<8}"
                      f"{show_percent(percent):<12}{show_marks(average):<8}")
    if not found:
        print("  No student is in both groups.")


def get_department_summary():
    # Return a list of [department, student count, average marks, average attendance]
    departments = []
    for s in students:
        if s["department"] not in departments:
            departments.append(s["department"])
    departments.sort()

    summary = []
    for dept in departments:
        student_count = 0
        marks_total = 0
        marks_count = 0
        attendance_total = 0
        attendance_count = 0
        for s in students:
            if s["department"] == dept:
                student_count = student_count + 1
                average = get_average_marks(s["student_id"])
                if average is not None:
                    marks_total = marks_total + average
                    marks_count = marks_count + 1
                percent = get_attendance_percentage(s["student_id"])
                if percent is not None:
                    attendance_total = attendance_total + percent
                    attendance_count = attendance_count + 1

        dept_marks = None
        if marks_count > 0:
            dept_marks = marks_total / marks_count
        dept_attendance = None
        if attendance_count > 0:
            dept_attendance = attendance_total / attendance_count
        summary.append([dept, student_count, dept_marks, dept_attendance])
    return summary


# C6. Department-wise performance summary
def display_department_summary():
    print_heading("Department-wise Performance Summary")
    if len(students) == 0:
        print("  No students registered yet.")
        return

    print(f"{'Department':<12}{'Students':<10}{'Avg Marks':<11}{'Avg Attendance':<15}")
    print("-" * 48)
    for row in get_department_summary():
        print(f"{row[0]:<12}{row[1]:<10}{show_marks(row[2]):<11}"
              f"{show_percent(row[3]):<15}")


# ============================================================================
# === SECTION D === Reports and Data Management
# ============================================================================

def create_data_files():
    # Create the data folder and empty files if they do not exist yet
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
    if not os.path.exists(STUDENTS_FILE):
        save_students()
    if not os.path.exists(ATTENDANCE_FILE):
        save_attendance()
    if not os.path.exists(MARKS_FILE):
        save_marks()


# D1. Save students to CSV
def save_students():
    with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_COLUMNS)
        writer.writeheader()
        for student in students:
            writer.writerow(student)


# D2. Save attendance to JSON
def save_attendance():
    with open(ATTENDANCE_FILE, "w", encoding="utf-8") as file:
        json.dump(attendance, file, indent=4)


# D3. Save marks to CSV
def save_marks():
    with open(MARKS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=MARKS_COLUMNS)
        writer.writeheader()
        for record in marks:
            writer.writerow(record)


def save_all_data():
    save_students()
    save_attendance()
    save_marks()


def load_students():
    students.clear()
    if not os.path.exists(STUDENTS_FILE):
        return
    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                students.append({
                    "student_id": row["student_id"].strip().upper(),
                    "name": row["name"].strip(),
                    "department": row["department"].strip().upper(),
                    "year": int(row["year"]),
                    "contact": row["contact"].strip(),
                })
            except (KeyError, ValueError, AttributeError, TypeError):
                print("  ! Skipped a broken row in students.csv:", row)


def load_attendance():
    attendance.clear()
    if not os.path.exists(ATTENDANCE_FILE):
        return
    with open(ATTENDANCE_FILE, "r", encoding="utf-8") as file:
        text = file.read().strip()
    if text == "":
        return            # empty file -> no attendance yet
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("  ! attendance.json is damaged. Starting with no attendance.")
        return
    if not isinstance(data, list):
        print("  ! attendance.json has the wrong format. Starting with no attendance.")
        return

    for record in data:
        try:
            status = str(record["status"]).strip().title()   # "present" -> "Present"
            if status != "Present" and status != "Absent":
                raise ValueError
            attendance.append({
                "student_id": str(record["student_id"]).strip().upper(),
                "date": str(record["date"]).strip(),
                "status": status,
            })
        except (KeyError, ValueError, TypeError):
            print("  ! Skipped a broken record in attendance.json:", record)


def load_marks():
    marks.clear()
    if not os.path.exists(MARKS_FILE):
        return
    with open(MARKS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                marks.append({
                    "student_id": row["student_id"].strip().upper(),
                    "subject": row["subject"].strip().title(),
                    "marks": int(row["marks"]),
                })
            except (KeyError, ValueError, AttributeError, TypeError):
                print("  ! Skipped a broken row in marks.csv:", row)


# D4. Load all saved records (runs automatically when the program starts)
def load_all_data():
    create_data_files()
    load_students()
    load_attendance()
    load_marks()


def get_average_attendance():
    # Average of the attendance % of every student who has attendance records
    total = 0
    count = 0
    for s in students:
        percent = get_attendance_percentage(s["student_id"])
        if percent is not None:
            total = total + percent
            count = count + 1
    if count == 0:
        return None
    return total / count


# D5. Generate the text report and save it to data/report.txt
def generate_report():
    print_heading("Generate Text Report")
    lines = []
    lines.append("=" * 60)
    lines.append("   SmartCampus - Student Attendance & Performance Report")
    lines.append("=" * 60)
    lines.append("")
    lines.append("Total students            : " + str(len(students)))
    lines.append("Average attendance        : " + show_percent(get_average_attendance()))
    lines.append("Class average marks       : " + show_marks(get_class_average()))
    lines.append("")

    lines.append("TOP 3 PERFORMERS (by average marks)")
    lines.append("-" * 60)
    top = get_top_students(3)
    if len(top) == 0:
        lines.append("No marks entered yet.")
    rank = 1
    for item in top:
        s = item[0]
        lines.append(f"{rank}. {s['student_id']}  {s['name']:<22}{s['department']:<7}"
                     f"Average: {show_marks(item[1])}")
        rank = rank + 1
    lines.append("")

    lines.append("STUDENTS BELOW " + str(MIN_ATTENDANCE) + "% ATTENDANCE")
    lines.append("-" * 60)
    low_list = get_low_attendance_students()
    if len(low_list) == 0:
        lines.append("None. All students meet the attendance requirement.")
    for item in low_list:
        s = item[0]
        lines.append(f"- {s['student_id']}  {s['name']:<22}{s['department']:<7}"
                     f"Attendance: {show_percent(item[1])}")
    lines.append("")

    lines.append("DEPARTMENT-WISE SUMMARY")
    lines.append("-" * 60)
    for row in get_department_summary():
        lines.append(f"{row[0]:<8} Students: {row[1]:<4} Avg marks: {show_marks(row[2]):<10}"
                     f"Avg attendance: {show_percent(row[3])}")
    lines.append("")
    lines.append("=" * 60)

    report_text = "\n".join(lines) + "\n"
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write(report_text)

    print(report_text)
    print("  Report saved to:", REPORT_FILE)


# ============================================================================
# === MAIN MENU ===
# ============================================================================

def student_menu():
    while True:
        print_heading("A. Student Management")
        print("  1. Add new student")
        print("  2. Display all students")
        print("  3. Search student (by ID or name)")
        print("  4. Update student details")
        print("  5. Delete student")
        print("  6. Department-wise student details")
        print("  0. Back to main menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            display_all_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            display_department_wise()
        elif choice == "0":
            return
        else:
            print("  ! Invalid choice. Please enter a number from the menu.")


def attendance_menu():
    while True:
        print_heading("B. Attendance Management")
        print("  1. Record attendance for one student")
        print("  2. Record attendance for the whole class")
        print("  3. Attendance percentage of each student")
        print("  4. Students with attendance below 75%")
        print("  5. Student-wise attendance history")
        print("  0. Back to main menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            record_attendance()
        elif choice == "2":
            record_class_attendance()
        elif choice == "3":
            display_attendance_percentage()
        elif choice == "4":
            display_low_attendance()
        elif choice == "5":
            display_attendance_history()
        elif choice == "0":
            return
        else:
            print("  ! Invalid choice. Please enter a number from the menu.")


def analytics_menu():
    while True:
        print_heading("C. Academic Analytics")
        print("  1. Add / update marks")
        print("  2. Display all marks")
        print("  3. Top 3 students")
        print("  4. Class average")
        print("  5. Students who failed in subjects")
        print("  6. Subject-wise performance")
        print("  7. Low attendance AND low performance")
        print("  8. Department-wise performance summary")
        print("  0. Back to main menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_marks()
        elif choice == "2":
            display_all_marks()
        elif choice == "3":
            display_top_3()
        elif choice == "4":
            display_class_average()
        elif choice == "5":
            display_failed_students()
        elif choice == "6":
            display_subject_wise()
        elif choice == "7":
            display_at_risk_students()
        elif choice == "8":
            display_department_summary()
        elif choice == "0":
            return
        else:
            print("  ! Invalid choice. Please enter a number from the menu.")


def reports_menu():
    while True:
        print_heading("D. Reports and Data Management")
        print("  1. Save student details (students.csv)")
        print("  2. Save attendance records (attendance.json)")
        print("  3. Save examination results (marks.csv)")
        print("  4. Reload all saved records from files")
        print("  5. Generate text report (report.txt)")
        print("  0. Back to main menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            save_students()
            print("  Saved", len(students), "student(s) to", STUDENTS_FILE)
        elif choice == "2":
            save_attendance()
            print("  Saved", len(attendance), "attendance record(s) to", ATTENDANCE_FILE)
        elif choice == "3":
            save_marks()
            print("  Saved", len(marks), "mark record(s) to", MARKS_FILE)
        elif choice == "4":
            load_all_data()
            print("  Loaded", len(students), "students,", len(attendance),
                  "attendance records and", len(marks), "marks.")
        elif choice == "5":
            generate_report()
        elif choice == "0":
            return
        else:
            print("  ! Invalid choice. Please enter a number from the menu.")


def main():
    load_all_data()
    print_heading("Welcome to SmartCampus")
    print("  Loaded", len(students), "students,", len(attendance),
          "attendance records and", len(marks), "marks from saved files.")

    while True:
        print_heading("MAIN MENU")
        print("  1. Student Management")
        print("  2. Attendance Management")
        print("  3. Academic Analytics")
        print("  4. Reports and Data Management")
        print("  0. Save and Exit")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            student_menu()
        elif choice == "2":
            attendance_menu()
        elif choice == "3":
            analytics_menu()
        elif choice == "4":
            reports_menu()
        elif choice == "0":
            save_all_data()
            print("  All data saved. Goodbye!")
            break
        else:
            print("  ! Invalid choice. Please enter a number from the menu.")


# Start the program only when this file is run directly (F5 in IDLE)
if __name__ == "__main__":
    main()
