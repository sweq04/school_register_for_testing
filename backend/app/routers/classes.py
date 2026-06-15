from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_session
from app.auth import get_current_user_dependency
from app.authorization import require_admin
from app.models import User, Class
from app.schemas import ClassCreate, ClassUpdate, ClassResponse, APIResponse

router = APIRouter(prefix="/api/classes", tags=["classes"])


@router.get("", response_model=APIResponse)
def list_classes(
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    classes = db.query(Class).all()
    return APIResponse(
        data=[ClassResponse.model_validate(c).model_dump() for c in classes],
        error=None,
    )


@router.get("/{class_id}", response_model=APIResponse)
def get_class(
    class_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    class_obj = db.query(Class).filter(Class.id == class_id).first()
    if not class_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Class not found"
        )
    return APIResponse(data=ClassResponse.model_validate(class_obj).model_dump(), error=None)


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_class(
    class_data: ClassCreate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    class_obj = Class(**class_data.model_dump())
    db.add(class_obj)
    db.commit()
    db.refresh(class_obj)
    return APIResponse(data=ClassResponse.model_validate(class_obj).model_dump(), error=None)


@router.put("/{class_id}", response_model=APIResponse)
def update_class(
    class_id: int,
    class_data: ClassUpdate,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    class_obj = db.query(Class).filter(Class.id == class_id).first()
    if not class_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Class not found"
        )
    for key, value in class_data.model_dump(exclude_unset=True).items():
        setattr(class_obj, key, value)
    db.commit()
    db.refresh(class_obj)
    return APIResponse(data=ClassResponse.model_validate(class_obj).model_dump(), error=None)


@router.delete("/{class_id}", response_model=APIResponse)
def delete_class(
    class_id: int,
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_session),
):
    require_admin(current_user)
    class_obj = db.query(Class).filter(Class.id == class_id).first()
    if not class_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Class not found"
        )
    db.delete(class_obj)
    db.commit()
    return APIResponse(data={"message": "Class deleted successfully"}, error=None)
