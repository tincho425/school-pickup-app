from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from api.dependencies import get_session
from api.models.student import Student
from api.schemas.student import StudentCreate, StudentRead, StudentUpdate

from api.exceptions import SchoolNotFoundException

router = APIRouter(prefix="/students", tags=["students"])


@router.get("/", response_model=list[StudentRead])
async def list_students(session: AsyncSession = Depends(get_session), limit: int = 100, offset: int = 0) -> list[Student]:
	result = await session.execute(select(Student).order_by(Student.id,Student.name).offset(offset).limit(limit))
	return list(result.scalars().all())


@router.get("/{id}", response_model=StudentRead)
async def get_student(id: int, session: AsyncSession = Depends(get_session)) -> Student:
	student = await session.get(Student, id)
	if student is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
	return student


@router.post("/", response_model=StudentRead, status_code=status.HTTP_201_CREATED)
async def create_student(
	student_data: StudentCreate,
	session: AsyncSession = Depends(get_session),
) -> Student:
  student = Student(**student_data.model_dump())
  try:
    session.add(student)
    await session.commit()
    await session.refresh(student)
    return student
  except IntegrityError as e:
    await session.rollback()
    raise SchoolNotFoundException(school_id=student_data.school_id) from e


@router.patch("/{id}", response_model=StudentRead)
async def update_student(
	id: int,
	student_data: StudentUpdate,
	session: AsyncSession = Depends(get_session),
) -> Student:
	student = await session.get(Student, id)
	if student is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

	for field, value in student_data.model_dump(exclude_unset=True).items():
		setattr(student, field, value)

	await session.commit()
	await session.refresh(student)
	return student


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student(id: int, session: AsyncSession = Depends(get_session)) -> Response:
	student = await session.get(Student, id)
	if student is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

	await session.delete(student)
	await session.commit()
	return Response(status_code=status.HTTP_204_NO_CONTENT)
