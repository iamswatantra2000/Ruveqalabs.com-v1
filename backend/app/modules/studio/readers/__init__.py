"""Readers: a plant's process file in, stations as graphs out. One module per format."""

from app.modules.studio.graph import Station
from app.modules.studio.readers import demo_mes


def read(data: bytes) -> list[Station]:
    """Every station in the file. Raises AppError in plain words when it can't be read."""
    return demo_mes.read(data)
