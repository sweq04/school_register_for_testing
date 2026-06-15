from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_session
from app.auth import get_current_user_dependency
from app.authorization import require_admin
from app.models import User, Subject
from app.schemas import SubjectCreate, SubjectResponse, APIResponse

router = APIRouter(prefix="/api/subjects", tags=["subjects"])


@router.get("", response_model=APIResponse)
def list_subjects(
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    subjects = db.query(Subject).all()
    return APIResponse(
        data=[SubjectResponse.model_validate(s).model_dump() for s in subjects],
        error=None,
    )


@router.get("/{subject_id}", response_model=APIResponse)
def get_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        )
    return APIResponse(
        data=SubjectResponse.model_validate(subject).model_dump(), error=None
    )


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_subject(
    subject_data: SubjectCreate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    subject = Subject(**subject_data.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return APIResponse(
        data=SubjectResponse.model_validate(subject).model_dump(), error=None
    )
