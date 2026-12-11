"""
Student Model - Data structure for student records
"""

import uuid
from datetime import datetime


class Student:
    """Represents a student record in the system."""

    def __init__(self, name, student_id, email, phone, course, enrollment_date=None,
                 grade="N/A", status="Active", address="", dob="", student_uuid=None):
        self.uuid = student_uuid or str(uuid.uuid4())[:8].upper()
        self.name = name
        self.student_id = student_id
        self.email = email
        self.phone = phone
        self.course = course
        self.enrollment_date = enrollment_date or datetime.now().strftime("%Y-%m-%d")
        self.grade = grade
        self.status = status
        self.address = address
        self.dob = dob

    def to_dict(self):
        """Convert student object to dictionary for JSON storage."""
        return {
            "uuid": self.uuid,
            "name": self.name,
            "student_id": self.student_id,
            "email": self.email,
            "phone": self.phone,
            "course": self.course,
            "enrollment_date": self.enrollment_date,
            "grade": self.grade,
            "status": self.status,
            "address": self.address,
            "dob": self.dob
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Student object from a dictionary."""
        return cls(
            name=data.get("name", ""),
            student_id=data.get("student_id", ""),
            email=data.get("email", ""),
            phone=data.get("phone", ""),
            course=data.get("course", ""),
            enrollment_date=data.get("enrollment_date", ""),
            grade=data.get("grade", "N/A"),
            status=data.get("status", "Active"),
            address=data.get("address", ""),
            dob=data.get("dob", ""),
            student_uuid=data.get("uuid", None)
        )

    def __str__(self):
        return f"Student({self.name}, ID: {self.student_id}, Course: {self.course})"
