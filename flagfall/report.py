from .timecontrol import fmt_seconds


def format_round(r):
    lines = [f"Round {r.number}"]
    for i, g in enumerate(r.games, start=1):
        extra = g.reason
        if g.flagged:
            extra = f"{g.reason}: {g.flagged}"
        lines.append(f"  {i:>2}  {g.white:<20} {g.result:^7} {g.black:<20} ({extra}, {g.moves} moves)")
    if r.bye:
        lines.append(f"  bye: {r.bye}")
    return "\n".join(lines)


def format_standings(rows):
    head = (f"{'#':>3}  {'Name':<20} {'Rtg':>4} {'Pts':>5} {'Bch1':>5} {'Bch':>5} "
            f"{'SB':>6} {'Win':>3} {'Prog':>5} {'LoT':>3} {'WoT':>3}")
    lines = [head, "-" * len(head)]
    for r in rows:
        lines.append(f"{r.rank:>3}  {r.name:<20} {r.rating:>4} {r.score:>5.1f} {r.buchholz_cut1:>5.1f} "
                     f"{r.buchholz:>5.1f} {r.sonneborn_berger:>6.2f} {r.wins:>3} {r.progressive:>5.1f} "
                     f"{r.lost_on_time:>3} {r.won_on_time:>3}")
    lines.append("")
    lines.append("Bch1 = Buchholz cut-1, Bch = Buchholz, SB = Sonneborn-Berger, "
                 "LoT/WoT = lost/won on time")
    return "\n".join(lines)


def format_trace(g, every=1):
    lines = [f"{g.white} (W) vs {g.black} (B): {g.result}  [{g.reason}]"]
    lines.append(f"{'move':>4}   {'W spent':>8} {'W left':>8}   {'B spent':>8} {'B left':>8}")
    moves = {}
    for ply, side, spent, left in g.trace:
        moves.setdefault((ply + 1) // 2, {})[side] = (spent, left)
    last = max(moves) if moves else 0
    for n in sorted(moves):
        if n % every and n != last:
            continue
        cells = []
        for side in (0, 1):
            if side in moves[n]:
                spent, left = moves[n][side]
                cells.append(f"{spent:>7.1f}s {fmt_seconds(left):>8}")
            else:
                cells.append(" " * 17)
        lines.append(f"{n:>4}   {cells[0]}   {cells[1]}")
    if g.flagged:
        lines.append(f"{g.flagged} lost on time")
    return "\n".join(lines)
