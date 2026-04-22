from __future__ import annotations

from pydantic import BaseModel, Field


class UserInputs(BaseModel):
    people: int = Field(..., ge=1)
    days: int = Field(..., ge=1)
    daily_calories: int = Field(..., ge=500)
    allergens: list[str] = Field(default_factory=list)
    budget_usd: float = Field(..., gt=0)
    pantry: list[str] = Field(default_factory=list)


class MenuItem(BaseModel):
    day: str
    dish: str
    ingredients: list[str]
    calories: int = Field(..., ge=0)
    est_cost_usd: float = Field(..., ge=0)


class WeeklyPlan(BaseModel):
    menu: list[MenuItem]
    total_cost: float = Field(..., ge=0)


class Critique(BaseModel):
    fixes: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class GroceryItem(BaseModel):
    item: str
    estimated_qty: str


class GroceryList(BaseModel):
    shopping_list: list[GroceryItem]
