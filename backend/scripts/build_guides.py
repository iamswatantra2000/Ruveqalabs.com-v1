"""Writes the published guides as short plain sections for the Quality agent (ADR-017).

The guides live in the website (frontend/content/docs); the backend is deployed without it, so it
carries this copy. Run it after changing a guide; a test fails when the copy is out of date.

    cd backend && uv run python -m scripts.build_guides
"""

import json
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "frontend/content/docs"
OUT = Path(__file__).resolve().parents[1] / "app/modules/ask/guides.json"
LONGEST = 1800


def _slug(heading: str) -> str:
    """The anchor the website gives a heading (github-slugger)."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def _plain(text: str) -> str:
    text = re.sub(r"<Figure.*?/>", " ", text, flags=re.DOTALL)
    text = re.sub(r"\{/\*.*?\*/\}|<[^>]+>", "", text, flags=re.DOTALL)
    text = re.sub(r"!?\[([^\]!]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"> \[!\w+\]", "", text)
    text = re.sub(r"[*`>|#]|^[-: ]+$", " ", text, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", text).strip()


def _cut(text: str) -> str:
    if len(text) <= LONGEST:
        return text
    return text[:LONGEST].rsplit(". ", 1)[0] + "."


def sections(page: Path) -> list[dict[str, str]]:
    raw = page.read_text()
    _, front, body = raw.split("---\n", 2)
    if not re.search(r"^status: published$", front, re.MULTILINE):
        return []
    found = re.search(r"^title: (.+)$", front, re.MULTILINE)
    title = found.group(1).strip().strip('"') if found else page.stem
    path = page.relative_to(DOCS).with_suffix("").as_posix()

    def one(heading: str, anchor: str, text: str) -> dict[str, str]:
        return {"page": path, "title": title, "heading": heading, "anchor": anchor, "text": text}

    entry = re.compile(r'<Entry id="([^"]+)" term="([^"]+)">(.*?)</Entry>', re.DOTALL)
    out = [one(t, i, _cut(_plain(x))) for i, t, x in entry.findall(body)]
    body = entry.sub("", body)
    part = re.compile(r'<Part id="[^"]+" title="([^"]+)">(.*?)</Part>', re.DOTALL)
    for chunk in re.split(r"^## ", body, flags=re.MULTILINE)[1:]:
        heading, _, text = chunk.partition("\n")
        heading = _plain(heading)
        if heading == "Further reading":
            continue
        out += [one(t, _slug(heading), _cut(_plain(x))) for t, x in part.findall(text)]
        if len(rest := _plain(part.sub("", text))) > 40:
            out.append(one(heading, _slug(heading), _cut(rest)))
    return out


def build() -> str:
    every = [s for page in sorted(DOCS.rglob("*.mdx")) for s in sections(page)]
    return json.dumps(every, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    OUT.write_text(build())
    print(f"{len(json.loads(OUT.read_text()))} sections written to {OUT.name}")
