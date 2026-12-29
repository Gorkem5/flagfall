import json

from .standings import standings


def to_dict(t):
    rows = standings(t.players, t.rounds, t.total_rounds)
    return {
        "seed": t.seed,
        "time_control": t.tc.spec,
        "rounds": t.total_rounds,
        "players": [{"name": p.name, "rating": p.rating, "pace": p.pace} for p in t.players],
        "games": [
            {
                "round": r.number,
                "board": i,
                "white": g.white,
                "black": g.black,
                "result": g.result,
                "reason": g.reason,
                "moves": g.moves,
                "flagged": g.flagged,
                "white_left": round(g.white_left, 2),
                "black_left": round(g.black_left, 2),
            }
            for r in t.rounds
            for i, g in enumerate(r.games, start=1)
        ],
        "byes": [{"round": r.number, "player": r.bye} for r in t.rounds if r.bye],
        "standings": [
            {
                "rank": row.rank,
                "name": row.name,
                "score": row.score,
                "buchholz": row.buchholz,
                "buchholz_cut1": row.buchholz_cut1,
                "sonneborn_berger": row.sonneborn_berger,
                "wins": row.wins,
                "progressive": row.progressive,
                "lost_on_time": row.lost_on_time,
                "won_on_time": row.won_on_time,
            }
            for row in rows
        ],
    }


def dumps(t):
    return json.dumps(to_dict(t), indent=2, ensure_ascii=False) + "\n"


def write(t, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(t))
