"""An NCR for a plant with no data (ADR-014): the lots or serials, the blocked list and the causes
are typed by a person. Pure functions: the service saves what they return.

A typed list is stored in the same `ncrs.containment` as a traced range, with `by_hand` set and no
times, process values or in-house rejects, because nobody measured them."""

from dataclasses import dataclass
from typing import Any

from app.core.errors import AppError
from app.modules.investigation.service import normalise

# Where the pieces are -> the location code a traced range uses for the same thing.
PLACES = {"stock": "STOCK", "customer": "CUST", "scrapped": "SCRAP"}


@dataclass(frozen=True, slots=True)
class Unit:
    """A returned serial or lot. `pieces` is None for a serial, or a lot not counted yet."""

    number: str
    pieces: int | None = None


@dataclass(frozen=True, slots=True)
class Listed:
    number: str
    pieces: int
    place: str


def returned_units(
    unit_kind: str, serials: list[str], lots: list[tuple[str, int | None]], limit: int
) -> list[Unit]:
    if unit_kind == "serial":
        return [Unit(s) for s in normalise(serials)[:limit]]
    units = [Unit(n.strip().upper(), pieces) for n, pieces in lots if n.strip()]
    _no_repeats([u.number for u in units], "is listed twice. Use one row and add the pieces up.")
    return units[:limit]


def _no_repeats(keys: list[str], say: str) -> None:
    seen: set[str] = set()
    for k in keys:
        if k in seen:
            raise AppError(422, "listed_twice", f"{k} {say}")
        seen.add(k)


def blocked(
    unit_kind: str, returned: list[Unit], rows: list[Listed], reason: str
) -> dict[str, Any]:
    """The blocked list as `ncrs.containment`. Everything that came back has to be in it: leaving
    a known bad lot out would let it ship."""
    if len(reason.strip()) < 5:
        raise AppError(422, "reason_needed", f"Say why you chose these {unit_kind}s.")
    rows = [Listed(r.number.strip().upper(), r.pieces, r.place) for r in rows]
    _no_repeats(
        [f"{r.number} ({r.place})" for r in rows],
        "is listed twice. Use one row and add the pieces up.",
    )
    listed: dict[str, int] = {}
    for r in rows:
        listed[r.number] = listed.get(r.number, 0) + r.pieces
    missing = [u.number for u in returned if listed.get(u.number, 0) < (u.pieces or 1)]
    if missing:
        n = missing[0]
        back = next(u.pieces for u in returned if u.number == n)
        raise AppError(
            422,
            "returned_missing",
            f"{n} has {listed[n]} pieces here, but {back} came back."
            if n in listed
            else f"{', '.join(missing[:5])} came back from the customer, so it has to be blocked.",
            {"missing": missing},
        )
    locations: dict[str, int] = {}
    for r in rows:
        locations[PLACES[r.place]] = locations.get(PLACES[r.place], 0) + r.pieces
    numbers = list(listed)
    return {
        "by_hand": True,
        "unit_kind": unit_kind,
        "units": [{"number": r.number, "pieces": r.pieces, "place": r.place} for r in rows],
        "candidate": {
            "id": "by_hand",
            "kind": "by_hand",
            "key": unit_kind,
            "value": "",
            "label": "Entered by hand",
            "reason": reason.strip(),
            "parts": sum(listed.values()),
            "from_ts": None,
            "to_ts": None,
            "first_serial": numbers[0],
            "last_serial": numbers[-1],
            "started_by": None,
            "open_end": False,
        },
        "line": None,
        "returned": sum(u.pieces or 1 for u in returned),
        "parts": sum(listed.values()),
        "out_of_limit": 0,
        "caught_in_house": 0,
        "limits": [],
        "locations": locations,
        "places": {"CUST": "customer", "SCRAP": "scrapped"},
    }


NOUN = {
    "tool": "Tool",
    "material": "Material",
    "person": "Person",
    "method": "Method",
    "setting": "Machine setting",
    "measurement": "Measurement",
    "other": "Something",
}


def change_label(kind: str, before: str | None, after: str, equipment_id: str | None) -> str:
    """ "Tool changed from T1 to T2 on IM-1": the cause as the 8D states it."""
    start = f" from {before}" if before else ""
    where = f" on {equipment_id}" if equipment_id else ""
    return f"{NOUN[kind]} changed{start} to {after}{where}"


def no_findings() -> dict[str, Any]:
    """Findings for an NCR whose causes are typed: nothing was ranked, so there are no counts."""
    return {"by_hand": True, "factors": [], "ruled_out": [], "timeline": []}


def add_factor(findings: dict[str, Any], factor: dict[str, Any]) -> dict[str, Any]:
    """Findings with one more cause from a person: no score and no plant rows."""
    factors = list(findings["factors"])
    taken = [int(f["id"][1:]) for f in factors]
    base: dict[str, Any] = {
        "kind": "person",
        "station": None,
        "score": 0.0,
        "stats": {},
        "evidence": [],
    }
    return {
        **findings,
        "factors": [*factors, {"id": f"F{max(taken, default=0) + 1}"} | base | factor],
    }
