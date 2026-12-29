"""Plays one game on the clock.

The "chess" part is a coin flip weighted by rating. The interesting part is
how much time each side burns per move and whether anyone flags.
"""
import hashlib
import math
import random
from dataclasses import dataclass, field

from .clock import Clock, WHITE, BLACK
from .timecontrol import FISCHER, DELAY, BRONSTEIN

WHITE_ADV = 35  # elo points
ASSUMED_GAME_LENGTH = 45  # what players budget their time for


def game_rng(seed, rnd, white, black):
    """Own RNG per game so results don't depend on the order games are played in."""
    h = hashlib.sha256(repr((seed, rnd, white, black)).encode()).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


@dataclass
class GameResult:
    white: str
    black: str
    result: str  # "1-0", "0-1", "1/2-1/2"
    reason: str  # mate, resign, agreed, stalemate, repetition, flag, flag-draw
    moves: int  # move number reached; if White flags, Black has made one less
    flagged: str | None = None  # name of the player whose clock ran out
    white_left: float = 0.0
    black_left: float = 0.0
    trace: list = field(default_factory=list)  # (ply, side, spent, left_after)

    @property
    def points(self):
        return POINTS[self.result]


POINTS = {"1-0": (1.0, 0.0), "0-1": (0.0, 1.0), "1/2-1/2": (0.5, 0.5)}


def natural_result(white, black, rng):
    """Result if nobody ever looked at a clock."""
    diff = (white.rating + WHITE_ADV) - black.rating
    expected = 1 / (1 + 10 ** (-diff / 400))
    draw = 0.05 + 0.35 * math.exp(-((diff / 350) ** 2))
    p_white = max(0.0, expected - draw / 2)
    p_black = max(0.0, 1 - expected - draw / 2)
    r = rng.random() * (p_white + p_black + draw)
    if r < p_white:
        return "1-0"
    if r < p_white + draw:
        return "1/2-1/2"
    return "0-1"


def think_time(clock, side, player, movenum, rng):
    # TODO: pull the magic numbers out into a per-player "style" profile
    tc = clock.tc
    made = clock.moves[side]
    st = tc.stage_for(made)
    end = tc.stage_end(made)
    if end is None:
        horizon = max(10, ASSUMED_GAME_LENGTH - made)
    else:
        horizon = end - made + 4  # keep a little in reserve for the time scramble

    left = clock.left[side]
    bonus = st.amount if st.mode in (FISCHER, DELAY, BRONSTEIN) else 0.0
    low = left < 20 + 2 * bonus

    if low:
        # time trouble: mostly quick moves, sometimes loses track of the clock
        if bonus > 0:
            # play on the increment
            if rng.random() < 0.015:
                return max(0.3, left * rng.uniform(0.6, 1.3))
            return max(0.3, bonus * rng.uniform(0.2, 0.95))
        if rng.random() < 0.04:
            frac = rng.uniform(0.6, 1.3)
        else:
            frac = rng.uniform(0.03, 0.30)
        return max(0.3, left * frac)

    budget = left / horizon + bonus * 0.8
    if movenum <= 10:
        phase = 0.35
    elif movenum <= 30:
        phase = 1.2
    else:
        phase = 1.0
    mult = player.pace * phase * rng.lognormvariate(-0.2, 0.6)
    if rng.random() < 0.04:
        mult *= 4  # big think
    # nobody thinks away more than half their clock on purpose
    return max(0.3, min(budget * mult, left * 0.5))


def simulate_game(white, black, tc, rng, trace=False):
    nat = natural_result(white, black, rng)
    n_moves = min(120, max(12, int(rng.gauss(38, 12))))
    players = (white, black)
    clock = Clock(tc)
    log = []
    ply = 0

    for movenum in range(1, n_moves + 1):
        for side in (WHITE, BLACK):
            ply += 1
            spent = think_time(clock, side, players[side], movenum, rng)
            ok = clock.move(side, spent)
            if trace:
                log.append((ply, side, spent, clock.left[side]))
            if not ok:
                return _flag_result(white, black, side, nat, movenum, clock, rng, log)

    if nat == "1/2-1/2":
        reason = rng.choice(["agreed", "agreed", "stalemate", "repetition"])
    else:
        reason = "mate" if rng.random() < 0.4 else "resign"
    return GameResult(white.name, black.name, nat, reason, n_moves,
                      None, clock.left[WHITE], clock.left[BLACK], log)


def _flag_result(white, black, side, nat, movenum, clock, rng, log):
    loser_result = "0-1" if side == WHITE else "1-0"
    winning_for_flagger = (nat == "1-0") if side == WHITE else (nat == "0-1")
    if winning_for_flagger and rng.random() < 0.5:
        # flagger was better but the other side can't mate: draw
        result, reason = "1/2-1/2", "flag-draw"
    else:
        result, reason = loser_result, "flag"
    name = (white, black)[side].name
    return GameResult(white.name, black.name, result, reason, movenum,
                      name, clock.left[WHITE], clock.left[BLACK], log)
