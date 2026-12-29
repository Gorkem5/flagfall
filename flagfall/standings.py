from dataclasses import dataclass


@dataclass
class Row:
    rank: int
    name: str
    rating: int
    score: float
    buchholz: float
    buchholz_cut1: float
    sonneborn_berger: float
    wins: int
    progressive: float
    lost_on_time: int
    won_on_time: int


def _results_by_player(rounds):
    """name -> list of (opponent or None, points) in round order"""
    res = {}
    for r in rounds:
        for g in r.games:
            pw, pb = g.points
            res.setdefault(g.white, []).append((g.black, pw))
            res.setdefault(g.black, []).append((g.white, pb))
        if r.bye:
            res.setdefault(r.bye, []).append((None, 1.0))
    return res


def standings(players, rounds, total_rounds=None):
    if total_rounds is None:
        total_rounds = len(rounds)
    res = _results_by_player(rounds)
    score = {p.name: sum(pts for _, pts in res.get(p.name, [])) for p in players}

    lost = {p.name: 0 for p in players}
    won = {p.name: 0 for p in players}
    for r in rounds:
        for g in r.games:
            if g.reason == "flag":
                loser = g.flagged
                winner = g.black if loser == g.white else g.white
                lost[loser] += 1
                won[winner] += 1

    rows = []
    for p in players:
        games = res.get(p.name, [])
        # a bye is counted against a virtual opponent: the player's score at the
        # start of that round, plus the point for the bye, plus a draw for every
        # round still to come (roughly the FIDE rule)
        opp_scores = []
        before = 0.0
        for i, (o, pts) in enumerate(games):
            if o is None:
                opp_scores.append(before + pts + 0.5 * (total_rounds - i - 1))
            else:
                opp_scores.append(score[o])
            before += pts
        buch = sum(opp_scores)
        cut1 = buch - min(opp_scores) if opp_scores else 0.0
        sb = sum(score[o] * pts for o, pts in games if o is not None)
        wins = sum(1 for o, pts in games if o is not None and pts == 1.0)
        prog = 0.0
        run = 0.0
        for _, pts in games:
            run += pts
            prog += run
        rows.append(Row(0, p.name, p.rating, score[p.name], buch, cut1, sb, wins, prog,
                        lost[p.name], won[p.name]))

    # tie order is hardcoded for now
    rows.sort(key=lambda r: (-r.score, -r.buchholz_cut1, -r.buchholz,
                             -r.sonneborn_berger, -r.wins, -r.rating, r.name))
    for i, row in enumerate(rows, start=1):
        row.rank = i
    return rows
