"""Shared analysis finding contract."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Finding:
    check: str
    status: str
    details: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)
