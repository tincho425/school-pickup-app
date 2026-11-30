from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from api.dependencies import get_session
from api.models.student import Student, StudentGuardianAssociation

router = APIRouter(prefix="/students", tags=["students"])

@router.get("/{student_id}/guardians", response_model=list[dict])
async def get_student_guardians(student_id: int, session: AsyncSession = Depends(get_session), limit: int = 100, offset: int = 0):
    """Get guardians for a student."""
    stmt = (
        select(Student)
        .order(StudentGuardianAssociation.guardian_id)
        .where(Student.id == student_id)
        .offset(offset)
        .limit(limit)
        .options(selectinload(Student.guardian_links).selectinload(StudentGuardianAssociation.guardian))
    )
    result = await session.execute(stmt)
    student = result.scalar_one_or_none()
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return [{"id": guardian_assoc.guardian_id, "name": guardian_assoc.guardian.name} for guardian_assoc in student.guardian_links]
  
@router.post("/{student_id}/guardians", response_model=dict, status_code=status.HTTP_201_CREATED)
async def add_guardian_to_student(student_id: int, guardian_data: dict, session: AsyncSession = Depends(get_session)):
    """link a guardian with a can_pickup flag"""
    stmt = (
        select(Student)
        .where(Student.id == student_id)
        .options(selectinload(Student.guardian_links))
    )
    result = await session.execute(stmt)
    student = result.scalar_one_or_none()
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    guardian_id = guardian_data.get("guardian_id")
    can_pickup = guardian_data.get("can_pickup", False)

    if guardian_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="guardian_id is required")

    # Check if the guardian already exists in the student's guardians
    existing_guardian = next((g for g in student.guardian_links if g.guardian_id == guardian_id), None)
    if existing_guardian:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Guardian already linked to student")

    # Create a new association between the student and the guardian
    from api.models.guardian import Guardian  # Import here to avoid circular import issues
    guardian = await session.get(Guardian, guardian_id)
    if guardian is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Guardian not found")

    student.guardian_links.append(StudentGuardianAssociation(student_id=student.id, guardian_id=guardian.id, can_pickup=can_pickup))
    await session.commit()
    
    return {"student_id": student.id, "guardian_id": guardian.id, "can_pickup": can_pickup}
  
@router.delete("/{student_id}/guardians/{guardian_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_guardian_from_student(student_id: int, guardian_id: int, session: AsyncSession = Depends(get_session)):
    """Remove a guardian from a student."""
    stmt = (
        select(Student)
        .where(Student.id == student_id)
        .options(selectinload(Student.guardian_links))
    )
    result = await session.execute(stmt)
    student = result.scalar_one_or_none()
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    guardian_assoc = next((g for g in student.guardian_links if g.guardian_id == guardian_id), None)
    if guardian_assoc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Guardian not linked to student")

    student.guardian_links.remove(guardian_assoc)
    await session.commit()