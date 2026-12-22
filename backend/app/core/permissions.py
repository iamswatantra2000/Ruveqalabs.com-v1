"""The fixed role map: 8 roles x 12 actions, exactly as in the spec (Application workflow §13).

Roles are fixed: admins assign people to roles per plant, but no tenant can create roles or
change what a role can do. Changing this map is a product decision; the matrix test in
tests/unit/test_permissions.py pins every cell to the spec and must change with it.

Each cell is DO (Y), VIEW (V) or absent (no access). DO includes VIEW.
"""

from collections.abc import Iterable
from enum import IntEnum, StrEnum


class Role(StrEnum):
    ADMIN = "admin"
    QUALITY_ENGINEER = "quality_engineer"
    QUALITY_HEAD = "quality_head"
    PROCESS_ENGINEER = "process_engineer"
    PRODUCTION_SUPERVISOR = "production_supervisor"
    PLANT_HEAD = "plant_head"
    SUPPLIER_QUALITY_ENGINEER = "supplier_quality_engineer"
    AUDITOR = "auditor"
    # The IT people who build and change the plant's MES processes (D-029). Not in the spec table:
    # Rlabs Studio is theirs alone, and they have nothing in the quality apps.
    MES_ENGINEER = "mes_engineer"


class Action(StrEnum):
    MANAGE_USERS = "manage_users"  # users, plants, master data
    IMPORT_DATA = "import_data"
    RAISE_NCR = "raise_ncr"
    INVESTIGATE_8D = "investigate_8d"  # investigate and draft 8D
    APPROVE_8D = "approve_8d"  # approve and close 8D
    BLOCK_STOCK = "block_stock"  # containment
    ACT_ON_SPC = "act_on_spc"
    APPROVE_PFMEA = "approve_pfmea"
    SIGN_HANDOVER = "sign_handover"
    SUPPLIER_COMPLAINTS = "supplier_complaints"
    ASK_MES = "ask_mes"
    EXPORT_REPORTS = "export_reports"
    EDIT_PROCESS = "edit_process"  # Rlabs Studio, for IT only (D-029)


class Access(IntEnum):
    VIEW = 1
    DO = 2


R, A = Role, Action
Y, V = Access.DO, Access.VIEW
QUALITY_ROLES = tuple(role for role in Role if role is not Role.MES_ENGINEER)

MATRIX: dict[Action, dict[Role, Access]] = {
    A.MANAGE_USERS: {R.ADMIN: Y, R.QUALITY_HEAD: V, R.PLANT_HEAD: V},
    A.IMPORT_DATA: {R.ADMIN: Y, R.QUALITY_ENGINEER: Y, R.QUALITY_HEAD: V},
    A.RAISE_NCR: {role: Y for role in QUALITY_ROLES if role is not R.AUDITOR},
    A.INVESTIGATE_8D: {
        R.QUALITY_ENGINEER: Y,
        R.QUALITY_HEAD: Y,
        R.PROCESS_ENGINEER: V,
        R.PRODUCTION_SUPERVISOR: V,
        R.PLANT_HEAD: V,
        R.SUPPLIER_QUALITY_ENGINEER: V,
        R.AUDITOR: V,
    },
    A.APPROVE_8D: {R.QUALITY_HEAD: Y, R.PLANT_HEAD: V, R.AUDITOR: V},
    A.BLOCK_STOCK: {R.QUALITY_ENGINEER: Y, R.QUALITY_HEAD: Y, R.PLANT_HEAD: Y},
    A.ACT_ON_SPC: {
        R.QUALITY_ENGINEER: Y,
        R.QUALITY_HEAD: Y,
        R.PROCESS_ENGINEER: Y,
        R.PRODUCTION_SUPERVISOR: V,
        R.PLANT_HEAD: V,
        R.AUDITOR: V,
    },
    A.APPROVE_PFMEA: {R.QUALITY_HEAD: Y, R.PROCESS_ENGINEER: V, R.PLANT_HEAD: V, R.AUDITOR: V},
    A.SIGN_HANDOVER: {R.PRODUCTION_SUPERVISOR: Y, R.PLANT_HEAD: V, R.AUDITOR: V},
    A.SUPPLIER_COMPLAINTS: {
        R.QUALITY_ENGINEER: V,
        R.QUALITY_HEAD: Y,
        R.PLANT_HEAD: V,
        R.SUPPLIER_QUALITY_ENGINEER: Y,
        R.AUDITOR: V,
    },
    A.ASK_MES: dict.fromkeys(QUALITY_ROLES, Y),
    A.EXPORT_REPORTS: {role: Y for role in QUALITY_ROLES if role is not R.PRODUCTION_SUPERVISOR},
    A.EDIT_PROCESS: {R.MES_ENGINEER: Y},
}

# Derived rules for things the spec matrix has no row for. Each lists (action, access) pairs;
# a user passes in a plant if any pair is allowed there.

# Who sees NCRs (decided 2026-12-05): anyone who can raise NCRs or at least view 8Ds there.
# Covers all 8 roles: admins raise but have no 8D rights; auditors view 8Ds but don't raise.
VIEW_NCRS: tuple[tuple[Action, Access], ...] = (
    (Action.RAISE_NCR, Access.DO),
    (Action.INVESTIGATE_8D, Access.VIEW),
)


# Who ticks containment tasks (decided 2026-12-08): anyone who may block stock, plus production
# supervisors, who run the floor. Floor PIN sign-in on enrolled tablets arrives with devices.
TICK_CONTAINMENT: tuple[tuple[Action, Access], ...] = (
    (Action.BLOCK_STOCK, Access.DO),
    (Action.SIGN_HANDOVER, Access.DO),
)


def parse_roles(names: Iterable[str]) -> frozenset[Role]:
    """Known roles only. The database constraint already rejects unknown names; this keeps a
    stale or hand-edited value from ever granting anything."""
    known = {r.value for r in Role}
    return frozenset(Role(n) for n in names if n in known)


def access(roles: Iterable[Role], action: Action) -> Access | None:
    """The strongest access any of these roles has for the action, or None."""
    cells = MATRIX[action]
    return max((cells[r] for r in roles if r in cells), default=None)


def allows(roles: Iterable[Role], action: Action, need: Access = Access.DO) -> bool:
    got = access(roles, action)
    return got is not None and got >= need


def permissions(roles: Iterable[Role]) -> dict[Action, Access]:
    """Every action these roles reach, with the strongest access. Feeds /auth/me for the UI."""
    held = frozenset(roles)
    return {a: got for a in Action if (got := access(held, a)) is not None}
