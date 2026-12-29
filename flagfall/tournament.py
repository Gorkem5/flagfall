from dataclasses import dataclass, field

from .game import simulate_game, game_rng
from .pairing import Entry, pair_round
from .timecontrol import TimeControl


@dataclass
class Round:
    number: int
    games: list  # GameResult, in board order
    bye: str | None = None


@dataclass
class Tournament:
    players: list
    tc: TimeControl
    seed: int
    total_rounds: int
    rounds: list = field(default_factory=list)


def run_tournament(players, tc, rounds, seed):
    if rounds < 1:
        raise ValueError("need at least one round")
    if rounds >= len(players):
        raise ValueError(f"{rounds} rounds is too many for {len(players)} players")
    by_name = {p.name: p for p in players}
    entries = {p.name: Entry(p.name, p.rating) for p in players}
    t = Tournament(players, tc, seed, rounds)

    for rnd in range(1, rounds + 1):
        pairing = pair_round(list(entries.values()))
        games = []
        for w, b in pairing.boards:
            g = simulate_game(by_name[w], by_name[b], tc, game_rng(seed, rnd, w, b))
            games.append(g)
            pw, pb = g.points
            ew, eb = entries[w], entries[b]
            ew.score += pw
            eb.score += pb
            ew.opponents.append(b)
            eb.opponents.append(w)
            ew.colours.append("W")
            eb.colours.append("B")
        if pairing.bye:
            entries[pairing.bye].score += 1.0
            entries[pairing.bye].had_bye = True
        t.rounds.append(Round(rnd, games, pairing.bye))
    return t
