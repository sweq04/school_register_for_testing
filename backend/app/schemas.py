from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from enum import Enum


# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    PARENT = "parent"


class AttendanceStatus(str, Enum):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"


# User Schemas
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)
    role: UserRole


class UserResponse(BaseModel):
    id: int
    username: str
    role: UserRole

    model_config = {"from_attributes": True}


# Student Schemas
class StudentCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    class_id: int


class StudentUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    class_id: Optional[int] = None


class StudentResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    class_id: int

    model_config = {"from_attributes": True}


# Parent Schemas
class ParentCreate(BaseModel):
    user_id: int


class ParentResponse(BaseModel):
    id: int
    user_id: int

    model_config = {"from_attributes": True}


# Teacher Schemas
class TeacherCreate(BaseModel):
    user_id: int


class TeacherResponse(BaseModel):
    id: int
    user_id: int

    model_config = {"from_attributes": True}


# Class Schemas
class ClassCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    year: int


class ClassUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    year: Optional[int] = None


class ClassResponse(BaseModel):
    id: int
    name: str
    year: int

    model_config = {"from_attributes": True}


# Subject Schemas
class SubjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class SubjectResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


# ClassSubject Schemas
class ClassSubjectCreate(BaseModel):
    class_id: int
    subject_id: int
    teacher_id: int


class ClassSubjectResponse(BaseModel):
    id: int
    class_id: int
    subject_id: int
    teacher_id: int

    model_config = {"from_attributes": True}


# Grade Schemas
class GradeCreate(BaseModel):
    student_id: int
    class_subject_id: int
    value: str = Field(..., min_length=1, max_length=10)
    date: date


class GradeUpdate(BaseModel):
    value: Optional[str] = Field(None, min_length=1, max_length=10)
    date: Optional[date] = None


class GradeResponse(BaseModel):
    id: int
    student_id: int
    class_subject_id: int
    value: str
    date: date

    model_config = {"from_attributes": True}


# Attendance Schemas
class AttendanceCreate(BaseModel):
    student_id: int
    class_id: int
    date: date
    status: AttendanceStatus


class AttendanceUpdate(BaseModel):
    status: Optional[AttendanceStatus] = None
    date: Optional[date] = None


class AttendanceResponse(BaseModel):
    id: int
    student_id: int
    class_id: int
    date: date
    status: AttendanceStatus

    model_config = {"from_attributes": True}


# Homework Schemas
class HomeworkCreate(BaseModel):
    class_subject_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: date


class HomeworkUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[date] = None


class HomeworkResponse(BaseModel):
    id: int
    class_subject_id: int
    title: str
    description: Optional[str]
    due_date: date

    model_config = {"from_attributes": True}


# Note Schemas
class NoteCreate(BaseModel):
    student_id: int
    teacher_id: int
    content: str = Field(..., min_length=1)
    date: date


class NoteUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1)


class NoteResponse(BaseModel):
    id: int
    student_id: int
    teacher_id: int
    content: str
    date: date

    model_config = {"from_attributes": True}


# Generic API Response
class APIResponse(BaseModel):
    data: Optional[object] = None
    error: Optional[str] = None
