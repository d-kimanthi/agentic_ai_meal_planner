# Agentic AI Meal Planner

This project demonstrates a simple agentic AI meal planning application that uses an iterative workflow to generate, evaluate, and refine weekly meal plans, and automatically produce a grocery list based on the final meal plan

## What this project does

- Generates a dinner plan constrained by budget, calories, allergens, and pantry inventory.
- Critiques the generated plan against hard constraints and optional improvements.
- Revises the plan iteratively until no more changes are required or max passes are reached.
- Produces a final grocery list from the approved plan.

## Agentic workflow patterns used

### 1) Prompt chaining

The system composes a multi-step chain where each step's output is the next step's input:

1. `draft_plan` → initial weekly plan candidate.
2. `critique_plan` → structured feedback (`fixes`, `suggestions`).
3. `revise_plan` → updated plan using critique.
4. Loop steps 2-3 until convergence or `max_passes`.
5. `build_grocery_list` → shopping list from final plan.

Where implemented:

- `MealPlannerWorkflow.build_plan()` in `meal_planner/planner.py`
- Prompt builders in `meal_planner/prompts.py`

### 2) Evaluative routing

After critique, the workflow evaluates whether to continue revision or terminate:

- If `fixes` and `suggestions` are both empty, the workflow exits early.
- Otherwise, the workflow routes to `revise_plan` and iterates.

This is a classic evaluator loop where the QA output controls execution flow.

Where implemented:

- Conditional branch in `MealPlannerWorkflow.build_plan()` in `meal_planner/planner.py`

### 3) Orchestration

The workflow object coordinates independent responsibilities:

- Prompt generation (`meal_planner/prompts.py`)
- LLM transport (`meal_planner/llm_client.py`)
- Validation of model outputs (`meal_planner/models.py`)
- Iteration policy and control flow (`meal_planner/planner.py`)

This separates policy (what to do next) from mechanism (how to call the model).

### 4) Structured generation + validation

The prompts enforce JSON output contracts, and Pydantic enforces schema checks.
This reduces downstream parsing errors and makes failures explicit.

Where implemented:

- JSON contract prompts in `meal_planner/prompts.py`
- Pydantic models in `meal_planner/models.py`

## End-to-end workflow details

### Input stage

The CLI loads user configuration from JSON, including:

- household size
- number of days
- target daily calories
- allergens
- budget
- pantry items

Source:

- `config/user_inputs.json`
- Loader: `meal_planner/config.py`

### Planning stage (Draft)

`draft_plan()` asks the model to produce a weekly dinner plan under all constraints,
with strict JSON output matching the weekly plan schema.

### Evaluation stage (Critique)

`critique_plan()` checks for:

- budget violations
- calorie deviation by day
- allergen violations
- pantry usage coverage

The model returns:

- `fixes`: mandatory corrections
- `suggestions`: optional optimizations

### Revision stage

`revise_plan()` applies mandatory `fixes` and selectively applies `suggestions`.
This stage preserves schema while improving compliance/quality.

### Convergence loop

`build_plan()` repeats critique + revision for up to `max_passes`.
It exits early when critique is empty, producing a stable final plan.

### Post-processing stage

`build_grocery_list()` generates shopping items from final plan ingredients,
excluding items already present in the pantry.

## Structure

- `meal_planner/models.py`: Domain models and validation.
- `meal_planner/prompts.py`: Prompt builders.
- `meal_planner/llm_client.py`: OpenAI chat client wrapper.
- `meal_planner/planner.py`: Core workflow class.
- `meal_planner/config.py`: JSON config loader.
- `meal_planner/cli.py`: Command-line interface.
- `config/user_inputs.json`: Input payload.

## Design decisions

- **OOP orchestration**: `MealPlannerWorkflow` centralizes state-light control logic.
- **Typed contracts**: Pydantic models define clear request/response schemas.
- **Separation of concerns**: Prompt text is decoupled from client transport and CLI.
- **Config-driven execution**: Runtime behavior is controlled through JSON + CLI flags.
- **Deterministic control loop**: bounded iterations via `max_passes` prevent runaway loops.

## Extending the project

Common next improvements:

- Add unit tests for prompt builders and workflow branching.
- Add retry/error-handling policy for transient LLM failures.
- Add logging/trace IDs for observability across iteration passes.
- Add support for multiple meal types (breakfast/lunch/dinner) via strategy classes.
- Add stricter validation rules (e.g., unique days, min ingredient counts).

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Set your OpenAI API key:
   - `export OPENAI_API_KEY="your-key"`

## Run

- Module style: `python main.py --config config/user_inputs.json`
- CLI script (after install): `meal-planner --config config/user_inputs.json`

Optional flags:

- `--model gpt-4o`
- `--max-passes 3`
