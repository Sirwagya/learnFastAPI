from typing import Generator

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.student import StudentTable
from app.schemas.student import StudentUpdate, student as StudentSchema

router = APIRouter(prefix="/students", tags=["students"])


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentSchema, db: Session = Depends(get_db)):
    existing = db.get(StudentTable, payload.id)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Student with id {payload.id} already exists",
        )

    new_student = StudentTable(**payload.model_dump(exclude={"grade"}))
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


@router.get("/")
def get_students(db: Session = Depends(get_db)):
    return db.execute(select(StudentTable)).scalars().all()


@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    row = db.get(StudentTable, student_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )
    return row


@router.put("/{student_id}")
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)):
    row = db.get(StudentTable, student_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, key, value)

    db.commit()
    db.refresh(row)
    return row


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    row = db.get(StudentTable, student_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    db.delete(row)
    db.commit()
