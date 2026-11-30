from fastapi.routing import APIRoute
from test_constants import test_recipes, test_structures

from db_config import ingredients_list


async def test_response_model_exists(app1):
    for route in app1.routes:
        if isinstance(route, APIRoute):
            assert route.response_model is not None

async def test_http_get_ingredients(client):
    response = await client.get("/ingredients")
    data = response.json()
    assert response.status_code == 200
    assert sorted(ingredients_list) == sorted([d["name"] for d in data])

async def test_http_get_structures(client):
    response = await client.get("/structures")
    data = response.json()
    assert response.status_code == 200
    structures_tuples = [(s["recipe_id"],
                          s["ingredient_id"],
                          s["amount"]) for s in test_structures]
    data_tuples = [(d["recipe_id"],
                    d["ingredient_id"],
                    d["amount"]) for d in data]
    assert  sorted(structures_tuples) == sorted(data_tuples)

async def test_http_get_recipes(client):
    response = await client.get("/recipes")
    data = response.json()
    assert response.status_code == 200
    for d in data:
        assert d.get("views") is not None
        assert d.get("id") is not None
    recipes_tuples = [(r["time"],
                      r["title"]) for r in test_recipes]
    data_tuples = [(d["time"],
                    d["title"]) for d in data]
    assert sorted(data_tuples) == sorted(recipes_tuples)

async def test_http_get_recipe_real_id(client):
    response_1 = await client.get("/recipes/1")
    data_1 = response_1.json()
    view_1 = data_1["views"]
    data_1_tuple = (data_1["title"],data_1["time"], data_1["description"])
    recipes_tuples = [(r["title"],
                      r["time"],
                       r["description"]) for r in test_recipes]
    assert response_1.status_code == 200
    assert data_1_tuple in recipes_tuples
    response_2 = await client.get("/recipes/1")
    data_2 = response_2.json()
    view_2 = data_2["views"]
    assert view_2 - view_1 == 1

async def test_http_get_recipe_unreal_id(client):
    unreal_id = len(test_recipes)+1
    response = await client.get(f"/recipes/{unreal_id}")
    data = response.json()
    assert response.status_code == 404
    assert data["detail"] == f"No recipe with id {unreal_id}"

async def test_http_create_recipe_real_ingredient(client):
    total_ingredients = len(ingredients_list)
    new_recipe = {"description": "kjbiugygcj",
                  "title": "new test recipe",
                  "time": 60}
    adding_structures = [{"ingredient_id": 1,
                       "amount":"oih;iuhkjkl"},
                      {"ingredient_id": total_ingredients -1,
                       "amount": "jjnuiiguyg"}]
    new_recipe["structures"] = adding_structures
    response = await client.post("/recipes",json=new_recipe)
    data  = response.json()
    assert response.status_code == 201
    assert data["time"] == new_recipe["time"]
    assert data["title"] == new_recipe["title"]
    assert data["id"] > len(test_recipes)
    assert data["views"] == 0

async def test_http_create_recipe_unreal_ingredient(client):
    total_ingredients = len(ingredients_list)
    new_recipe = {"description": "kjbiugygcj",
                  "title": "new test recipe",
                  "time": 60}
    adding_structures = [{"ingredient_id": 1,
                       "amount":"oih;iuhkjkl"},
                      {"ingredient_id": total_ingredients -1,
                       "amount": "jjnuiiguyg"}]
    adding_structures.append({"ingredient_id": total_ingredients + 1,
                           "amount": "uhyftrdf"})
    miss_ingr = [total_ingredients + 1]
    new_recipe["structures"] = adding_structures
    response = await client.post("/recipes",json=new_recipe)
    data  = response.json()
    assert response.status_code == 422
    assert data["detail"] == f"Ingredients with ids {sorted(miss_ingr)} do not exist"



