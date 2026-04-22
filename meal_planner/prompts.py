from __future__ import annotations

import json

from .models import UserInputs, WeeklyPlan

PLAN_SCHEMA = """
{
  "menu": [
    {
      "day": "",
      "dish": "",
      "ingredients": [],
      "calories": 0,
      "est_cost_usd": 0
    }
  ],
  "total_cost": 0
}
""".strip()


def build_draft_plan_prompt(params: UserInputs) -> str:
    return f"""
<instructions>
Your task is to create a {params.days}-day dinner plan
for a family of {params.people} people.

- Assign around {params.daily_calories} calories per person each day.
- Keep your estimated total cost less than or equal to ${params.budget_usd}.
- One or more family members have the following allergies:
  {", ".join(params.allergens) or "none"}.
  Do not include any of these allergens in your plan.
- IMPORTANT: we already have these ingredients on hand:
  {", ".join(params.pantry) or "none"}
  Use as many pantry items as you reasonably can
  while still meeting constraints.
</instructions>

<schema>
Return your answer as pure JSON
(no markdown, no comments)
matching exactly this schema:
{PLAN_SCHEMA}
</schema>
""".strip()


def build_critique_prompt(plan: WeeklyPlan, params: UserInputs) -> str:
    return f"""
<instructions>
Here is the proposed plan (raw JSON):
{plan.model_dump_json()}

Check for rule violations:
1. total_cost must be less than or equal to {params.budget_usd}.
2. Each day's calories must be within ±15% of {params.daily_calories}.
3. None of these allergens may appear: {', '.join(params.allergens) or 'none'}.
4. Every pantry item ({', '.join(params.pantry) or 'none'})
  should appear at least once in the week.

Place any violations inside fixes.
Then think of nice-to-have tweaks and place those inside suggestions.
</instructions>

<schema>
Reply with JSON matching this schema:
{{"fixes": [], "suggestions": []}}
Output only JSON. No markdown, comments, or extra text.
</schema>
""".strip()


def build_revision_prompt(
    plan: WeeklyPlan,
    fixes: list[str],
    suggestions: list[str],
) -> str:
    return f"""
<instructions>
Your task is to apply the following corrections to this meal plan:
{plan.model_dump_json()}

Here are the mandatory fixes:
{json.dumps(fixes)}

Optional but welcome suggestions:
{json.dumps(suggestions)}

Apply every fix. Use suggestions only if they do not break any rules.
Return the updated plan as plain JSON (same schema, no extra text).
</instructions>

<schema>
Return your answer as pure JSON matching exactly this schema:
{PLAN_SCHEMA}
</schema>
""".strip()


def build_grocery_prompt(plan: WeeklyPlan, pantry: list[str]) -> str:
    return f"""
<instructions>
Using the dinner plan below, create a shopping list for one week.
Do not include anything already in the pantry ({', '.join(pantry) or 'none'}).

Output only JSON in this format:
{{"shopping_list":[{{"item":"","estimated_qty":""}}]}}

Plan JSON:
{plan.model_dump_json()}
</instructions>
""".strip()
