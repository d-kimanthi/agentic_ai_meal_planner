from __future__ import annotations

from .llm_client import OpenAIChatClient
from .models import Critique, GroceryList, UserInputs, WeeklyPlan
from .prompts import (
    build_critique_prompt,
    build_draft_plan_prompt,
    build_grocery_prompt,
    build_revision_prompt,
)


class MealPlannerWorkflow:
    def __init__(self, client: OpenAIChatClient, max_passes: int = 3) -> None:
        self._client = client
        self._max_passes = max_passes

    def draft_plan(self, params: UserInputs) -> WeeklyPlan:
        system_prompt = (
            "You are a registered dietician who writes weekly dinner plans. "
            "Output only valid JSON."
        )
        raw = self._client.get_json_completion(
            system_prompt=system_prompt,
            user_prompt=build_draft_plan_prompt(params),
        )
        return WeeklyPlan.model_validate(raw)

    def critique_plan(self, plan: WeeklyPlan, params: UserInputs) -> Critique:
        system_prompt = (
            "You are a stern dietary QA inspector. " "Output only valid JSON."
        )
        raw = self._client.get_json_completion(
            system_prompt=system_prompt,
            user_prompt=build_critique_prompt(plan, params),
        )
        return Critique.model_validate(raw)

    def revise_plan(
        self,
        plan: WeeklyPlan,
        fixes: list[str],
        suggestions: list[str],
    ) -> WeeklyPlan:
        system_prompt = (
            "You are a senior meal planner applying corrections. "
            "Output only valid JSON."
        )
        raw = self._client.get_json_completion(
            system_prompt=system_prompt,
            user_prompt=build_revision_prompt(plan, fixes, suggestions),
        )
        return WeeklyPlan.model_validate(raw)

    def build_grocery_list(
        self,
        plan: WeeklyPlan,
        pantry: list[str],
    ) -> GroceryList:
        system_prompt = (
            "You are a helpful kitchen assistant. " "Output only valid JSON."
        )
        raw = self._client.get_json_completion(
            system_prompt=system_prompt,
            user_prompt=build_grocery_prompt(plan, pantry),
        )
        return GroceryList.model_validate(raw)

    def build_plan(self, params: UserInputs) -> WeeklyPlan:
        plan = self.draft_plan(params)

        for _ in range(self._max_passes):
            critique = self.critique_plan(plan, params)
            if not critique.fixes and not critique.suggestions:
                break
            plan = self.revise_plan(plan, critique.fixes, critique.suggestions)

        return plan
