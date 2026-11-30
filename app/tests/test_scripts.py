import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from test_constants import test_recipes, test_structures

import models
import scripts
from db_config import ingredients_list
from schemas import RecipeIn


async def test_fill_ingredients_table_all_ingredients_added(session_empty):
    """if table ingredients is empty function adds list of ingredients
    else ignores"""
    test_ingredients_list = ["salt", "meat", "fish"]
    test_ingredients_list1 = ["pepper", "onion", "chicken"]
    q = select(func.count(models.Ingredient.id))
    count_before = await session_empty.scalar(q)
    assert count_before == 0
    await scripts.fill_ingredients_table(session = session_empty,
                                         ingredients = test_ingredients_list)
    q1 = select(models.Ingredient.name)
    result_names_1 = await session_empty.scalars(q1)
    count_after_1 = await session_empty.scalar(q)
    ingredients_1 = set(result_names_1.all())
    assert set(test_ingredients_list) == ingredients_1
    assert count_after_1 == len(test_ingredients_list)
    await scripts.fill_ingredients_table(session=session_empty,
                                         ingredients=test_ingredients_list1)
    count_after_2 = await session_empty.scalar(q)
    assert count_after_1 == count_after_2
    result_names_2 = await session_empty.scalars(q1)
    ingredients_2 = set(result_names_2.all())
    assert ingredients_1 == ingredients_2

async def test_get_recipes_empty_table(session_empty):
    """if table recipes is empty
    function returns empty list"""
    result = await scripts.get_recipes(session_empty)
    assert result == []


async def test_get_ingredients_empty_table(session_empty):
    """if table ingredients is empty
        function returns empty list"""
    result = await scripts.get_ingredients(session_empty)
    assert result == []


async def test_get_structures_empty_table(session_empty):
    """if table structures is empty
        function returns empty list"""
    result = await scripts.get_structures(session_empty)
    assert result == []

async def test_get_detail_recipe_id_not_exists(session_empty):
    recipe_id = 1
    id_before = await session_empty.get(models.Recipe, recipe_id)
    assert id_before is None
    with pytest.raises(HTTPException) as exc:
        await scripts.get_detail_recipe(session = session_empty,
                                         recipe_id = recipe_id)
    assert  exc.value.status_code == 404
    assert  exc.value.detail == f"No recipe with id {recipe_id}"

async def test_check_ingredients_partly_not_exist(session_empty):
    """checks not existing ingredients on filling table"""
    test_ingredients_list = ["salt", "meat", "fish"]
    session_empty.add_all([models.Ingredient(name = i) for i in test_ingredients_list])
    await session_empty.commit()
    q = select(models.Ingredient.id)
    result = await session_empty.scalars(q)
    ids = result.all()
    ingredients_ids = [ids[0],max(ids)+1, ids[-1], max(ids)+2]
    missing_ids = sorted([i for i in ingredients_ids if i not in ids])
    with pytest.raises(HTTPException) as exc:
        await scripts.check_ingredients(session = session_empty,
                                        ingredients_ids = ingredients_ids)
    assert exc.value.status_code == 422
    assert exc.value.detail ==f"Ingredients with ids {sorted(missing_ids)} do not exist"

async def test_check_ingredients_all_exist(session_fill):
    """if all ingredients id are in table ingredients
    return None"""
    q = select(models.Ingredient.id)
    result = await session_fill.scalars(q)
    ingredient_ids = result.all()
    check_result = await scripts.check_ingredients(session = session_fill,
                                                   ingredients_ids = ingredient_ids)
    assert check_result is None


async def test_ingredients_from_filled_table(session_fill):
    ingredients_from_func = await scripts.get_ingredients(session = session_fill)
    assert sorted(ingredients_list) == sorted([ingredient.name for ingredient in ingredients_from_func])

async def test_create_recipe(session_fill):
    new_recipe_to_table = {"title": "jbkjlk",
                           "description": ",lmkjbjgc",
                           "time":120}
    q_i = select(models.Ingredient.id)
    q_r = select(models.Recipe.id)
    result_i = await session_fill.scalars(q_i)
    result_r = await session_fill.scalars(q_r)
    ingredients_ids_in_table = result_i.all()
    recipe_ids_in_table = result_r.all()
    structures_to_table =[{"ingredient_id":ingredients_ids_in_table[0],
                  "amount": "lknkjjgcj"},
                 {"ingredient_id":ingredients_ids_in_table[-1],
                                           "amount": "bigyufytd"}]
    new_recipe_to_table["structures"] = structures_to_table
    new_recipe_to_table_pydantic = RecipeIn(**new_recipe_to_table)
    new_recipe_from_func = await scripts.create_recipe(session = session_fill,
                                                       recipe = new_recipe_to_table_pydantic)
    assert new_recipe_from_func.id not in recipe_ids_in_table
    assert new_recipe_from_func.views == 0
    q_after = select(models.Recipe).where(models.Recipe.id == new_recipe_from_func.id)
    new_recipe_from_table = await session_fill.scalar(q_after)
    assert new_recipe_from_table.id == new_recipe_from_func.id
    for k in new_recipe_to_table.keys():
        if k != "structures":
            assert  new_recipe_to_table[k] == getattr(new_recipe_from_table, k)
    q_s = (select(models.Structure).
           where(models.Structure.recipe_id == new_recipe_from_table.id))
    result = await session_fill.scalars(q_s)
    structures = result.all()
    assert len(new_recipe_to_table["structures"]) == len(structures)
    structures_from_table_pairs = [(structure.ingredient_id, structure.amount)
                                   for structure in structures]
    structures_pairs = [(s["ingredient_id"], s["amount"])
                        for s in structures_to_table]
    assert sorted(structures_from_table_pairs) == sorted(structures_pairs)

async def test_get_recipes(session_fill):
    recipes_list = await scripts.get_recipes(session = session_fill)
    needed_sort = sorted([(r["views"], r["time"]) for r in test_recipes],
                         key= lambda x: (-x[0], x[1]))
    assert isinstance(recipes_list, list)
    assert  len(recipes_list) ==  len(test_recipes)
    recipes_from_db = [(recipe.views, recipe.time)
                       for recipe in recipes_list]
    assert recipes_from_db == needed_sort

async def test_get_structures(session_fill):
    structures_from_constants = [(s["recipe_id"], s["ingredient_id"],s["amount"])
                                 for s in test_structures]
    structures_from_db = await scripts.get_structures(session = session_fill)
    structures_from_db_tuples = [(s.recipe_id,
                                  s.ingredient_id,
                                  s.amount) for s in structures_from_db]
    assert sorted(structures_from_db_tuples) == sorted(structures_from_constants)


async def test_get_detail_recipe(session_fill):
    result = await session_fill.scalars(select(models.Recipe.id))
    r_id = result.first()
    q = (select(models.Recipe).
         where(models.Recipe.id == r_id).
         options(selectinload(models.Recipe.structures).
                 selectinload(models.Structure.ingredient)))
    recipe_from_db = await session_fill.scalar(q)
    view_before = recipe_from_db.views
    recipe_from_func = await scripts.get_detail_recipe(session = session_fill,
                                                       recipe_id = r_id)
    structures_before = [(s.ingredient.name, s.amount,s.id)
                         for s in recipe_from_db.structures]
    structures_after = [(i["ingredient_name"], i["amount"], i["structure_id"])
                        for i in recipe_from_func["ingredients"]]
    assert recipe_from_func["views"] - view_before == 1
    assert sorted(structures_before) == sorted(structures_after)
