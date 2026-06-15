from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_session
from app.auth import get_current_user_dependency
from app.authorization import require_admin
from app.models import User, Student
from app.schemas import StudentCreate, StudentUpdate, StudentResponse, APIResponse

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("", response_model=APIResponse)
def list_students(
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    students = db.query(Student).all()
    return APIResponse(
        data=[StudentResponse.model_validate(s).model_dump() for s in students],
        error=None,
    )


@router.get("/{student_id}", response_model=APIResponse)
def get_student(
    student_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Student not found"
        )
    return APIResponse(data=StudentResponse.model_validate(student).model_dump(), error=None)


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    student = Student(**student_data.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return APIResponse(data=StudentResponse.model_validate(student).model_dump(), error=None)


@router.put("/{student_id}", response_model=APIResponse)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Student not found"
        )
    for key, value in student_data.model_dump(exclude_unset=True).items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return APIResponse(data=StudentResponse.model_validate(student).model_dump(), error=None)


@router.delete("/{student_id}", response_model=APIResponse)
def delete_student(
    student_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Student not found"
        )
    db.delete(student)
    db.commit()
    return APIResponse(data={"message": "Student deleted successfully"}, error=None)
