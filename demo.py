"""Trace a fictional park inventory request through a revision and a check."""

from dataclasses import dataclass, replace
from hashlib import sha256
from json import dumps


@dataclass(frozen=True)
class Inventory:
    signs: tuple[tuple[str, int], ...]

    @property
    def revision(self) -> str:
        contents = dumps(sorted(self.signs), separators=(",", ":"))
        return sha256(contents.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Request:
    id: str
    trail: str
    extra_signs: int


@dataclass(frozen=True)
class Check:
    request: Request
    base_revision: str
    candidate_revision: str
    passed: bool


def propose(request: Request, base: Inventory) -> Inventory:
    counts = dict(base.signs)
    counts[request.trail] += request.extra_signs
    return Inventory(tuple(counts.items()))


def verify(request: Request, base: Inventory, candidate: Inventory) -> Check:
    original = dict(base.signs)
    proposed = dict(candidate.signs)
    passed = (
        request.extra_signs > 0
        and request.trail in original
        and len(original) == len(base.signs)
        and len(proposed) == len(candidate.signs)
        and proposed.keys() == original.keys()
        and all(
            proposed[trail] - count == (request.extra_signs if trail == request.trail else 0)
            for trail, count in original.items()
        )
    )
    return Check(request, base.revision, candidate.revision, passed)


def decide(
    request: Request, current: Inventory, candidate: Inventory, check: Check | None
) -> str:
    if check is None:
        return "HOLD (check missing)"
    if (check.request, check.base_revision, check.candidate_revision) != (
        request, current.revision, candidate.revision
    ):
        return "HOLD (check covers a different request or revision)"
    if not check.passed:
        return "HOLD (check failed)"
    return "ACCEPT"


def main() -> None:
    request = Request("PARK-7", "Maple Loop", 2)
    base = Inventory((("Maple Loop", 3), ("Orchard Path", 4)))
    candidate = propose(request, base)
    check = verify(request, base, candidate)
    amended = replace(request, extra_signs=3)
    later_candidate = propose(amended, base)
    overbroad_candidate = Inventory((("Maple Loop", 5), ("Orchard Path", 6)))
    failed_check = verify(request, base, overbroad_candidate)

    print("Fictional demo | trail sign inventory")
    print(f"Request {request.id} | Add {request.extra_signs} signs to {request.trail}")
    print(f"Base revision      {base.revision}")
    print(f"Candidate revision {candidate.revision}")
    print(f"Check              {'PASS' if check.passed else 'FAIL'}")
    print(f"Matching check     {decide(request, base, candidate, check)}")
    print(f"Missing check      {decide(request, base, candidate, None)}")
    print(f"Earlier check      {decide(amended, base, later_candidate, check)}")
    print(f"Unexpected edit    {decide(request, base, overbroad_candidate, failed_check)}")


if __name__ == "__main__":
    main()
