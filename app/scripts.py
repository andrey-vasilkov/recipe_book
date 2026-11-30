from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any
from sqlalchemy import select
from fastapi import HTTPException
from sqlalchemy.orm import selectinload

from models import Ingredient, Recipe, Structure
from db_config import ingredients_list
import schemas



async def fill_ingredients_table(session:AsyncSession,
                                 ingredients:list[str]|None = None) -> None:
    if ingredients is None:
        ingredients = ingredients_list
    q = select(Ingredient).limit(1)
    result = await session.scalars(q)
    if result.one_or_none() is None:
        session.add_all([Ingredient(name = ingredient) for ingredient in ingredients])
        await session.commit()
    return None

async def get_ingredients(session:AsyncSession) -> list[Ingredient]:
    q = select(Ingredient)
    result = await session.scalars(q)
    return list(result.all())

async def get_recipes(session:AsyncSession) -> list[Recipe]:
    q = select(Recipe).order_by(Recipe.views.desc(), Recipe.time.asc())
    result = await session.scalars(q)
    return list(result.all())

async def check_ingredients(session:AsyncSession,
                            ingredients_ids:list[int]) -> None:
    q = select(Ingredient.id).where(Ingredient.id.in_(ingredients_ids))
    result = await session.scalars(q)
    real_ingredients = set(result.all())
    missing_ingredients = set(ingredients_ids) - real_ingredients
    if len(missing_ingredients):
        raise HTTPException(
            status_code=422,
            detail=f"Ingredients with ids {sorted(missing_ingredients)} do not exist"
        )


async def create_recipe(session:AsyncSession,
                        recipe:schemas.RecipeIn) -> Recipe:
    structures = recipe.structures
    ids = [structure.ingredient_id for structure in structures]
    await check_ingredients(session=session,
                      ingredients_ids=ids)
    new_recipe = Recipe(
    title = recipe.title,
    time= recipe.time,
    description = recipe.description)
    session.add(new_recipe)
    await session.flush()
    recipe_id = new_recipe.id
    structures_to_db = [Structure(
        recipe_id = recipe_id,
        ingredient_id = structure.ingredient_id,
        amount = structure.amount
        ) for structure in structures]
    session.add_all(structures_to_db)
    await session.commit()
    return new_recipe

async def get_detail_recipe(session:AsyncSession,
                      recipe_id:int) -> dict[str, Any]:
    q = select(Recipe).where(Recipe.id == recipe_id).options(selectinload(Recipe.structures).
                                                             selectinload(Structure.ingredient))
    recipe = await session.scalar(q)
    if recipe is None:
        raise HTTPException(
            status_code=404,
            detail=f"No recipe with id {recipe_id}"
        )
    recipe.views += 1
    ingredients = [{"ingredient_name": s.ingredient.name,
                    "amount": s.amount,
                    "structure_id":s.id} for s in recipe.structures]
    dict_recipe = recipe.to_dict()
    dict_recipe["ingredients"] = ingredients
    await session.commit()
    return dict_recipe

async def get_structures(session:AsyncSession) ->list[Structure]:
    q = select(Structure)
    result = await session.scalars(q)
    return list(result.all())
