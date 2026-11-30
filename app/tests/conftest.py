from contextlib import asynccontextmanager

import pytest_asyncio
from asgi_lifespan import LifespanManager
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (AsyncEngine, AsyncSession,
                                    async_sessionmaker, create_async_engine)
from test_constants import test_recipes, test_structures

from db_config import ingredients_list
from models import Base, Ingredient, Recipe, Structure
from routes import app, create_lifespan

BASE_URL = "http://test"
TEST_DB_EMPTY = "sqlite+aiosqlite:///test.db"

@pytest_asyncio.fixture()
async def engine():
    a_engine = create_async_engine(url = TEST_DB_EMPTY)
    async with a_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield a_engine
    async with a_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await a_engine.dispose()

@pytest_asyncio.fixture()
async def session(engine):
    a_session = async_sessionmaker(bind=engine,
                                   expire_on_commit=False)
    return a_session

@pytest_asyncio.fixture()
async def session_empty(engine, session):
    async with session() as s_empty:
        yield s_empty



@pytest_asyncio.fixture()
async def session_fill(session_empty):
    session_empty.add_all([Ingredient(name=i) for i in ingredients_list])
    session_empty.add_all([Recipe(**r) for r in test_recipes])
    session_empty.add_all([Structure(**s) for s in test_structures])
    await session_empty.commit()
    return session_empty

def create_test_lifespan(a_session: async_sessionmaker[AsyncSession]):
    @asynccontextmanager
    async def lifespan(app:FastAPI):
        app.state.session = a_session
        yield
    return lifespan

@pytest_asyncio.fixture()
async def client(session_fill, session):
    original_ls = app.router.lifespan_context
    app.router.lifespan_context = create_test_lifespan(a_session = session)
    async with LifespanManager(app=app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport,
                               base_url=BASE_URL) as ac:
            yield ac
    app.router.lifespan_context = original_ls

@pytest_asyncio.fixture()
async def app1(session):
    original_ls = app.router.lifespan_context
    app.router.lifespan_context = create_test_lifespan(a_session = session)
    yield app
    app.router.lifespan_context = original_ls