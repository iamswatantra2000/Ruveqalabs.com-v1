"""T0.7: the role map is exactly the spec's permissions matrix (Application workflow §13)."""

import pytest

from app.core.permissions import (
    MATRIX,
    Access,
    Action,
    Role,
    access,
    allows,
    parse_roles,
    permissions,
)

# Copied from the spec table. Y = can do, V = view only, - = no access.
# Columns: Admin, QE, Quality head, Process eng., Supervisor, Plant head, SQE, Auditor; then
# MES engineer (IT), our own addition: Rlabs Studio and nothing else (D-029).
COLUMNS = (
    Role.ADMIN,
    Role.QUALITY_ENGINEER,
    Role.QUALITY_HEAD,
    Role.PROCESS_ENGINEER,
    Role.PRODUCTION_SUPERVISOR,
    Role.PLANT_HEAD,
    Role.SUPPLIER_QUALITY_ENGINEER,
    Role.AUDITOR,
    Role.MES_ENGINEER,
)
SPEC = {
    Action.MANAGE_USERS:        "Y - V - - V - - -",
    Action.IMPORT_DATA:         "Y Y V - - - - - -",
    Action.RAISE_NCR:           "Y Y Y Y Y Y Y - -",
    Action.INVESTIGATE_8D:      "- Y Y V V V V V -",
    Action.APPROVE_8D:          "- - Y - - V - V -",
    Action.BLOCK_STOCK:         "- Y Y - - Y - - -",
    Action.ACT_ON_SPC:          "- Y Y Y V V - V -",
    Action.APPROVE_PFMEA:       "- - Y V - V - V -",
    Action.SIGN_HANDOVER:       "- - - - Y V - V -",
    Action.SUPPLIER_COMPLAINTS: "- V Y - - V Y V -",
    Action.ASK_MES:             "Y Y Y Y Y Y Y Y -",
    Action.EXPORT_REPORTS:      "Y Y Y Y - Y Y Y -",
    Action.EDIT_PROCESS:        "- - - - - - - - Y",  # not in the spec table
}  # fmt: skip
CELL = {"Y": Access.DO, "V": Access.VIEW, "-": None}


def test_there_are_9_roles_and_13_actions() -> None:
    assert len(Role) == 9 and set(COLUMNS) == set(Role)
    assert set(SPEC) == set(MATRIX) == set(Action) and len(Action) == 13


@pytest.mark.parametrize("action", list(Action))
def test_every_cell_matches_the_spec(action: Action) -> None:
    expected = dict(zip(COLUMNS, (CELL[c] for c in SPEC[action].split()), strict=True))
    actual = {role: MATRIX[action].get(role) for role in COLUMNS}
    assert actual == expected


def test_do_includes_view_and_view_is_not_do() -> None:
    qe, auditor = {Role.QUALITY_ENGINEER}, {Role.AUDITOR}
    assert allows(qe, Action.INVESTIGATE_8D, Access.VIEW)
    assert allows(auditor, Action.INVESTIGATE_8D, Access.VIEW)
    assert not allows(auditor, Action.INVESTIGATE_8D)  # DO is the default need
    assert not allows(qe, Action.APPROVE_8D, Access.VIEW)


def test_several_roles_take_the_strongest_access() -> None:
    # Small plant: quality head also does SQE work (spec §1).
    roles = {Role.SUPPLIER_QUALITY_ENGINEER, Role.AUDITOR}
    assert access(roles, Action.SUPPLIER_COMPLAINTS) is Access.DO
    assert access(roles, Action.APPROVE_8D) is Access.VIEW
    assert access(set(), Action.ASK_MES) is None


def test_unknown_role_names_grant_nothing() -> None:
    assert parse_roles(["quality_engineer", "superuser", "ADMIN", ""]) == {Role.QUALITY_ENGINEER}
    assert permissions(parse_roles(["superuser"])) == {}


def test_permissions_lists_only_reachable_actions() -> None:
    assert permissions({Role.AUDITOR}) == {
        Action.INVESTIGATE_8D: Access.VIEW,
        Action.APPROVE_8D: Access.VIEW,
        Action.ACT_ON_SPC: Access.VIEW,
        Action.APPROVE_PFMEA: Access.VIEW,
        Action.SIGN_HANDOVER: Access.VIEW,
        Action.SUPPLIER_COMPLAINTS: Access.VIEW,
        Action.ASK_MES: Access.DO,
        Action.EXPORT_REPORTS: Access.DO,
    }
