"""Ranked leagues: rating, tiers and tables.

Ratings are not saved. They are calculated again from the confirmed ranked
matches, in the order they were confirmed, so they can always be checked.
"""
START = 1000        # everybody starts here (Silver III)
FLOOR = 700         # nobody goes under this (Bronze III)
K = 40              # how fast a rating moves
PLACEMENT_K = 60    # faster during the first matches
PLACEMENT = 3       # matches needed to get a rank
CLASS_PLAYERS = 3   # ranked players a class needs

# tier: lowest rating. Each tier has divisions III, II, I of 100 points.
TIERS = [("Bronze", 700), ("Silver", 1000), ("Gold", 1300),
         ("Platinum", 1600), ("Diamond", 1900)]


def new_record():
    return {"rating": START, "games": 0, "wins": 0, "draws": 0, "losses": 0,
            "last": []}


def expected(mine, theirs):
    """Chance of winning (0 to 1), as in the Elo system used in chess."""
    return 1 / (1 + 10 ** ((theirs - mine) / 400))


def compute(matches):
    """Return (records, changes).
    records[(sport, player)] is the record of a player in one sport.
    changes[match_id][player] is the rating won or lost in that match."""
    records, changes = {}, {}
    done = [m for m in matches if m["mode"] == "ranked"
            and m["status"] == "confirmed" and m["scored"]]
    for match in sorted(done, key=lambda m: m["seq"]):
        sport = match["sport"]
        for player in match["A"] + match["B"]:
            records.setdefault((sport, player), new_record())
        average = {team: sum(records[(sport, p)]["rating"] for p in match[team])
                   / len(match[team]) for team in ("A", "B")}
        changes[match["id"]] = {}
        for team, other in (("A", "B"), ("B", "A")):
            if match["result"] == "draw":
                score, word = 0.5, "D"
            elif match["result"] == team:
                score, word = 1, "W"
            else:
                score, word = 0, "L"
            chance = expected(average[team], average[other])
            for player in match[team]:
                row = records[(sport, player)]
                speed = PLACEMENT_K if row["games"] < PLACEMENT else K
                new = max(FLOOR, row["rating"] + round(speed * (score - chance)))
                changes[match["id"]][player] = new - row["rating"]
                row["rating"] = new
                row["games"] += 1
                row[{"W": "wins", "D": "draws", "L": "losses"}[word]] += 1
                row["last"] = (row["last"] + [word])[-5:]
    return records, changes


def record(records, sport, player):
    return records.get((sport, player)) or new_record()


def tier(rating):
    """Return (tier, division, points inside the division)."""
    name, low = next((n, v) for n, v in reversed(TIERS)
                     if rating >= v or n == "Bronze")
    step = max(0, rating - low) // 100
    if name == "Diamond" and step >= 2:
        return name, "I", rating - low - 200
    return name, ["III", "II", "I"][min(step, 2)], max(0, rating - low) % 100


def label(row):
    """Rank as text, in the language of the person (Bronze III...)."""
    from i18n import t  # only needed to show it on screen
    if row["games"] < PLACEMENT:
        return t(f"Unranked ({row['games']}/{PLACEMENT})")
    name, division, _ = tier(row["rating"])
    return t(f"{name} {division}")


def leaderboard(players, records, sport, level=None):
    """Players with a rank first (best rating first), then placements."""
    rows = []
    for (name_sport, player), row in records.items():
        if name_sport != sport or player not in players:
            continue
        account = players[player]
        if account["status"] == "blocked":
            continue
        if level and account["class"].split("/")[0] != level:
            continue
        rows.append(dict(row, player=player, group=account["class"],
                         ranked=row["games"] >= PLACEMENT))
    rows.sort(key=lambda r: (not r["ranked"], -r["rating"] if r["ranked"]
                             else -r["games"], -r["wins"], r["player"]))
    for number, row in enumerate(rows, start=1):
        row["number"] = number if row["ranked"] else None
    return rows


def class_board(players, records, sport):
    """Average rating of the ranked players of each class."""
    classes = {}
    for row in leaderboard(players, records, sport):
        if row["ranked"]:
            classes.setdefault(row["group"], []).append(row["rating"])
    rows = [{"group": name, "players": len(values),
             "rating": round(sum(values) / len(values)),
             "ranked": len(values) >= CLASS_PLAYERS}
            for name, values in classes.items()]
    rows.sort(key=lambda r: (not r["ranked"], -r["rating"], -r["players"],
                             r["group"]))
    for number, row in enumerate(rows, start=1):
        row["number"] = number if row["ranked"] else None
    return rows
