# ADR-021: Studio reaches an MES through one adapter with a short, fixed list of actions

- Status: Proposed (Rlabs Studio, task 0.6)
- Date: 22 Dec 2026
- By: Vikram, Sanjay

## Context
Swatantra decided that Studio connects through MCP or another connector and finishes the work itself.
Plants differ: some can host a connector, some only offer web services, some only exchange files. We
don't know yet whether the target tools accept a process from outside.

## Options
1. **Give the AI direct MCP access to the MES.** Quick to show. A wrong or tricked AI could then act.
2. **One adapter used by our code; the AI never holds the connection.** MCP, web services and files are
   three ways to carry the same actions.
3. **Write to the MES database.** Works anywhere, and skips the MES's own checks, rights and support terms.

## Decision
Option 2. `MesAdapter` has these actions and nothing else:

| Action | Changes the MES |
|---|---|
| `capabilities`, `list_processes`, `read_process`, `read_past_parts` | no |
| `import_process(environment, package, approval)` | yes |
| `activate(environment, version, at, approval)` | yes |
| `go_back(environment, version, approval)` | yes |

- **Our code calls the adapter. The AI only produces drafts** and has no tool that reaches the MES.
- Every change carries a key, so a repeat after a lost answer does nothing twice.
- After an import, Studio reads the process back and compares fingerprints. Different means failed.
- `capabilities` says what this MES allows. Studio hides what it can't do.
- Each environment has its own address and its own secret, held in the secret store.
- The connector runs in the plant's network and calls out; nothing opens a way in.
- First: an MCP server in front of Demo MES. Then file exchange. Web services when a client needs them.

## Reason
MCP is a good, public way to carry a fixed list of actions. It is not a safety control by itself; the
fixed list and the approval check (ADR-022) are.

## Consequences
- If a tool accepts no imports, only file exchange remains and a person imports the file. Read-back then
  needs a fresh export.
- One connector per kind of MES to build and support.
- Real connectors need the vendor's documents under the client's licence (D-008).
