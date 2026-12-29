"""Swiss pairing, roughly Dutch.

Not an exact implementation of FIDE C.04 (no floater bookkeeping, no
look-ahead beyond backtracking) but gives the same kind of pairings:
score groups, top half v bottom half, no rematches, colours balanced.
"""
from dataclasses import dataclass, field


class PairingError(RuntimeError):
    pass


@dataclass
class Entry:
    name: str
    rating: int
    score: float = 0.0
    opponents: list = field(default_factory=list)
    colours: list = field(default_factory=list)  # "W"/"B" per game actually played
    had_bye: bool = False


@dataclass
class Pairing:
    boards: list  # [(white_name, black_name)]
    bye: str | None = None


def colour_pref(e):
    """(wanted colour or None, strength 0-2)"""
    if not e.colours:
        return None, 0
    diff = e.colours.count("W") - e.colours.count("B")
    last = e.colours[-1]
    other = "B" if last == "W" else "W"
    if abs(diff) >= 2:
        return ("B" if diff > 0 else "W"), 2
    if len(e.colours) >= 2 and e.colours[-2] == last:
        return other, 2
    if diff != 0:
        return ("B" if diff > 0 else "W"), 1
    return other, 0


def _compatible(a, b, strict):
    if b.name in a.opponents:
        return False
    if strict:
        wa, sa = colour_pref(a)
        wb, sb = colour_pref(b)
        if sa == 2 and sb == 2 and wa == wb:
            return False
    return True


def _assign_colours(a, b, board_idx):
    """a is the higher ranked one. returns (white, black)"""
    wa, sa = colour_pref(a)
    wb, sb = colour_pref(b)
    if wa is None and wb is None:
        return (a, b) if board_idx % 2 == 0 else (b, a)
    if wa is None:
        return (a, b) if wb == "B" else (b, a)
    if wb is None:
        return (a, b) if wa == "W" else (b, a)
    if wa != wb:
        return (a, b) if wa == "W" else (b, a)
    if sb > sa:
        return (b, a) if wb == "W" else (a, b)
    return (a, b) if wa == "W" else (b, a)


def _candidates(p, rest):
    """Partners for p in Dutch preference order. `rest` is in rank order."""
    same = [x for x in rest if x.score == p.score]
    lower = [x for x in rest if x.score != p.score]
    if same:
        h = (len(same) + 1) // 2  # (len(same)+1) is the size of p's score group
        order = same[h - 1:] + list(reversed(same[:h - 1]))
    else:
        order = []
    return order + lower


def _solve(unpaired, strict, budget):
    if not unpaired:
        return []
    budget[0] -= 1
    if budget[0] < 0:
        return None
    p, rest = unpaired[0], unpaired[1:]
    for q in _candidates(p, rest):
        if not _compatible(p, q, strict):
            continue
        sub = _solve([x for x in rest if x is not q], strict, budget)
        if sub is not None:
            return [(p, q)] + sub
    return None


def _try_pair(entries):
    # FIXME: relaxes colours before trying another bye candidate, probably
    # should be the other way round
    for strict in (True, False):
        pairs = _solve(entries, strict, [200000])
        if pairs is not None:
            return pairs
    return None


def pair_round(entries):
    ranked = sorted(entries, key=lambda e: (-e.score, -e.rating, e.name))
    bye = None
    pairs = None

    if len(ranked) % 2 == 0:
        pairs = _try_pair(ranked)
    else:
        for cand in reversed(ranked):
            if cand.had_bye:
                continue
            rest = [e for e in ranked if e is not cand]
            pairs = _try_pair(rest)
            if pairs is not None:
                bye = cand
                break

    if pairs is None:
        raise PairingError("no valid pairing: too many rounds for this field, no one left "
                           "for the bye, or the search limit was hit")

    boards = []
    for i, (a, b) in enumerate(pairs):
        w, bl = _assign_colours(a, b, i)
        boards.append((w.name, bl.name))
    return Pairing(boards, bye.name if bye else None)
