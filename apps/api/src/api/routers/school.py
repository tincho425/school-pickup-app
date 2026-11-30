from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_session
from api.models.school import School
from api.schemas.school import SchoolCreate, SchoolRead, SchoolUpdate

router = APIRouter(prefix="/schools", tags=["schools"])

@router.get("/", response_model=list[SchoolRead])
async def list_schools(session: AsyncSession = Depends(get_session), limit: int = 100, offset: int = 0) -> list[School]:
		result = await session.execute(select(School).order_by(School.id, School.name).offset(offset).limit(limit))
		return list(result.scalars().all())


@router.get("/{school_id}", response_model=SchoolRead)
async def get_school(school_id: int, session: AsyncSession = Depends(get_session)) -> School:
	school = await session.get(School, school_id)
	if school is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="School not found")
	return school


@router.post("/", response_model=SchoolRead, status_code=status.HTTP_201_CREATED)
async def create_school(school_data: SchoolCreate, session: AsyncSession = Depends(get_session)):
	school = School(**school_data.model_dump())
	session.add(school)
	await session.commit()
	await session.refresh(school)
	return school


@router.patch("/{school_id}", response_model=SchoolRead)
async def update_school(school_id: int, school_data: SchoolUpdate, session: AsyncSession = Depends(get_session)):
	school = await session.get(School, school_id)
	if school is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="School not found")

	for field, value in school_data.model_dump(exclude_unset=True).items():
		setattr(school, field, value)
	await session.commit()
	await session.refresh(school)
	return school


@router.delete("/{school_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_school(school_id: int, session: AsyncSession = Depends(get_session)):
	school = await session.get(School, school_id)
	if school is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="School not found")

	await session.delete(school)
	await session.commit()
