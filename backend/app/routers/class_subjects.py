from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_session
from app.auth import get_current_user_dependency
from app.authorization import require_admin
from app.models import User, ClassSubject
from app.schemas import ClassSubjectCreate, ClassSubjectResponse, APIResponse

router = APIRouter(prefix="/api/class-subjects", tags=["class-subjects"])


@router.get("", response_model=APIResponse)
def list_class_subjects(
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    class_subjects = db.query(ClassSubject).all()
    return APIResponse(
        data=[ClassSubjectResponse.model_validate(cs).model_dump() for cs in class_subjects],
        error=None,
    )


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_class_subject(
    cs_data: ClassSubjectCreate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    class_subject = ClassSubject(**cs_data.model_dump())
    db.add(class_subject)
    db.commit()
    db.refresh(class_subject)
    return APIResponse(
        data=ClassSubjectResponse.model_validate(class_subject).model_dump(),
        error=None,
    )


@router.delete("/{class_subject_id}", response_model=APIResponse)
def delete_class_subject(
    class_subject_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    class_subject = db.query(ClassSubject).filter(ClassSubject.id == class_subject_id).first()
    if not class_subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class-subject assignment not found",
        )
    db.delete(class_subject)
    db.commit()
    return APIResponse(data={"message": "Assignment deleted successfully"}, error=None)
