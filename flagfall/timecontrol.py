"""Time control parsing.

Syntax (stages separated by commas):

    [moves/]minutes[+inc | d<delay> | b<bronstein>]

    40/90+30,30+30   FIDE classical: 90 min for 40 moves, then 30 min, 30s inc from move 1
    15+10            rapid, 15 min + 10s Fischer increment
    5d3              5 min, 3s simple (US) delay
    3b2              3 min, 2s Bronstein delay
"""
import re
from dataclasses import dataclass

FISCHER = "fischer"
DELAY = "delay"
BRONSTEIN = "bronstein"
NONE = "none"

_STAGE_RE = re.compile(r"^(?:(\d+)/)?(\d+(?:\.\d+)?)(?:([+db])(\d+(?:\.\d+)?))?$")
_MODES = {"+": FISCHER, "d": DELAY, "b": BRONSTEIN}


class TimeControlError(ValueError):
    pass


@dataclass(frozen=True)
class Stage:
    moves: int | None  # None = rest of the game
    base: float  # seconds added when the stage starts
    mode: str = NONE
    amount: float = 0.0  # seconds of inc/delay


@dataclass(frozen=True)
class TimeControl:
    stages: tuple
    spec: str = ""

    def stage_index(self, moves_made):
        """Which stage applies to a player who has already made `moves_made` moves."""
        done = 0
        for i, st in enumerate(self.stages):
            if st.moves is None:
                return i
            done += st.moves
            if moves_made < done:
                return i
        return len(self.stages) - 1

    def stage_for(self, moves_made):
        return self.stages[self.stage_index(moves_made)]

    def stage_end(self, moves_made):
        """Move count at which the current stage ends, None for sudden death."""
        done = 0
        for st in self.stages:
            if st.moves is None:
                return None
            done += st.moves
            if moves_made < done:
                return done
        return None

    @property
    def initial(self):
        return self.stages[0].base

    def describe(self):
        lines = []
        for i, st in enumerate(self.stages):
            if st.moves is None:
                span = "rest of the game" if i else "whole game"
            else:
                span = f"{st.moves} moves"
            lines.append(f"stage {i + 1}: {fmt_seconds(st.base)} for {span}{_mode_text(st)}")
        return "\n".join(lines)


def _mode_text(st):
    if st.mode == FISCHER:
        return f", +{st.amount:g}s increment per move"
    if st.mode == DELAY:
        return f", {st.amount:g}s delay"
    if st.mode == BRONSTEIN:
        return f", {st.amount:g}s Bronstein delay"
    return ""


def fmt_seconds(secs):
    secs = int(round(secs))
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def parse(spec):
    spec = spec.strip().replace(" ", "")
    if not spec:
        raise TimeControlError("empty time control")
    parts = spec.split(",")
    stages = []
    for n, part in enumerate(parts):
        m = _STAGE_RE.match(part)
        if not m:
            raise TimeControlError(f"can't parse stage {part!r}")
        moves, minutes, sym, amount = m.groups()
        moves = int(moves) if moves else None
        base = float(minutes) * 60
        if base <= 0:
            raise TimeControlError(f"stage {part!r} has no time")
        mode = _MODES[sym] if sym else NONE
        amount = float(amount) if amount else 0.0
        last = n == len(parts) - 1
        if last and moves is not None:
            raise TimeControlError("last stage can't have a move count (sudden death)")
        if not last and moves is None:
            raise TimeControlError(f"stage {part!r} needs a move count")
        if moves == 0:
            raise TimeControlError("move count must be positive")
        stages.append(Stage(moves, base, mode, amount))
    return TimeControl(tuple(stages), spec)
