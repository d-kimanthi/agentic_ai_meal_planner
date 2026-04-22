from __future__ import annotations

import json
from pathlib import Path

from .models import UserInputs

DEFAULT_CONFIG_PATH = Path("config/user_inputs.json")


def load_user_inputs(config_path: Path | None = None) -> UserInputs:
    source_path = config_path or DEFAULT_CONFIG_PATH
    with source_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return UserInputs.model_validate(payload)
