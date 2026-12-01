"""Berth allocation rules.

A berth request is admissible when the vessel fits the berth's physical
limits and the requested window does not collide with an existing
allocation. Draft and length are held in whole centimetres so that
comparisons never go through binary floating point.
"""

from dataclasses import dataclass

BERTHS = {
    "B1": {"length_cm": 28000, "draft_cm": 1350, "reefer": True},
    "B2": {"length_cm": 21000, "draft_cm": 1100, "reefer": False},
    "B3": {"length_cm": 34000, "draft_cm": 1600, "reefer": True},
}


@dataclass(frozen=True)
class Request:
    vessel: str
    berth: str
    length_cm: int
    draft_cm: int
    start_hour: int
    end_hour: int
    needs_reefer: bool = False


class Rejected(Exception):
    """A request that cannot be allocated, with the reason."""


def _berth(code):
    try:
        return BERTHS[code]
    except KeyError:
        raise Rejected(f"unknown berth {code}") from None


def fits(request):
    """True when the vessel is physically admissible at the berth."""
    berth = _berth(request.berth)
    if request.length_cm > berth["length_cm"]:
        return False
    if request.draft_cm > berth["draft_cm"]:
        return False
    if request.needs_reefer and not berth["reefer"]:
        return False
    return True


def overlaps(a, b):
    """True when two windows at the same berth collide.

    Windows are half-open: a berth freed at 14:00 can be taken at 14:00.
    """
    if a.berth != b.berth:
        return False
    return a.start_hour < b.end_hour and b.start_hour < a.end_hour


def allocate(request, existing):
    """Return the berth code, or raise Rejected with the reason."""
    if request.end_hour <= request.start_hour:
        raise Rejected("window ends before it starts")
    if not fits(request):
        raise Rejected(f"{request.vessel} does not fit {request.berth}")
    for other in existing:
        if overlaps(request, other):
            raise Rejected(f"{request.berth} is held by {other.vessel}")
    return request.berth


def utilisation(allocations):
    """Berth-hours allocated per berth code."""
    out = {}
    for a in allocations:
        out[a.berth] = out.get(a.berth, 0) + (a.end_hour - a.start_hour)
    return out
