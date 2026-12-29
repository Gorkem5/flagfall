import argparse
import sys

from . import __version__, export
from .game import simulate_game, game_rng
from .pairing import PairingError
from .players import PlayerFileError, load_players
from .report import format_round, format_standings, format_trace
from .standings import standings
from .timecontrol import TimeControlError, parse
from .tournament import run_tournament


def cmd_tc(args):
    tc = parse(args.spec)
    print(tc.describe())
    return 0


def cmd_run(args):
    players = load_players(args.players)
    tc = parse(args.tc)
    t = run_tournament(players, tc, args.rounds, args.seed)
    print(f"{args.players}: {len(players)} players, {args.rounds} rounds, "
          f"time control {tc.spec}, seed {args.seed}")
    print()
    if not args.quiet:
        for r in t.rounds:
            print(format_round(r))
            print()
    print(format_standings(standings(players, t.rounds, t.total_rounds)))
    if args.json:
        export.write(t, args.json)
        print(f"wrote {args.json}")
    return 0


def cmd_game(args):
    players = {p.name: p for p in load_players(args.players)}
    for n in (args.white, args.black):
        if n not in players:
            raise ValueError(f"no such player: {n!r}")
    if args.white == args.black:
        raise ValueError("a player can't play themselves")
    tc = parse(args.tc)
    rng = game_rng(args.seed, args.round, args.white, args.black)
    g = simulate_game(players[args.white], players[args.black], tc, rng, trace=True)
    print(format_trace(g, args.every))
    return 0


def positive_int(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return n


def build_parser():
    ap = argparse.ArgumentParser(prog="flagfall",
                                 description="Deterministic Swiss tournament and chess clock simulator")
    ap.add_argument("--version", action="version", version=f"flagfall {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("tc", help="describe a time control")
    p.add_argument("spec")
    p.set_defaults(fn=cmd_tc)

    p = sub.add_parser("run", help="simulate a whole tournament")
    p.add_argument("players", help="players CSV")
    p.add_argument("--tc", default="15+10", help="time control (default 15+10)")
    p.add_argument("--rounds", type=int, default=7)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--quiet", action="store_true", help="only print the standings")
    p.add_argument("--json", metavar="FILE", help="also write the whole run as JSON")
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("game", help="play one game and print the clock trace")
    p.add_argument("players")
    p.add_argument("white")
    p.add_argument("black")
    p.add_argument("--tc", default="15+10")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--round", type=int, default=1, help="round number (part of the rng key)")
    p.add_argument("--every", type=positive_int, default=1, help="print every Nth move")
    p.set_defaults(fn=cmd_game)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (TimeControlError, PlayerFileError, PairingError, ValueError, OSError) as e:
        print(f"flagfall: error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
