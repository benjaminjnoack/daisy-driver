"""What Daisy Driver's tests start from (flowerbox/docs/testing.md)."""

import pytest


@pytest.fixture
def baseline():
    """Wet only, clean, EQ flat, level matching on, vol on matched: the settings
    of the drive sweeps in STATUS.md, with the drive at 0."""
    return {"fx": "on", "midf": "1160", "match": "on", "vol": "matched",
            "level": 0.5, "mix": 1.0, "drive": 0.0, "tight": 0.0, "mid": 0.5, "tone": 1.0}
