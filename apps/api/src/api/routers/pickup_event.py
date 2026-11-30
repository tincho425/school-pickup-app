from api.dependencies import get_session
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.pickup_event import PickupEvent
from api.schemas.pickup_event import PickupEventCreate, PickupEventRead, PickupEventUpdate
from api.services.pickup_event import create_pickup_event_service

router = APIRouter(prefix="/pickup-events", tags=["pickup-events"])

@router.get("/", response_model=list[PickupEventRead])
async def list_pickup_events(session: AsyncSession = Depends(get_session), limit: int = 100, offset: int = 0) -> list[PickupEvent]:
    """List pickup events."""
    result = await session.execute(select(PickupEvent).order_by(PickupEvent.id, PickupEvent.pickup_time.desc()).offset(offset).limit(limit))
    return list(result.scalars().all())
  
@router.get("/{pickup_event_id}", response_model=PickupEventRead)
async def get_pickup_event(pickup_event_id: int, session: AsyncSession = Depends(get_session)) -> PickupEvent:
    """Get a pickup event by ID."""
    pickup_event = await session.get(PickupEvent, pickup_event_id)
    if pickup_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pickup event not found")
    return pickup_event
  
@router.post("/", response_model=PickupEventRead, status_code=status.HTTP_201_CREATED)
async def create_pickup_event(pickup_event_data: PickupEventCreate, session: AsyncSession = Depends(get_session)) -> PickupEvent:
    """Create a pickup event considering the pickup constraints."""
    try:
        pickup_event = await create_pickup_event_service(pickup_event_data, session)
        return pickup_event
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

@router.patch("/{pickup_event_id}", response_model=PickupEventRead)
async def update_pickup_event(pickup_event_id: int, pickup_event_data: PickupEventUpdate, session: AsyncSession = Depends(get_session)) -> PickupEvent:
    """Update a pickup event."""
    pickup_event = await session.get(PickupEvent, pickup_event_id)
    if pickup_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pickup event not found")
    for field, value in pickup_event_data.model_dump(exclude_unset=True).items():
        setattr(pickup_event, field, value)
    await session.commit()
    await session.refresh(pickup_event)
    return pickup_event
  
@router.delete("/{pickup_event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pickup_event(pickup_event_id: int, session: AsyncSession = Depends(get_session)) -> Response:
    """Delete a pickup event."""
    pickup_event = await session.get(PickupEvent, pickup_event_id)
    if pickup_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pickup event not found")
    await session.delete(pickup_event)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)