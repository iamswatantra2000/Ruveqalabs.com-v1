# Ruveqalabs board

Kept by Tina (Scrum Master). Last updated: Fri 18 Dec 2026. Items move only on proof.
Plan: `docs/plans/8d-any-plant.md`. Live board in Notion: https://app.notion.com/p/43ad18d2e3ce81fab135d842e4da0147

## Dates
| Date | What must be true |
|---|---|
| Fri 8 Jan 2027 | Steps 4 to 8 done: three fake plants each take a complaint to a closed 8D |
| Fri 22 Jan 2027 | Elena's gate passed: the first real client file can be uploaded |

## The 8 steps (8D for any plant)
| # | Step | State | Proof |
|---|---|---|---|
| 1 | Fix wrong answers | Completed | `50cefda` |
| 2 | Design parts, lots and machines | Completed | ADR-014 accepted 17 Dec |
| 3 | 8D with no plant data | Completed | `e92030e` |
| 4 | Plant settings (4a time zone, 4b the rest) | Completed | `f5f26f4`, `5608e78` |
| 5 | Match your columns | Completed | `e1c9a1a`, on `origin/main`; plan says live since 18 Dec |
| 6 | Better tracing | **In progress** | Uncommitted: migration `0016_lots_and_machines.py`, `test_lots_and_machines.py`, `test_lot_plant.py`, 32 changed files; a test run was going at 14:03, result not known |
| 7 | Customer-ready 8D | Remaining | |
| 8 | Deadlines and reminders | Remaining | |

## Elena's gate (needed by 22 Jan)
| Item | State |
|---|---|
| Hosting in the client's region | Remaining |
| Daily backups with a tested restore | Remaining: `docs/runbooks/restore.md` is an empty template |
| Error alerts | No update found |
| An admin can replace a lost Employee ID on screen | Built 13 Dec: People screen (`ede27e7`), on `origin/main`; not walked through for the gate yet |
| Office roles need a second check at sign-in (MFA) | Remaining: nothing found in `backend/app`; no design yet |
| Filled-in runbooks | Remaining: the 7 files are still 11-line templates |
| AI test set passing | Remaining: 1 case in `evals/cases`, target 30. Next (Aditi), once the lot-only answer key is committed |

## Now (one per team)
| Team | Now | State |
|---|---|---|
| Developers | Finish step 6, better tracing | In progress, uncommitted |
| MES | Lot-only fake plant and its answer key (`database/seeds/demo_hsg40/`) | In progress: written and matches its generator, not committed. Next: Kavya's walk through step 6 |
| Deployment | Elena's gate: backup and tested restore | Next, not started |
| Architects | Elena's gate: design the second sign-in check | Next, not started |
| Social Media | Stage 0 profile kit, due 28 Dec | Drafted |
| Business | Not needed now | Interviews parked by Swatantra, 18 Dec |

## Waiting on Swatantra
| Since | Decision |
|---|---|
| 18 Dec | Review the LinkedIn profile kit drafts (due 28 Dec) |
| 18 Dec | Look at the new step 6 screen, "most parts share this", before it goes live |

## Parking list (not now)
The plan's "do not build now" list applies. New ideas go here.
- The 5 quality engineer interviews: parked by Swatantra on 18 Dec, no clients yet; he will look at it later.
