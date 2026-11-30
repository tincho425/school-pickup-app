import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api import app
from api.db import engine
from api.dependencies import get_session


@pytest_asyncio.fixture
async def db_session():
    """One connection + one transaction per test, rolled back afterwards.

    join_transaction_mode="create_savepoint" means that if app code calls
    session.commit(), SQLAlchemy only closes/reopens a savepoint instead of
    the real transaction — so the final rollback still undoes everything.
    """
    async with engine.connect() as connection:
        await connection.begin()
        session = AsyncSession(bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False)
        try:
            yield session
        finally:
            await session.close()
            await connection.rollback()


@pytest_asyncio.fixture
async def client(db_session):
    """An httpx client that calls the FastAPI app in-process (no real server),
    with get_session overridden to hand out the test's own rolled-back session."""

    async def override_get_session():
        yield db_session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    try:
        async with AsyncClient(transport=transport, base_url="http://test") as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_session, None)
