# SmartCampus – Team Split & Viva Cheat Sheet

Each member owns one part of `smartcampus.py`. Read your own lines carefully,
then skim the others so you can answer simple questions about any part.

Line numbers below refer to the current `smartcampus.py`. They will move if the code is edited.

| Member | Owns | Lines to study |
|---|---|---|
| Member 1 | Section A – Student Management, plus input helpers | 50–158, 201–358 |
| Member 2 | Section B – Attendance Management | 160–172, 187–192, 361–494 |
| Member 3 | Section C – Academic Analytics | 174–185, 194–198, 497–724 |
| Member 4 | Section D – Reports & Data, plus all menus | 1–47, 727–end |

---

## Member 1 – Section A: Student Management

**Functions:** `add_student`, `display_all_students`, `search_student`, `update_student`,
`delete_student`, `display_department_wise`, `print_student_table`, plus the helpers
`get_text`, `get_whole_number`, `get_contact`, `ask_yes_no`, `find_student`.

**Summary**
1. Each student is stored as a dictionary with five keys (`student_id`, `name`, `department`, `year`, `contact`), and all students are kept in one list called `students`.
2. `add_student` refuses an ID that already exists, and the input helpers keep asking until the user types valid data: year 1–4 and a 10-digit contact number.
3. Search ignores capital letters and matches part of a name. Update keeps the old value when you press Enter. Delete asks for confirmation and also removes that student's attendance and marks.

**Viva questions**

**Q1. How do you stop two students from having the same ID?**
Before adding, `find_student` loops through the `students` list and compares each ID with the new one. Both are converted to capital letters first, so `s001` and `S001` count as the same. If a match is found, we print an error and `return` without adding.

**Q2. How does search work without caring about capital letters?**
We convert both the search word and the student's name to lowercase with `.lower()`. Then `word in name` checks whether the word appears anywhere in the name. That's why typing `ro` finds "Rohan Gupta".

**Q3. In `delete_student`, why do you build a new list instead of removing items inside the `for` loop?**
Removing items from a list while looping over it makes Python skip some items. So we copy the records we want to keep into a new list, then use `clear()` and `extend()` to put them back into the original list.

---

## Member 2 – Section B: Attendance Management

**Functions:** `attendance_already_marked`, `record_attendance`, `record_class_attendance`,
`display_attendance_percentage`, `get_low_attendance_students`, `display_low_attendance`,
`display_attendance_history`, plus the helpers `get_attendance_percentage`, `get_status`,
`get_date`, `is_valid_date`, `show_percent`.

**Summary**
1. Each attendance record is a dictionary `{"student_id", "date", "status"}`, where the status is always `"Present"` or `"Absent"`. All records are kept in the `attendance` list and saved to `attendance.json`.
2. Attendance can be recorded for one student or for the whole class on one date. In both cases, `attendance_already_marked` stops a second entry for the same student on the same date.
3. Attendance % = present days ÷ total days × 100. Students below 75% are listed separately, and each student's full history can be shown in date order.

**Viva questions**

**Q1. How do you calculate attendance percentage, and what if a student has no records?**
`get_attendance_percentage` loops through all records and counts the student's total days and present days. If total days is 0, it returns `None` instead of dividing, so there's no `ZeroDivisionError`. The screen then shows "No data".

**Q2. How do you prevent duplicate attendance for the same day?**
Before saving, `attendance_already_marked` loops through the records. If one has the same `student_id` and the same `date`, it returns `True`, and we reject the new entry (or skip that student in whole-class mode).

**Q3. How do you check that a date is valid without the `datetime` module?**
`is_valid_date` splits the text on `-` and checks that there are 3 parts of 4, 2 and 2 digits. It then checks that the month is 1–12 and the day isn't more than that month's days. February has 29 days in a leap year.

---

## Member 3 – Section C: Academic Analytics

**Functions:** `add_marks`, `display_all_marks`, `get_top_students`, `display_top_3`,
`get_class_average`, `display_class_average`, `display_failed_students`,
`display_subject_wise`, `display_at_risk_students`, `get_department_summary`,
`display_department_summary`, plus the helpers `get_average_marks`, `show_marks`.

**Summary**
1. Marks are stored as `{"student_id", "subject", "marks"}` in the `marks` list. `add_marks` adds a new subject, or updates the marks if that subject is already entered for the student.
2. A student's average is the mean of all their subject marks. The top 3 are found by repeatedly picking the highest average, and the class average is the mean of every mark entered.
3. We list failed subjects (marks below 40), subject-wise average, highest and lowest marks, students with BOTH attendance below 75% and an average below 50, and a department-wise summary.

**Viva questions**

