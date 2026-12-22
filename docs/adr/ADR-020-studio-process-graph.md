# ADR-020: Studio keeps every process as one typed graph

- Status: Proposed (Rlabs Studio, task 0.6)
- Date: 22 Dec 2026
- By: Vikram, with Priya and Sara

## Context
Plants describe processes in different files and tools. Explain, Compare, the checks, the replay and
the AI all need to read the same thing. Values that pass quietly between steps are what makes old
processes hard to understand.

## Options
1. **Work on the plant's own file directly.** Nothing is lost, but every feature must know every format.
2. **Turn every file into one graph of our own.** One reader per format; everything else is written once.
3. **Use a public diagram standard (BPMN) inside.** Many tools read it, but it has no measurements,
   limits, holds or releases, so we would add our own parts to it anyway.

## Decision
Option 2. A process version is a graph: **values** (name, type), **steps** (kind, settings, which values
it reads and writes) and **links** (from, to, when).
- Step kinds: scan, read, check, screen, send, machine, hold, release, code.
- A version never changes after saving. An edit makes a new version.
- Each version has a **fingerprint** (SHA-256 of its sorted content). Same content, same fingerprint.
- What a reader doesn't understand is kept and shown as "not read". It is never dropped quietly.
- The original file is kept in object storage.
- Files are read as hostile: size limit, no outside entities, no expansion bombs.
- **Code steps** use a small language of our own: this station's values, comparisons, arithmetic,
  if and else. No files, network, database or loops. It is parsed, never run as Python.
- **Queries** are named and belong to the plant ("torque by serial"). Studio may point to one, not write
  a new one.

## Reason
One graph means one set of checks and one replay, so a second MES costs one reader, not a new product.

## Consequences
- A plant with free SQL or custom code inside its steps will see those parts as "not read". For such
  steps Compare must say "can't be proven", never "same".
- Writing back needs a writer per format too, and a round-trip test: read, write, read gives the same
  fingerprint.
- `demo-mes/1` is our own format. A real format may force changes here before the pilot.
