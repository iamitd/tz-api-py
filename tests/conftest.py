from collections.abc import AsyncGenerator

import asyncpg
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_db_session
from app.main import app
from app.models import Department, Employee  # noqa: F401

ADMIN_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/postgres"
TEST_DATABASE_NAME = "org_structure_test"
TEST_DATABASE_URL = f"postgresql+asyncpg://postgres:postgres@localhost:5432/{TEST_DATABASE_NAME}"


@pytest_asyncio.fixture(scope="session", autouse=True)
async def ensure_test_database() -> AsyncGenerator[None, None]:
    connection = await asyncpg.connect(ADMIN_DATABASE_URL)
    exists = await connection.fetchval(
        "SELECT 1 FROM pg_database WHERE datname = $1",
        TEST_DATABASE_NAME,
    )
    if not exists:
        await connection.execute(f'CREATE DATABASE "{TEST_DATABASE_NAME}"')
    await connection.close()

    yield


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine(TEST_DATABASE_URL)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db_session() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
