from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models import User, UserRole, Teacher, Parent, ClassSubject


def require_admin(current_user: User):
    """Raise 403 if user is not admin."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


def require_teacher_or_admin(current_user: User):
    """Raise 403 if user is not teacher or admin."""
    if current_user.role not in [UserRole.ADMIN, UserRole.TEACHER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher or admin access required"
        )


def check_teacher_has_class_subject(
    teacher_id: int,
    class_subject_id: int,
    db: Session
) -> bool:
    """Check if teacher is assigned to the given class-subject."""
    class_subject = db.query(ClassSubject).filter(
        ClassSubject.id == class_subject_id,
        ClassSubject.teacher_id == teacher_id
    ).first()
    return class_subject is not None


def get_teacher_class_subject_ids(teacher_id: int, db: Session) -> list[int]:
    """Get list of class-subject IDs assigned to teacher."""
    class_subjects = db.query(ClassSubject).filter(
        ClassSubject.teacher_id == teacher_id
    ).all()
    return [cs.id for cs in class_subjects]


def get_parent_student_ids(parent_id: int, db: Session) -> list[int]:
    """Get list of student IDs for parent's children."""
    parent = db.query(Parent).filter(Parent.id == parent_id).first()
    if not parent:
        return []
    return [child.id for child in parent.children]


def require_teacher_access_to_class_subject(
    current_user: User,
    class_subject_id: int,
    db: Session
):
    """Raise 403 if teacher doesn't have access to class-subject."""
    if current_user.role == UserRole.ADMIN:
        return  # Admin has access to everything

    if current_user.role != UserRole.TEACHER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher or admin access required"
        )

    teacher = db.query(Teacher).filter(Teacher.user_id == current_user.id).first()
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher profile not found"
        )

    if not check_teacher_has_class_subject(teacher.id, class_subject_id, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this class-subject"
        )
