import csv
from dataclasses import dataclass


class PlayerFileError(ValueError):
    pass


@dataclass(frozen=True)
class Player:
    name: str
    rating: int
    pace: float = 1.0  # >1 burns clock faster than average


def load_players(path):
    players = []
    seen = set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = {"name", "rating"} - set(reader.fieldnames or [])
        if missing:
            raise PlayerFileError(f"{path}: missing column(s): {', '.join(sorted(missing))}")
        for lineno, row in enumerate(reader, start=2):
            name = (row["name"] or "").strip()
            if not name:
                raise PlayerFileError(f"{path}:{lineno}: empty name")
            if name in seen:
                raise PlayerFileError(f"{path}:{lineno}: duplicate player {name!r}")
            seen.add(name)
            try:
                rating = int(row["rating"])
            except (TypeError, ValueError):
                raise PlayerFileError(f"{path}:{lineno}: bad rating {row['rating']!r}")
            if not 100 <= rating <= 3000:
                raise PlayerFileError(f"{path}:{lineno}: rating {rating} out of range")
            pace_raw = (row.get("pace") or "").strip()
            try:
                pace = float(pace_raw) if pace_raw else 1.0
            except ValueError:
                raise PlayerFileError(f"{path}:{lineno}: bad pace {pace_raw!r}")
            if pace <= 0:
                raise PlayerFileError(f"{path}:{lineno}: pace must be positive")
            players.append(Player(name, rating, pace))
    if len(players) < 2:
        raise PlayerFileError(f"{path}: need at least two players")
    return players
