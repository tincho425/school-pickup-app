from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_session
from api.models.guardian import Guardian
from api.schemas.guardian import GuardianCreate, GuardianRead, GuardianUpdate

router = APIRouter(prefix="/guardians", tags=["guardians"])


@router.get("/", response_model=list[GuardianRead])
async def list_guardians(session: AsyncSession = Depends(get_session), limit: int = 100, offset: int = 0) -> list[Guardian]:
    """List guardians."""
    result = await session.execute(select(Guardian).order_by(Guardian.id, Guardian.name).offset(offset).limit(limit))
    return list(result.scalars().all())

@router.get("/{guardian_id}", response_model=GuardianRead)
async def get_guardian(guardian_id: str, session: AsyncSession = Depends(get_session)):
    """Get a guardian by ID."""
    guardian = await session.get(Guardian, guardian_id)
    if guardian is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Guardian not found")
    return guardian

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_guardian(guardian_data: GuardianCreate, session: AsyncSession = Depends(get_session)):
    """Create a guardian."""
    guardian = Guardian(**guardian_data.model_dump())
    session.add(guardian)
    await session.commit()
    await session.refresh(guardian)
    return guardian


@router.patch("/{guardian_id}", response_model=GuardianRead)
async def update_guardian(guardian_id: str, guardian_data: GuardianUpdate, session: AsyncSession = Depends(get_session)):
    """Update a guardian."""
    guardian = await session.get(Guardian, guardian_id)
    if guardian is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Guardian not found")
    for field, value in guardian_data.model_dump(exclude_unset=True).items():
        setattr(guardian, field, value)
    await session.commit()
    await session.refresh(guardian)
    return guardian


@router.delete("/{guardian_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_guardian(guardian_id: str, session: AsyncSession = Depends(get_session)):
    """Delete a guardian."""
    guardian = await session.get(Guardian, guardian_id)
    if guardian is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Guardian not found")
    await session.delete(guardian)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

