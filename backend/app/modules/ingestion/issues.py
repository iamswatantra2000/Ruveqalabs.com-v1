"""One finding about an uploaded file, at file, sheet or cell level."""

from dataclasses import asdict, dataclass
from typing import Any, Literal

Level = Literal["error", "warning", "info"]


@dataclass(frozen=True, slots=True)
class Issue:
    level: Level
    code: str
    message: str
    sheet: str | None = None
    row: int | None = None  # Excel row number, as the plant sees it
    column: str | None = None
    value: Any = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        v = d["value"]
        d["value"] = v if v is None or isinstance(v, int | float | str | bool) else str(v)
        return d
