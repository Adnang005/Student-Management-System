"""
Student Manager - Handles all data operations and business logic
"""

import json
import os
from models.student import Student


DATA_FILE = "data/students.json"


class StudentManager:
    """Manages all student records: add, update, delete, search, load, save."""

    def __init__(self):
        self.students = []
        self._ensure_data_dir()
        self.load_data()

    def _ensure_data_dir(self):
        """Create data directory if it doesn't exist."""
        os.makedirs("data", exist_ok=True)

    def load_data(self):
        """Load students from JSON file on startup."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)
                    self.students = [Student.from_dict(s) for s in data]
            except (json.JSONDecodeError, KeyError):
                self.students = []
        else:
            self.students = []

    def save_data(self):
        """Save all students to JSON file."""
        with open(DATA_FILE, "w") as f:
            json.dump([s.to_dict() for s in self.students], f, indent=4)

    def add_student(self, student: Student):
        """Add a new student after validating uniqueness."""
        if self.get_by_student_id(student.student_id):
            raise ValueError(f"Student ID '{student.student_id}' already exists.")
        if self.get_by_email(student.email):
            raise ValueError(f"Email '{student.email}' is already registered.")
        self.students.append(student)
        self.save_data()

    def update_student(self, uuid, updated_data: dict):
        """Update an existing student's fields by UUID."""
        student = self.get_by_uuid(uuid)
        if not student:
            raise ValueError("Student not found.")
        # Check for ID/email conflicts with other students
        for s in self.students:
            if s.uuid != uuid:
                if s.student_id == updated_data.get("student_id", student.student_id):
                    raise ValueError(f"Student ID '{updated_data['student_id']}' is already in use.")
                if s.email == updated_data.get("email", student.email):
                    raise ValueError(f"Email '{updated_data['email']}' is already in use.")
        for key, value in updated_data.items():
            if hasattr(student, key):
                setattr(student, key, value)
        self.save_data()

    def delete_student(self, uuid):
        """Delete a student by UUID."""
        student = self.get_by_uuid(uuid)
        if not student:
            raise ValueError("Student not found.")
        self.students.remove(student)
        self.save_data()

    def get_by_uuid(self, uuid):
        """Find a student by their system UUID."""
        for s in self.students:
            if s.uuid == uuid:
                return s
        return None

    def get_by_student_id(self, student_id):
        """Find a student by their student ID."""
        for s in self.students:
            if s.student_id.lower() == student_id.lower():
                return s
        return None

    def get_by_email(self, email):
        """Find a student by their email."""
        for s in self.students:
            if s.email.lower() == email.lower():
                return s
        return None

    def search(self, query):
        """Search students by name, ID, course, or email."""
        query = query.lower().strip()
        if not query:
            return self.students[:]
        return [
            s for s in self.students
            if query in s.name.lower()
            or query in s.student_id.lower()
            or query in s.course.lower()
            or query in s.email.lower()
            or query in s.status.lower()
        ]

    def get_all(self):
        """Return all students."""
        return self.students[:]

    def get_stats(self):
        """Return summary statistics."""
        total = len(self.students)
        active = sum(1 for s in self.students if s.status == "Active")
        inactive = sum(1 for s in self.students if s.status == "Inactive")
        graduated = sum(1 for s in self.students if s.status == "Graduated")
        courses = {}
        for s in self.students:
            courses[s.course] = courses.get(s.course, 0) + 1
        return {
            "total": total,
            "active": active,
            "inactive": inactive,
            "graduated": graduated,
            "courses": courses
        }

    def sort_students(self, key="name", reverse=False):
        """Sort students by a given field."""
        valid_keys = {"name", "student_id", "course", "enrollment_date", "grade", "status"}
        if key not in valid_keys:
            key = "name"
        self.students.sort(key=lambda s: getattr(s, key, "").lower() if isinstance(getattr(s, key, ""), str) else getattr(s, key, ""), reverse=reverse)
