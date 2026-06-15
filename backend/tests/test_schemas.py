import pytest
from app.schemas import (
    UserCreate, UserResponse, UserRole,
    StudentCreate, StudentResponse,
    ClassCreate, ClassResponse,
    GradeCreate, GradeResponse,
    AttendanceCreate, AttendanceResponse, AttendanceStatus,
)
from datetime import date


def test_user_create_schema():
    user = UserCreate(username="testuser", password="testpass123", role="admin")
    assert user.username == "testuser"
    assert user.password == "testpass123"
    assert user.role == UserRole.ADMIN


def test_user_response_schema():
    user = UserResponse(id=1, username="testuser", role="admin")
    assert user.id == 1
    assert user.username == "testuser"
    assert user.role == UserRole.ADMIN


def test_student_create_schema():
    student = StudentCreate(first_name="John", last_name="Doe", class_id=1)
    assert student.first_name == "John"
    assert student.last_name == "Doe"
    assert student.class_id == 1


def test_class_create_schema():
    cls = ClassCreate(name="1A", year=2024)
    assert cls.name == "1A"
    assert cls.year == 2024


def test_grade_create_schema():
    grade = GradeCreate(student_id=1, class_subject_id=2, value="5", date=date(2024, 1, 15))
    assert grade.value == "5"
    assert grade.student_id == 1


def test_attendance_create_schema():
    att = AttendanceCreate(student_id=1, class_id=1, date=date(2024, 1, 15), status="present")
    assert att.status == AttendanceStatus.PRESENT
