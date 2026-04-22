from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import load_user_inputs
from .llm_client import OpenAIChatClient
from .planner import MealPlannerWorkflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate weekly meal plans and grocery lists.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/user_inputs.json"),
        help="Path to JSON configuration file.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o",
        help="OpenAI model name.",
    )
    parser.add_argument(
        "--max-passes",
        type=int,
        default=3,
        help="Maximum critique/revision passes.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    params = load_user_inputs(args.config)

    client = OpenAIChatClient(model=args.model)
    workflow = MealPlannerWorkflow(client=client, max_passes=args.max_passes)

    final_plan = workflow.build_plan(params)
    grocery_list = workflow.build_grocery_list(final_plan, params.pantry)

    print("\nFINAL PLAN")
    print(json.dumps(final_plan.model_dump(), indent=2))

    print("\nGROCERY LIST")
    print(json.dumps(grocery_list.model_dump(), indent=2))


if __name__ == "__main__":
    main()
