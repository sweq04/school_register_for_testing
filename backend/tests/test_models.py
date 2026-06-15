import pytest
from app.models import User, Student, Parent, Teacher, Class, Subject, ClassSubject, Grade, Attendance, Homework, Note


def test_user_model_exists():
    assert hasattr(User, '__tablename__')
    assert User.__tablename__ == 'users'
    assert hasattr(User, 'id')
    assert hasattr(User, 'username')
    assert hasattr(User, 'password_hash')
    assert hasattr(User, 'role')


def test_student_model_exists():
    assert hasattr(Student, '__tablename__')
    assert Student.__tablename__ == 'students'
    assert hasattr(Student, 'id')
    assert hasattr(Student, 'first_name')
    assert hasattr(Student, 'last_name')
    assert hasattr(Student, 'class_id')


def test_class_model_exists():
    assert hasattr(Class, '__tablename__')
    assert Class.__tablename__ == 'classes'
    assert hasattr(Class, 'id')
    assert hasattr(Class, 'name')
    assert hasattr(Class, 'year')
