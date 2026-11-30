from typing import Any

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.ext.associationproxy import AssociationProxy, association_proxy
from sqlalchemy.orm import (DeclarativeBase,
                            Mapped,
                            mapped_column,
                            relationship)


class Base(DeclarativeBase):
    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Recipe(Base):
    __tablename__ = "recipes"
    id:Mapped[int] = mapped_column(Integer,
                                   primary_key=True,
                                   autoincrement=True)
    title: Mapped[str] = mapped_column(Text,
                                       nullable=False)
    views:Mapped[int] = mapped_column(Integer,
                                      nullable=False,
                                      default=0,
                                      server_default="0")
    time:Mapped[int] = mapped_column(Integer,
                                     nullable=False)
    description: Mapped[str] = mapped_column(Text,
                                             nullable=False)
    structures: Mapped[list["Structure"]] = relationship("Structure",
                                                         back_populates="recipe",
                                                         cascade="all, delete-orphan",
                                                         lazy="selectin")
    ingredients: AssociationProxy[Any] = association_proxy("structures", "ingredient")

class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(Integer,
                                    primary_key=True,
                                    autoincrement=True)
    name: Mapped[str] = mapped_column(Text,
                                      nullable=False)
    structures: Mapped[list["Structure"]] = relationship("Structure",
                                                         back_populates="ingredient",
                                                         cascade="save-update",
                                                         lazy="selectin")
    recipes: AssociationProxy[Any] = association_proxy("structures", "recipe")

class Structure(Base):
    __tablename__ = "structures"
    id: Mapped[int] = mapped_column(Integer,
                                    primary_key=True,
                                    autoincrement=True)
    recipe_id: Mapped[int] = mapped_column(Integer,
                                           ForeignKey(column="recipes.id", ondelete= "CASCADE"),
                                           nullable=False)
    ingredient_id: Mapped[int] = mapped_column(Integer,
                                             ForeignKey(column="ingredients.id",
                                                        ondelete="NO ACTION"),
                                             nullable=False)
    amount: Mapped[str] = mapped_column(Text,
                                        nullable=False)

    ingredient:Mapped["Ingredient"] = relationship("Ingredient",
                                                   back_populates="structures",
                                                   cascade="save-update",
                                                   lazy="joined")
    recipe: Mapped["Recipe"] = relationship("Recipe",
                                            back_populates="structures",
                                            cascade="save-update",
                                            lazy="joined")