**Q1. How do you find the top 3 students without using `sort` with `lambda`?**
First we make a list of `[student, average]` pairs. Then, up to 3 times, we loop through the list to find the pair with the highest average, add it to `top`, and remove it from the list. This is the simple "selection" method.

**Q2. How do you find students with low attendance AND low performance?**
For each student we get both the attendance % and the average marks. If either one is `None` (no data yet), we skip the student. Otherwise we check `percent < 75 and average < 50`, and both must be true. In the demo data only Rohan Gupta matches (60%, 45.0).

**Q3. Why did you put 40, 75 and 50 in variables like `PASS_MARK` at the top?**
They are constants, defined in one place. If the college changes the pass mark, we only edit one line and every function uses the new value. It also makes the code easier to read than seeing `40` scattered everywhere.

---

## Member 4 – Section D: Reports & Data Management, plus menus

**Functions:** `create_data_files`, `save_students`, `save_attendance`, `save_marks`,
`save_all_data`, `load_students`, `load_attendance`, `load_marks`, `load_all_data`,
`get_average_attendance`, `generate_report`, `student_menu`, `attendance_menu`,
`analytics_menu`, `reports_menu`, `main`.

**Summary**
1. Students and marks are saved as CSV files with `csv.DictWriter`, and attendance is saved as a JSON file with `json.dump`. All three files sit inside the `data/` folder, which is created automatically.
2. `load_all_data` runs when the program starts, so earlier records come back. Missing, empty or damaged files are handled without crashing, and data is also saved automatically after every change.
3. `generate_report` builds a list of text lines: total students, average attendance, class average, top 3, students below 75% and a department summary. It prints them and saves them to `data/report.txt`. The menus use `while True` loops with `if/elif/else` to call the right function.

**Viva questions**

**Q1. Why use CSV for students and marks but JSON for attendance?**
Student and marks data are simple tables with fixed columns, which is exactly what CSV is for. CSV files can also be opened in Excel. Attendance is a list of dictionaries, and `json.dump`/`json.load` save and load that directly. The problem statement also asked for this split.

**Q2. What happens if a data file is missing, empty or damaged?**
`create_data_files` uses `os.path.exists` to create any missing file. An empty JSON file is detected with `text == ""`, and damaged JSON is caught with `try/except json.JSONDecodeError`. A bad CSV row is skipped with a warning. In every case the program keeps running.

**Q3. What does `if __name__ == "__main__":` do at the bottom?**
It runs `main()` only when the file itself is run (F5 in IDLE). When `seed_data.py` imports `smartcampus` to reuse its save functions, the menu does NOT start, because `__name__` is then `"smartcampus"`, not `"__main__"`.

---

## Questions anyone might be asked

**Why use a list of dictionaries?** A list holds many records, and a dictionary gives each field a clear name like `student["name"]`. This is easier to read than using positions like `student[1]`.

**Why `.strip()` on every input?** It removes accidental spaces, so `" S001 "` is treated as `"S001"`.

**Why `newline=""` when opening CSV files?** Without it, Windows adds an extra blank line between rows.

**What libraries did you use?** Only `csv`, `json` and `os`, which come with Python, so there's nothing to install.

---

## 5-step demo flow for the judges (about 5 minutes)

**Before the demo:** run `seed_data.py` once (F5, then type `y`) to reset to the clean demo data. Then run `smartcampus.py`.

1. **Startup & students (Member 1).** Point out the line saying "Loaded 6 students…", which shows saved data loading automatically (D4).
   - Menu `1 → 2` to show all students. `1 → 3` and search `ro` to show partial, case-insensitive search.
   - `1 → 1` with ID `S001` to show the duplicate ID being rejected. Then add `S007` and type `9` for the year to show validation.
2. **Attendance (Member 2).**
   - Menu `2 → 2` with date `2026-12-21` to mark the whole class. Type `p`, `A` and `present` to show that any case works.
   - `2 → 1` for `S001` on the same date to show the duplicate being blocked.
   - `2 → 4` to show students below 75% (Rohan, Karthik).
3. **Analytics (Member 3).**
   - Menu `3 → 1` to add marks for `S007`. Then `3 → 3` (top 3), `3 → 5` (failed: Rohan in Mathematics, Karthik in Physics), `3 → 7` (Rohan is at risk) and `3 → 8` (department summary).
4. **Report (Member 4).** Menu `4 → 5` to generate the report. Then open `data/report.txt` in Notepad to show that the file was really written.
5. **Robustness and saving (Member 4).**
   - Type `9` at the main menu to show the invalid choice message.
   - Choose `0` (Save & Exit) and press F5 again. The student count is now 7, so the data was saved.
