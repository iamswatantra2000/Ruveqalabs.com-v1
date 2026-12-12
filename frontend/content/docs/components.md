# Interactive docs components — content spec

What each MDX component in the Docs tab must do, written for the Design Squad (layout)
and the Dev Squad (code). Content authors use them as shown in each example. Not a page.

Shared rules for every component:

- **Works without sign-in.** Visitors get the full experience. Progress and answers are
  stored in the browser (`localStorage`, wrapped so a blocked store never breaks the page);
  for signed-in users they are also saved to the account.
- **Readable without JavaScript.** The text inside a component is plain content first, so
  search, print and screen readers get the whole page.
- **Signal only.** Semantic tokens; Iris violet only where AI is involved; status colours
  only for right/wrong; meaning never carried by colour alone (always an icon or word too).
- **Keyboard and touch.** Floor tablets: 48 px targets in floor mode. Every control is
  reachable by keyboard, with visible focus.
- **Measured.** Each interaction sends an anonymous event (page, component, action), so we
  can see which pages confuse people. No personal data in events.

---

> Removed 2026-12-12 (Docs v2, decisions.md): Quiz, Steps, TryIt, RoleTabs, Playground and Next. Docs are simple pages.

## `<Term>` — hover definitions

```mdx
An <Term id="ncr">NCR</Term> records a defect so the team can act on it.
```

- Hover (laptop) or tap (tablet) shows the glossary definition from
  `reference/glossary.mdx`, plus a link to the full entry.
- The `id` must exist in the glossary; the build fails on an unknown id.
- Mark only the first use of a term on a page.
- Glossary entries are written in `reference/glossary.mdx` as
  `<Entry id="ncr" term="NCR (nonconformance report)">definition</Entry>`; on the glossary
  page each entry renders as a heading with an anchor (`#ncr`) and its definition.

## `<Diagram>` — diagrams you can click

```mdx
<Diagram name="8d-steps">
  <Part id="d0" title="D0 · Plan">…Markdown…</Part>
  <Part id="d1" title="D1 · Establish a team">…Markdown…</Part>
</Diagram>
```

- The picture is an SVG from `components/docs/diagrams/`, built with Signal tokens. The
  words live in the page as `<Part>` children, so writers edit content without touching code.
- Each part of the picture is a button matching a `<Part id>`; selecting it shows that
  part's content beside the diagram (below it on narrow screens) and highlights the part.
  The first part is selected on load; arrow keys move between parts.
- Without JavaScript, and for screen readers, the parts render as a plain list of
  headings and text, in order.

`8d-steps` layout: D0 to D8 as nine connected steps in order, with three groups marked
under them: **Understand** (D0–D2), **Protect** (D3), **Solve and prevent** (D4–D8). D3
is drawn as a side branch to show containment runs alongside the root-cause work, not
instead of it.

`fishbone` layout: the problem box (`head`) on the right; a horizontal spine to it; six
bones, three above and three below, angled towards the head: People, Machine, Material
(top), Method, Measurement, Environment (bottom). Each bone's `<Part>` text shows beside
the diagram when selected. Part ids: `head`, `people`, `machine`, `material`, `method`,
`measurement`, `environment`.

`genealogy-trace` layout: a small family tree. On the left, two material lots and a
component lot feed into a row of finished parts (serials); on the right, the parts go to
three places: plant, warehouse, customer. Selecting `backward` highlights one part and
the path back to its lots and stations; selecting `forward` highlights one lot and every
part and place it reaches. Part ids: `backward`, `forward`.

`isa95-levels` layout: five stacked bands, Level 4 at the top to Level 0 at the bottom,
each with its level number and name. Two arrows on the right between Level 4 and Level 3:
down "plans and orders", up "results and material used"; one arrow up from Level 2 to
Level 3: "counts, values, alarms". A Ruveqalabs box beside Level 3 with a one-way arrow
from Level 3 to it labelled "reads exports", to show it never writes down. Part ids:
`l4`, `l3`, `l2`, `l1`, `l0`.

Diagrams needed first: `8d-steps` (D0–D8), `ncr-lifecycle` (Draft → Closed with the two
loops), `isa95-levels` (Level 0–4), `genealogy-trace` (forward and backward).

## `<Feedback />` — was this helpful?

- Added to the foot of every page by the layout; authors don't write it.
- **Yes** / **No**; after **No**, an optional comment box ("What were you looking for?").
- Results go to a docs-feedback list the docs owner reviews weekly.

## Later (P2)

- **Ask the docs:** a search box that answers questions in plain words from these pages,
  with a link to each page it used. Marked as AI (Iris), and says so plainly when the docs
  don't cover a question. Same rules as the product's AI: cited, never guessing.
- **Academy progress page:** paths, lessons done, quiz scores, and a completion badge per path.
