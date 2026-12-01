import pytest

from kestrel.rules import Rejected, Request, allocate, fits, overlaps, utilisation


def req(**kw):
    base = dict(
        vessel="Kestrel",
        berth="B1",
        length_cm=24000,
        draft_cm=1200,
        start_hour=8,
        end_hour=14,
    )
    base.update(kw)
    return Request(**base)


def test_fits_within_limits():
    assert fits(req()) is True


def test_too_long_does_not_fit():
    assert fits(req(berth="B2", length_cm=24000)) is False


def test_too_deep_does_not_fit():
    assert fits(req(berth="B2", draft_cm=1200)) is False


def test_reefer_requirement_excludes_b2():
    assert fits(req(berth="B2", length_cm=18000, draft_cm=900, needs_reefer=True)) is False


def test_windows_are_half_open():
    morning = req(start_hour=8, end_hour=14)
    afternoon = req(vessel="Merlin", start_hour=14, end_hour=18)
    assert overlaps(morning, afternoon) is False


def test_overlapping_windows_collide():
    morning = req(start_hour=8, end_hour=14)
    midday = req(vessel="Merlin", start_hour=13, end_hour=18)
    assert overlaps(morning, midday) is True


def test_allocate_returns_berth():
    assert allocate(req(), []) == "B1"


def test_allocate_rejects_held_berth():
    held = req(vessel="Merlin", start_hour=10, end_hour=16)
    with pytest.raises(Rejected, match="held by Merlin"):
        allocate(req(), [held])


def test_allocate_rejects_inverted_window():
    with pytest.raises(Rejected, match="ends before it starts"):
        allocate(req(start_hour=14, end_hour=14), [])


def test_utilisation_sums_berth_hours():
    allocations = [
        req(start_hour=8, end_hour=14),
        req(vessel="Merlin", start_hour=14, end_hour=18),
        req(vessel="Osprey", berth="B3", start_hour=6, end_hour=12),
    ]
    assert utilisation(allocations) == {"B1": 10, "B3": 6}
