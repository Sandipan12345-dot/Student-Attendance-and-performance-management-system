# ============================================================================
#  seed_data.py - Fill SmartCampus with demo data for the judges
#
#  How to run : open this file in Python IDLE and press F5,
#               then open smartcampus.py and press F5.
#  WARNING    : this replaces everything currently saved in the data/ folder.
#
#  The demo data is chosen so that every feature shows something useful:
#    * 6 students across CSE, AIML and ECE
#    * 2 students below 75% attendance       -> S003 (60%), S005 (70%)
#    * 2 students failing a subject (< 40)   -> S003 Mathematics, S005 Physics
#    * 1 student with low attendance AND low marks (average below 50) -> S003
# ============================================================================

import smartcampus

# Student ID, Name, Department, Year, Contact
DEMO_STUDENTS = [
    ["S001", "Aarav Sharma",  "CSE",  1, "9876500001"],
    ["S002", "Diya Nair",     "CSE",  1, "9876500002"],
    ["S003", "Rohan Gupta",   "AIML", 1, "9876500003"],
    ["S004", "Ananya Iyer",   "AIML", 1, "9876500004"],
    ["S005", "Karthik Reddy", "ECE",  1, "9876500005"],
    ["S006", "Meera Joshi",   "ECE",  1, "9876500006"],
]

# 10 class days
CLASS_DATES = [
    "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11",
    "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18",
]

# Dates on which each student was ABSENT (all other days are Present)
ABSENT_DATES = {
    "S001": [],                                                      # 100%
    "S002": ["2026-12-10"],                                          # 90%
    "S003": ["2026-12-08", "2026-12-09", "2026-12-14", "2026-12-17"],  # 60%
    "S004": [],                                                      # 100%
    "S005": ["2026-12-07", "2026-12-11", "2026-12-16"],              # 70%
    "S006": ["2026-12-09", "2026-12-15"],                            # 80%
}

SUBJECTS = ["Mathematics", "Physics", "Python Programming", "English"]

# Marks in the same order as SUBJECTS
DEMO_MARKS = {
    "S001": [88, 82, 95, 78],
    "S002": [72, 65, 80, 70],
    "S003": [35, 42, 48, 55],   # fails Mathematics, average 45
    "S004": [91, 87, 93, 85],
    "S005": [58, 38, 62, 70],   # fails Physics
    "S006": [66, 74, 59, 81],
}


def build_demo_data():
    # Fill the three lists inside smartcampus with the demo data
    smartcampus.students.clear()
    smartcampus.attendance.clear()
    smartcampus.marks.clear()

    for row in DEMO_STUDENTS:
        smartcampus.students.append({
            "student_id": row[0],
            "name": row[1],
            "department": row[2],
            "year": row[3],
            "contact": row[4],
        })

    for date in CLASS_DATES:
        for row in DEMO_STUDENTS:
            student_id = row[0]
            if date in ABSENT_DATES[student_id]:
                status = "Absent"
            else:
                status = "Present"
            smartcampus.attendance.append({
                "student_id": student_id, "date": date, "status": status})

    for row in DEMO_STUDENTS:
        student_id = row[0]
        scores = DEMO_MARKS[student_id]
        for i in range(len(SUBJECTS)):
            smartcampus.marks.append({
                "student_id": student_id,
                "subject": SUBJECTS[i],
                "marks": scores[i],
            })


def main():
    smartcampus.load_all_data()
    if len(smartcampus.students) > 0:
        if not smartcampus.ask_yes_no("Saved data already exists. Replace it with demo data?"):
            print("Cancelled. Your data was not changed.")
            return

    build_demo_data()
    smartcampus.save_all_data()
    print("Demo data saved:")
    print(" ", len(smartcampus.students), "students")
    print(" ", len(smartcampus.attendance), "attendance records")
    print(" ", len(smartcampus.marks), "marks")
    print("Now run smartcampus.py")


if __name__ == "__main__":
    main()
