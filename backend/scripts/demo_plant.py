"""The demo plant's settings (ADR-015), as rows: what migration 0014 gave the plants that existed
before it. Used by the demo seed and by tests. Fake data."""

import uuid

import psycopg

SERIAL_EXAMPLE, STAFF_ID_EXAMPLE = "BRK220-L3-0047815", "OP114"
DEFECTS = {  # code -> (name, other words files use)
    "CRK-01": ("Crack", ["cracked"]),
    "SCR-02": ("Scratch", []),
    "DIM-03": ("Dimension out of tolerance", ["dimension"]),
    "BUR-04": ("Burr", []),
}
LIMITS = [  # station, parameter, lowest, highest (kN, part BRK-220)
    ("ST10", "press_force", 280, 340),
    ("ST20", "press_force", 160, 195),
    ("ST30", "press_force", 40, 58),
    ("ST40", "marking_force", 0.8, 1.6),
]
LOCATIONS = {"CUST": "customer", "SCRAP": "scrapped"}


def add_settings(conn: psycopg.Connection, tenant_id: uuid.UUID, plant_id: uuid.UUID) -> None:
    """Inside the tenant's context. Leaves settings someone already changed as they are."""
    ids = (tenant_id, plant_id)
    conn.execute(
        "UPDATE plants SET serial_example = coalesce(serial_example, %s), "
        "staff_id_example = coalesce(staff_id_example, %s) WHERE id = %s",
        (SERIAL_EXAMPLE, STAFF_ID_EXAMPLE, plant_id),
    )
    for code, (name, words) in DEFECTS.items():
        conn.execute(
            "INSERT INTO defect_codes (tenant_id, plant_id, code, name, words) "
            "VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
            (*ids, code, name, words),
        )
    for name, meaning in LOCATIONS.items():
        conn.execute(
            "INSERT INTO stock_locations (tenant_id, plant_id, name, meaning) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
            (*ids, name, meaning),
        )
    if conn.execute("SELECT 1 FROM process_limits WHERE plant_id = %s", (plant_id,)).fetchone():
        return
    for station, parameter, low, high in LIMITS:
        conn.execute(
            "INSERT INTO process_limits "
            "(tenant_id, plant_id, part_no, station, parameter, unit, low, high) "
            "VALUES (%s, %s, 'BRK-220', %s, %s, 'kN', %s, %s)",
            (*ids, station, parameter, low, high),
        )
