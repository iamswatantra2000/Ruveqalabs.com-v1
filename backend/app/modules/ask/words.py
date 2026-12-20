"""How an answer reads. Every sentence is written here or in service.py, never by an AI."""

from datetime import date
from typing import Any

from app.modules.mesdata import service as mesdata


def count(n: int, one: str) -> str:
    return f"{n:,} {one}{'' if n == 1 else 's'}"


def names(some: list[str], many: str) -> str:
    """ "M-191", "M-191 and M-205", or "7 lots" when a list would be too long to read."""
    if len(some) > 3:
        return count(len(some), many.removesuffix("s"))
    return " and ".join([", ".join(some[:-1]), some[-1]] if len(some) > 1 else some)


def label(name: str) -> str:
    """The plant's own word as a label: "COIL" is "Coil", "press_force" is "Press force"."""
    text = " ".join(name.replace("_", " ").split())
    text = text.lower() if text.isupper() else text
    return text[:1].upper() + text[1:]


def day(d: date, year: int | None) -> str:
    """ "21 November", with the year when it isn't the year of the plant's newest data."""
    return f"{d.day} {d:%B}" + ("" if d.year == year else f" {d.year}")


def period(first: date | None, last: date | None, year: int | None) -> str:
    """ " on 21 November", " since 20 November", "" for any day. Starts with a space."""
    if first and last:
        if first == last:
            return f" on {day(first, year)}"
        same = (first.year, first.month) == (last.year, last.month)
        return f" from {first.day if same else day(first, year)} to {day(last, year)}"
    if first:
        return f" since {day(first, year)}"
    return f" up to {day(last, year)}" if last else ""


def rows(some: list[int]) -> str:
    """ "row 4,326", "rows 182–183" when they follow each other, else "rows 4, 9"."""
    some = sorted(set(some))
    if len(some) == 1:
        return f"row {some[0]:,}"
    if some[-1] - some[0] == len(some) - 1:
        return f"rows {some[0]:,}–{some[-1]:,}"
    return "rows " + ", ".join(f"{r:,}" for r in some)


def with_customer(found: mesdata.UnitsFound, meaning: dict[str, str | None]) -> str | None:
    """It says nothing is with the customer only when every place is known."""
    out = sum(p.pieces for p in found.places if meaning.get(p.location or "") == "customer")
    if out == found.pieces:
        return "It is with the customer." if out == 1 else "All are with the customer."
    if out:
        return f"{out:,} {'is' if out == 1 else 'are'} with the customer."
    sure = all(p.location and meaning[p.location] for p in found.places)
    return "None are with the customer." if sure and found.pieces > 1 else None


def swapped(out: str | None, into: str | None) -> str | None:
    if out and out == into:
        return f"{out} came out and went back in."
    if out and into:
        return f"{out} came out and {into} went in."
    return f"{into} went in." if into else f"{out} came out." if out else None


def defect(code: str, name: str | None) -> str:
    return f"{name}, {code}" if name else code


def measured(value: dict[str, Any], *, named: bool) -> tuple[str, bool]:
    """ "195.4 kN, limit 195", and whether it is outside the plant's limits."""
    n, low, high = value["value"], value["lsl"], value["usl"]
    text = f"{n:g} {value['unit']}" if value["unit"] else f"{n:g}"
    if named:
        text = f"{label(value['parameter'])} {text}"
    broken = high if high is not None and n > high else low if low is not None and n < low else None
    return (text, False) if broken is None else (f"{text}, limit {broken:g}", True)
