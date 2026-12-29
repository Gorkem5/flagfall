# flagfall

Simulator for Swiss chess tournaments where every game is played out on a
clock. Players have a rating and a pace; the rating decides who is better, the
pace and the time control decide who is short of time when it matters. Same
seed, same tournament, every time (including the exact moment someone flags).

It is for playing with things like "what does 10+5 vs 5+0 do to a 16 player
rapid event" or generating plausible crosstables to test pairing/tiebreak
software against. It does not play chess.

## Requirements

Python 3.11+. No third party packages. Tests use `unittest` so nothing needs
installing (pytest will also collect them if you have it).

## Run

From the repo root:

```
python -m flagfall run data/players_16.csv --tc 3+0 --rounds 5 --seed 7 --quiet
```

```
data/players_16.csv: 16 players, 5 rounds, time control 3+0, seed 7

  #  Name                  Rtg   Pts  Bch1   Bch     SB Win  Prog LoT WoT
-------------------------------------------------------------------------
  1  Wendell Fitch        1925   4.5  12.0  14.0  12.25   4  14.5   0   2
  2  Henrik Solvang       2064   4.0  12.5  14.5  10.00   4  13.0   1   1
  3  Ilse Vandermeer      2210   3.5  13.5  16.0  10.25   3  10.5   0   1
  ...
```

Leave out `--quiet` to see every round's pairings and results.

Other commands:

```
python -m flagfall tc "40/90+30,30+30"        # describe a time control
python -m flagfall game data/players_16.csv "Gus Tillerman" "Ilse Vandermeer" --tc 3+0 --seed 5 --every 10
python -m flagfall run data/players_21.csv --rounds 7 --json run.json
```

`game` prints the clock after every Nth move for both sides, which is handy
to see a time scramble happening. `--json` dumps players, games, byes and
standings; the same seed gives the same bytes.

Install it as a command with `pip install -e .` if you want `flagfall` instead
of `python -m flagfall`.

## Time controls

Stages are separated by commas, `[moves/]minutes[+inc | d<delay> | b<bronstein>]`:

| spec | meaning |
| --- | --- |
| `15+10` | 15 min, 10 s Fischer increment |
| `5d3` | 5 min, 3 s simple (US) delay |
| `3b2` | 3 min, 2 s Bronstein delay |
| `40/90+30,30+30` | 90 min for 40 moves, then 30 more minutes added; 30 s increment throughout |
| `10` | 10 min sudden death |

## Players file

CSV with `name,rating` and an optional `pace` column. `pace` 1.0 is average;
1.3 means the player spends the clock about 30% faster than a typical player
and will be in time trouble more often. See `data/` for two examples (16 and
21 players; the odd one exercises byes).

## How a game is played

1. A "natural" result is drawn from the rating difference (Elo expectancy,
   35 points for White, a draw probability that shrinks as the gap grows).
2. A game length is drawn (about 38 moves on average).
3. Each move costs thinking time based on the clock, the stage and the
   player's pace, with some noise and the occasional big think. Low on time,
   players move quickly, with a small chance of losing track of the clock.
4. If a clock hits zero the flagger loses, except that half the time a player
   who was winning only gets a draw (the opponent can't mate).

Every game gets its own RNG seeded from `(seed, round, white, black)`, so a game
doesn't depend on what else was played before it.

## Pairing and tiebreaks

Swiss pairing is "Dutch-ish": score groups, top half against bottom half,
no rematches, colour preferences, a bye for the lowest ranked player who hasn't
had one (worth 1 point). Standings sort by points, Buchholz cut-1, Buchholz,
Sonneborn-Berger, wins, rating.

## Tests

```
python -m unittest discover -s tests -t .
```

## Known limitations

- The pairing is not an exact FIDE C.04 implementation. No floater history,
  no accelerated pairings, colours may get relaxed if the strict pass fails.
- Buchholz uses a virtual opponent for byes (own score before the round, plus
  the bye point, plus 0.5 per remaining round). Sonneborn-Berger ignores byes.
- Tie order is hardcoded.
- Flag-draw logic is a coin flip, there is no notion of material.
- The think time model has a lot of magic numbers. Classical games almost never
  flag; 5+0 blitz flags in about 1 game in 8.
- No forfeits, withdrawals or half-point byes.
