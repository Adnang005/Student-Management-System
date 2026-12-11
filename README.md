# 🎓 Student Management System
### Week 6 Final Python Project — Complete Application

---

## 📋 Overview

A full-featured **Student Management System** built with Python, Tkinter GUI, OOP design, and JSON data persistence. Meets all Week 6 requirements.

---

## 🗂 Project Structure

```
student_management_system/
│
├── main.py                  # Application entry point + GUI
├── models/
│   ├── __init__.py
│   ├── student.py           # Student class (data model)
│   └── manager.py           # StudentManager class (business logic)
├── data/
│   └── students.json        # Auto-created, stores all records
└── README.md
```

---

## ✅ Features

| Feature | Description |
|---|---|
| Enroll Student | Add new students with full validation |
| View All Students | Scrollable table with all records |
| Edit Student | Update any student's information |
| Delete Student | Remove a student with confirmation |
| Search | Real-time search by name, ID, course, email |
| Sort | Sort by name, ID, course, date, or grade |
| View Profile | Detailed popup for each student |
| Statistics | Summary of all students by status & course |
| Data Persistence | Auto-save/load via JSON file |
| Input Validation | All fields validated with helpful error messages |

---

## 🚀 How to Run

```bash
# Navigate to project folder
cd student_management_system

# Run the application
python main.py
```

**Requirements:** Python 3.8+ (Tkinter is included in standard Python)

---

## 🏗 OOP Design

### `Student` (models/student.py)
- Stores all student data fields
- `to_dict()` / `from_dict()` for JSON serialization

### `StudentManager` (models/manager.py)
- `add_student()`, `update_student()`, `delete_student()`
- `search()`, `sort_students()`, `get_stats()`
- `load_data()`, `save_data()` — automatic persistence

---

## 🎨 GUI Components

- **Sidebar** — Navigation with dashboard, students, enroll, stats
- **Top Bar** — Page title + real-time search
- **Stats Cards** — Total, Active, Inactive, Graduated counts
- **Data Table** — Scrollable, sortable, colour-coded by status
- **Action Bar** — Enroll, Edit, View, Delete buttons + sort options
- **Form Dialog** — Full add/edit form with validation
- **Profile Dialog** — Detailed read-only student view
- **Stats Dialog** — Course breakdown and summary

---

## 📦 Data Storage (JSON)

All student data is stored in `data/students.json`:

```json
[
    {
        "uuid": "A1B2C3D4",
        "name": "Ahmed Khan",
        "student_id": "STU-2024-001",
        "email": "ahmed@example.com",
        "phone": "+92 300 1234567",
        "course": "Computer Science",
        "enrollment_date": "2024-09-01",
        "grade": "A",
        "status": "Active",
        "address": "Lahore, Pakistan",
        "dob": "2002-05-15"
    }
]
```

---

## 🧪 Input Validation Rules

- Name, Student ID, Email, Phone, Course, Status → **required**
- Email → valid format (e.g. user@domain.com)
- Phone → 7–15 digits, optional `+` and spaces
- Dates → YYYY-MM-DD format
- Student ID and Email → **must be unique**
- No application crash on bad input — all errors shown as dialogs

---

## 👤 Author

Built for Week 6 Final Python Project submission.
