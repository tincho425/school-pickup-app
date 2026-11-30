from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from api.dependencies import get_session

from api.schemas.pickup_event import PickupEventCreate
from api.models.pickup_event import PickupEvent
from api.models.student import StudentGuardianAssociation


async def create_pickup_event_service(pickup_event_data: PickupEventCreate, session: AsyncSession = Depends(get_session)):
    """Service to create a pickup event checking that the agent can pickup."""
    pickup_event = PickupEvent(**pickup_event_data.model_dump())
    
    if pickup_event.guardian_id is not None:
        # Check if the agent can pickup using StudentGuardianAssociation and student_id from the pickup_event      
        stmt = (select(StudentGuardianAssociation)
            .where(StudentGuardianAssociation.student_id == pickup_event.student_id)
            .where(StudentGuardianAssociation.guardian_id == pickup_event.guardian_id)
        )
        result = await session.execute(stmt)
        association = result.scalar_one_or_none()
        if not association or not association.can_pickup:
            raise ValueError("Agent cannot pickup this student.")

    session.add(pickup_event)
    await session.commit()
    await session.refresh(pickup_event)
    return pickup_event