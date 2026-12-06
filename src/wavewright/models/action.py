"""Shared decision and transformation action contract."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Action:
    file_id: str
    decision: str
    transform: dict[str, Any] = field(default_factory=dict)
