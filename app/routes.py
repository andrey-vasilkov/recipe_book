from fastapi import FastAPI, Path
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from models import Base
import schemas
from logger_config import set_log
from db_config import (engine,
                       get_to_db,
                       async_session)
from scripts import (fill_ingredients_table,
                     get_ingredients,
                     get_recipes,
                     create_recipe,
                     get_detail_recipe,
                     get_structures)



def create_lifespan(eng:AsyncEngine,
                    a_session:async_sessionmaker[AsyncSession]):
    logger = set_log()
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("FastApi starts")
        app.state.session = a_session
        async with eng.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await get_to_db(func=fill_ingredients_table,
                        a_session=app.state.session)
        yield
        try:
            await eng.dispose()
        except Exception as error:
            logger.exception(str(error))
        finally: logger.info("FastApi is closed")
    return lifespan

app = FastAPI(lifespan=create_lifespan(eng=engine,
                                       a_session=async_session))



@app.get("/ingredients", response_model=list[schemas.IngredientsOut])
async def get_ingredients_list() -> list[schemas.IngredientsOut]:
    result = await get_to_db(func=get_ingredients,
                             a_session=app.state.session)
    ingredients_out = [schemas.IngredientsOut.model_validate(r) for r in result]
    return ingredients_out

@app.get("/recipes", response_model=list[schemas.RecipeShortOut])
async def get_recipes_list() -> list[schemas.RecipeShortOut]:
    result =  await get_to_db(func = get_recipes,
                              a_session=app.state.session)
    return [schemas.RecipeShortOut.model_validate(r) for r in result]

@app.get("/recipes/{recipe_id}",response_model=schemas.RecipeDetailOut)
async def get_recipe(recipe_id:int = Path(ge = 1)) ->schemas.RecipeDetailOut:
    recipe = await get_to_db(func = get_detail_recipe,
                             a_session=app.state.session,
                             recipe_id = recipe_id)
    return schemas.RecipeDetailOut(**recipe)

@app.get("/structures", response_model=list[schemas.StructureOut])
async def structures_list() -> list[schemas.StructureOut]:
    structures = await get_to_db(func = get_structures,
                                 a_session=app.state.session)
    return [schemas.StructureOut.model_validate(s) for s in structures]



@app.post("/recipes",
          response_model=schemas.RecipeShortOut,
          status_code=201)
async def post_new_recipe(recipe:schemas.RecipeIn) ->schemas.RecipeShortOut:
    new_recipe = await get_to_db(func=create_recipe,
                                 a_session=app.state.session,
                                 recipe=recipe)
    return schemas.RecipeShortOut.model_validate(new_recipe)