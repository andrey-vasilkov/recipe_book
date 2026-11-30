from typing import Any, Callable

from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

DATABASE = "sqlite+aiosqlite:///cooking_book.db"

engine = create_async_engine(url=DATABASE, echo=True)
async_session = async_sessionmaker(bind=engine,
                                   expire_on_commit=False)

ingredients_list = ["salt", "sugar", "flour", "fish", "meat", "onion", "pepper",
                    "tomato", "chicken", "garlic", "oil", "butter"]


async def get_to_db(func:Callable,
                    a_session:async_sessionmaker[AsyncSession],
                    *args,
                    **kwargs):
    async with a_session() as session:
        result = await func(session, *args,**kwargs)
    return result