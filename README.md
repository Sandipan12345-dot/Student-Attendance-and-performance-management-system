# SmartCampus – Student Attendance & Academic Performance Management System

PES University · UE26CS151A Internal Hackathon · Problem Statement 1

A menu-driven Python program that manages student records, daily attendance and
exam marks. It also shows academic analytics and generates a text report.

- Runs directly in **Python IDLE**: open the file and press **F5**.
- Uses only `csv`, `json` and `os`, so there's nothing to install.
- Simple code: functions, loops, `if/elif/else`, lists and dictionaries. No classes or lambda.

## How to run

1. *(Optional)* Open `seed_data.py` in IDLE and press **F5** to load demo data.
2. Open `smartcampus.py` in IDLE and press **F5**.

Or from a terminal: `python seed_data.py` then `python smartcampus.py`.

## Files

```
smartcampus.py        # The whole app, split into SECTION A / B / C / D blocks
seed_data.py          # Loads 6 demo students with attendance and marks
data/
├── students.csv      # student_id, name, department, year, contact
├── attendance.json   # [{"student_id", "date", "status"}]
├── marks.csv         # student_id, subject, marks
└── report.txt        # Generated summary report
```

If the `data/` folder or any of its files is missing, it's created automatically.

## Rules used

| Rule | Value |
|---|---|
| Pass mark | 40 out of 100 |
| Low attendance | below 75% |
| Low performance | average marks below 50 |
| Attendance % | present days ÷ total days × 100 |
| Class average | average of all marks entered |

## Where each requirement is in the app

| Requirement | Menu | Function |
|---|---|---|
| A1 Add student (no duplicate IDs) | 1 → 1 | `add_student` |
| A2 Display all students | 1 → 2 | `display_all_students` |
| A3 Search by ID or name | 1 → 3 | `search_student` |
| A4 Update student | 1 → 4 | `update_student` |
| A5 Delete student (with confirmation) | 1 → 5 | `delete_student` |
| A6 Department-wise details | 1 → 6 | `display_department_wise` |
| B1, B2 Record attendance (Present / Absent) | 2 → 1 (one student), 2 → 2 (whole class) | `record_attendance`, `record_class_attendance` |
| B3 Attendance % per student | 2 → 3 | `display_attendance_percentage` |
| B4 Attendance below 75% | 2 → 4 | `display_low_attendance` |
| B5 Attendance history | 2 → 5 | `display_attendance_history` |
| B6 No duplicate attendance on the same date | automatic in 2 → 1 and 2 → 2 | `attendance_already_marked` |
| Add / update marks | 3 → 1 | `add_marks` |
| C1 Top 3 students | 3 → 3 | `display_top_3` |
| C2 Class average | 3 → 4 | `display_class_average` |
| C3 Failed students (marks below 40) | 3 → 5 | `display_failed_students` |
| C4 Subject-wise performance | 3 → 6 | `display_subject_wise` |
| C5 Low attendance AND low performance | 3 → 7 | `display_at_risk_students` |
| C6 Department-wise summary | 3 → 8 | `display_department_summary` |
| D1–D3 Save to CSV / JSON / CSV | 4 → 1, 2, 3 (also automatic after every change) | `save_students`, `save_attendance`, `save_marks` |
| D4 Load saved records on startup | automatic, or 4 → 4 | `load_all_data` |
| D5 Text report | 4 → 5 | `generate_report` |

## Demo data (`seed_data.py`)

| Student | Dept | Attendance | Average | Notes |
|---|---|---|---|---|
| S001 Aarav Sharma | CSE | 100% | 85.75 | Top 3 |
| S002 Diya Nair | CSE | 90% | 71.75 | Top 3 |
| S003 Rohan Gupta | AIML | 60% | 45.0 | Fails Mathematics; low attendance and low marks |
| S004 Ananya Iyer | AIML | 100% | 89.0 | Top student |
| S005 Karthik Reddy | ECE | 70% | 57.0 | Fails Physics; low attendance |
| S006 Meera Joshi | ECE | 80% | 70.0 | |

## Error handling

- Invalid menu choices show a message and the menu appears again.
- Duplicate student IDs and duplicate attendance on the same date are rejected.
- Year must be 1–4, contact must be 10 digits, marks must be whole numbers from 0 to 100, and dates must be real dates in YYYY-MM-DD format.
- Present/Absent can be typed in any case, or as just P / A.
- Search ignores upper and lower case.
- Missing, empty or damaged data files don't crash the program.
- There are no divide-by-zero errors. A student without attendance or marks shows "No data" or "No marks".
- Deleting a student, after you confirm, also removes their attendance and marks.
