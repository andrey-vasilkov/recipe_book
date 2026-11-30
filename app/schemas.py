from pydantic import BaseModel, ConfigDict, Field


class BaseRecipe(BaseModel):
    title:str = Field(description="Dish name",
                      min_length=1)
    time:int = Field(description="Time of preparing dish in minutes",
                     examples=[30, 55],
                     ge = 1)

class BaseStructure(BaseModel):
    amount: str = Field(description="Amount of ingredient",
                        examples=["200 gr", "about 2 or 3 pieces"],
                        min_length=1)

class StructureIn(BaseStructure):
    ingredient_id: int = Field(description="Id from table ingredients",
                               ge = 1)

class RecipeIn(BaseRecipe):
    description:str=Field(description="Description of recipe",
                          min_length=5)
    structures: list[StructureIn] = Field(min_length=1,
                                          description="List of ingredient's ids and each amount")

class StructureOut(BaseStructure):
    id: int = Field(description="Structure's id",
                    ge=1,
                    examples=[2,8])
    recipe_id:int = Field(description="Recipe's id",
                    examples=[1,4])
    ingredient_id: int = Field(description="Id from table ingredients",
                               ge=1)
    model_config = ConfigDict(from_attributes=True)

class RecipeShortOut(BaseRecipe):
    id: int = Field(description="Recipe's id",
                    examples=[1,4])
    views: int = Field(description="Count of detail view this recipe")

    model_config = ConfigDict(from_attributes=True)

class StructureShortOut(BaseStructure):
    ingredient_name:str = Field(description="Ingredient's name",
                                min_length=1,
                                examples=["salt", "meat"])
    structure_id:int = Field(description="Structure,s id",
                             ge = 1,
                             examples=[1,5])


class RecipeDetailOut(BaseRecipe):
    id: int = Field(description="Recipe's id",
                    ge = 1)
    description:str=Field(description="Description of recipe",
                          min_length=5)
    views: int = Field(description="Count of detail view this recipe")
    ingredients: list[StructureShortOut] = Field(description="List of ingredients, amount"
                                                             "and structure's id",
                                                 min_length=1)

class IngredientsOut(BaseModel):
    id: int = Field(description="Ingredient's id",
                    ge=1)
    name: str = Field(description="Ingredient's name",
                      min_length=1)

    model_config = ConfigDict(from_attributes=True)









