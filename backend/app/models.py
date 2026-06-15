import enum
from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey, Enum, Table
from sqlalchemy.orm import relationship
from app.database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    PARENT = "parent"


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"


# Association table for Parent-Student many-to-many relationship
parent_student = Table(
    'parent_student',
    Base.metadata,
    Column('parent_id', Integer, ForeignKey('parents.id'), primary_key=True),
    Column('student_id', Integer, ForeignKey('students.id'), primary_key=True)
)


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    role = Column(Enum(UserRole), nullable=False)

    teacher = relationship("Teacher", back_populates="user", uselist=False)
    parent = relationship("Parent", back_populates="user", uselist=False)


class Student(Base):
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)

    class_ = relationship("Class", back_populates="students")
    grades = relationship("Grade", back_populates="student")
    attendance = relationship("Attendance", back_populates="student")
    notes = relationship("Note", back_populates="student")
    parents = relationship("Parent", secondary=parent_student, back_populates="children")


class Parent(Base):
    __tablename__ = 'parents'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True)

    user = relationship("User", back_populates="parent")
    children = relationship("Student", secondary=parent_student, back_populates="parents")


class Teacher(Base):
    __tablename__ = 'teachers'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True)

    user = relationship("User", back_populates="teacher")
    class_subjects = relationship("ClassSubject", back_populates="teacher")
    notes = relationship("Note", back_populates="teacher")


class Class(Base):
    __tablename__ = 'classes'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)

    students = relationship("Student", back_populates="class_")
    class_subjects = relationship("ClassSubject", back_populates="class_")
    attendance = relationship("Attendance", back_populates="class_")


class Subject(Base):
    __tablename__ = 'subjects'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)

    class_subjects = relationship("ClassSubject", back_populates="subject")


class ClassSubject(Base):
    __tablename__ = 'class_subjects'

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    subject_id = Column(Integer, ForeignKey('subjects.id'), nullable=False)
    teacher_id = Column(Integer, ForeignKey('teachers.id'), nullable=False)

    class_ = relationship("Class", back_populates="class_subjects")
    subject = relationship("Subject", back_populates="class_subjects")
    teacher = relationship("Teacher", back_populates="class_subjects")
    grades = relationship("Grade", back_populates="class_subject")
    homework = relationship("Homework", back_populates="class_subject")


class Grade(Base):
    __tablename__ = 'grades'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    class_subject_id = Column(Integer, ForeignKey('class_subjects.id'), nullable=False)
    value = Column(String(10), nullable=False)
    date = Column(Date, nullable=False)

    student = relationship("Student", back_populates="grades")
    class_subject = relationship("ClassSubject", back_populates="grades")


class Attendance(Base):
    __tablename__ = 'attendance'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(Enum(AttendanceStatus), nullable=False)

    student = relationship("Student", back_populates="attendance")
    class_ = relationship("Class", back_populates="attendance")


class Homework(Base):
    __tablename__ = 'homework'

    id = Column(Integer, primary_key=True, index=True)
    class_subject_id = Column(Integer, ForeignKey('class_subjects.id'), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(Date, nullable=False)

    class_subject = relationship("ClassSubject", back_populates="homework")


class Note(Base):
    __tablename__ = 'notes'

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    teacher_id = Column(Integer, ForeignKey('teachers.id'), nullable=False)
    content = Column(Text, nullable=False)
    date = Column(Date, nullable=False)

    student = relationship("Student", back_populates="notes")
    teacher = relationship("Teacher", back_populates="notes")
