"""Save and load everything in a SQLite database (built into Python).

Every change happens inside one transaction: load the data, run one rule,
save. If the rule fails, nothing changes. Two people clicking at the same
time are served one after the other.
"""
import json
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

import school_match as sm

BACKUPS_KEPT = 14
VERSION = 5  # version of the database tables
# changes from version 1 (School Match v5) to version 2
UPGRADE = [
    "ALTER TABLE matches ADD COLUMN mode TEXT NOT NULL DEFAULT 'friendly'",
    "ALTER TABLE matches ADD COLUMN invited TEXT",
    "ALTER TABLE matches ADD COLUMN seq INTEGER",
    "CREATE TABLE images(key TEXT PRIMARY KEY, file TEXT NOT NULL)",
]
# changes from version 2 to version 3 (project statistics)
UPGRADE_3 = [
    "ALTER TABLE matches ADD COLUMN created_at TEXT",
    "ALTER TABLE matches ADD COLUMN first_join_at TEXT",
    "ALTER TABLE matches ADD COLUMN full_at TEXT",
    "ALTER TABLE matches ADD COLUMN reported_at TEXT",
    "ALTER TABLE matches ADD COLUMN minutes INTEGER",
    "CREATE TABLE IF NOT EXISTS feedback(match_id INTEGER NOT NULL, "
    "player TEXT NOT NULL, knew TEXT NOT NULL, would TEXT NOT NULL, "
    "at TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS suggestions(at TEXT NOT NULL, "
    "by TEXT NOT NULL, sport TEXT NOT NULL)",
]
# changes from version 3 to version 4 (any time, online games, hidden sports)
UPGRADE_4 = [
    "ALTER TABLE matches ADD COLUMN end_time TEXT",
    "ALTER TABLE matches ADD COLUMN link TEXT",
    "CREATE TABLE IF NOT EXISTS sport_flags(name TEXT PRIMARY KEY, "
    "hidden INTEGER NOT NULL, online INTEGER NOT NULL)",
]
# changes from version 4 to version 5 (who made each match)
UPGRADE_5 = ["ALTER TABLE matches ADD COLUMN created_by TEXT"]
backup_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS players(
    name TEXT PRIMARY KEY, class TEXT, role TEXT NOT NULL,
    status TEXT NOT NULL, salt TEXT NOT NULL, pin_hash TEXT NOT NULL,
    failed INTEGER NOT NULL, locked_until TEXT, must_change INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sports(
    name TEXT PRIMARY KEY, size INTEGER NOT NULL, draw INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS places(
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, note TEXT NOT NULL,
    photo TEXT, active INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS place_sports(
    place_id INTEGER NOT NULL, sport TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS open_days(day TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS matches(
    id INTEGER PRIMARY KEY, sport TEXT NOT NULL, day TEXT NOT NULL,
    slot TEXT NOT NULL, time TEXT NOT NULL, place TEXT NOT NULL,
    place_id INTEGER, status TEXT NOT NULL, result TEXT,
    score_a INTEGER, score_b INTEGER, reported_by TEXT,
    scored INTEGER NOT NULL, confirmed_on TEXT,
    mode TEXT NOT NULL DEFAULT 'friendly', invited TEXT, seq INTEGER,
    created_at TEXT, first_join_at TEXT, full_at TEXT, reported_at TEXT,
    minutes INTEGER, end_time TEXT, link TEXT, created_by TEXT);
CREATE TABLE IF NOT EXISTS sport_flags(
    name TEXT PRIMARY KEY, hidden INTEGER NOT NULL, online INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS feedback(
    match_id INTEGER NOT NULL, player TEXT NOT NULL, knew TEXT NOT NULL,
    would TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS suggestions(
    at TEXT NOT NULL, by TEXT NOT NULL, sport TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS images(key TEXT PRIMARY KEY, file TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS match_players(
    match_id INTEGER NOT NULL, team TEXT NOT NULL, position INTEGER NOT NULL,
    player TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS log(
    id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL,
    actor TEXT NOT NULL, action TEXT NOT NULL);
"""
MATCH_FIELDS = ["id", "sport", "day", "slot", "time", "place", "place_id",
                "status", "result", "reported_by", "scored", "mode", "invited", "seq",
                "created_at", "first_join_at", "full_at", "reported_at",
                "minutes", "end_time", "link", "created_by"]
PLAYER_FIELDS = ["class", "role", "status", "salt", "pin_hash", "failed",
                 "locked_until", "must_change"]


def connect(path):
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.row_factory = sqlite3.Row
    return db


def old_places(json_file):
    """Places, sports and open weekends from School Match v4, if present."""
    if not json_file or not Path(json_file).exists():
        return {}
    return json.loads(Path(json_file).read_text(encoding="utf-8"))


def create(path, old_json=None):
    """Make the database the first time, or update an older one."""
    db = connect(path)
    try:
        if db.execute("PRAGMA user_version").fetchone()[0] == VERSION:
            return
        db.execute("BEGIN IMMEDIATE")  # only one browser does this
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            for statement in SCHEMA.split(";"):
                if statement.strip():
                    db.execute(statement)
            old = old_places(old_json)
            data = {"players": {}, "matches": [], "images": {},
                    "sports": old.get("sports", {}),
                    "open_days": old.get("open_days", []),
                    "feedback": [], "suggestions": [],
                    "places": old.get("places") or sm.default_places()}
            write(db, data)
        elif version in (1, 2, 3, 4):
            keep_copy(path, f"before_v12_from_{version}")
            if version == 1:
                for statement in UPGRADE:
                    db.execute(statement)
            if version <= 2:
                for statement in UPGRADE_3:
                    db.execute(statement)
            if version <= 3:
                for statement in UPGRADE_4:
                    db.execute(statement)
            for statement in UPGRADE_5:
                db.execute(statement)
        db.execute(f"PRAGMA user_version = {VERSION}")
        db.execute("COMMIT")
    finally:
        db.close()


def read(db):
    players = {r["name"]: {k: r[k] for k in PLAYER_FIELDS}
               for r in db.execute("SELECT * FROM players ORDER BY rowid")}
    for account in players.values():
        account["must_change"] = bool(account["must_change"])
    sports = {r["name"]: [r["size"], bool(r["draw"])]
              for r in db.execute("SELECT * FROM sports ORDER BY rowid")}
    places = [dict(r, sports=[], active=bool(r["active"]))
              for r in db.execute("SELECT * FROM places ORDER BY id")]
    by_id = {p["id"]: p for p in places}
    for r in db.execute("SELECT * FROM place_sports ORDER BY rowid"):
        by_id[r["place_id"]]["sports"].append(r["sport"])
    matches = []
    for r in db.execute("SELECT * FROM matches ORDER BY id"):
        match = {k: r[k] for k in MATCH_FIELDS}
        match["scored"] = bool(r["scored"])
        match["score"] = (None if r["score_a"] is None
                          else [r["score_a"], r["score_b"]])
        if r["confirmed_on"]:
            match["confirmed_on"] = r["confirmed_on"]
        match.update(A=[], B=[])
        matches.append(match)
    by_match = {m["id"]: m for m in matches}
    for r in db.execute("SELECT * FROM match_players "
                        "ORDER BY match_id, team, position"):
        by_match[r["match_id"]][r["team"]].append(r["player"])
    flags = {r["name"]: {"hidden": bool(r["hidden"]),
                         "online": bool(r["online"])}
             for r in db.execute("SELECT * FROM sport_flags")}
    sm.use_sports(sports, flags)
    images = {r["key"]: r["file"]
              for r in db.execute("SELECT * FROM images")}
    feedback = [dict(r) for r in db.execute(
        "SELECT match_id, player, knew, would, at FROM feedback "
        "ORDER BY rowid")]
    suggestions = [dict(r) for r in db.execute(
        "SELECT at, by, sport FROM suggestions ORDER BY rowid")]
    return {"players": players, "sports": sports, "sport_flags": flags,
            "places": places,
            "matches": matches, "images": images, "feedback": feedback,
            "suggestions": suggestions,
            "open_days": [r["day"] for r in
                          db.execute("SELECT day FROM open_days ORDER BY day")]}


def insert(db, table, row):
    names = ", ".join(row)
    marks = ", ".join("?" * len(row))
    db.execute(f"INSERT INTO {table} ({names}) VALUES ({marks})",
               list(row.values()))


def write(db, data):
    """Replace the tables with the data. The history is only added to."""
    for table in ("players", "sports", "sport_flags", "places", "place_sports", "open_days",
                  "matches", "match_players", "images", "feedback",
                  "suggestions"):
        db.execute(f"DELETE FROM {table}")
    for name, account in data["players"].items():
        insert(db, "players",
               {"name": name, **{k: account[k] for k in PLAYER_FIELDS}})
    for name, (size, draw) in data["sports"].items():
        insert(db, "sports", {"name": name, "size": size, "draw": draw})
    for name, flag in data.get("sport_flags", {}).items():
        insert(db, "sport_flags", {"name": name,
                                   "hidden": bool(flag.get("hidden")),
                                   "online": bool(flag.get("online"))})
    for place in data["places"]:
        insert(db, "places", {k: place[k] for k in
                              ("id", "name", "note", "photo", "active")})
        for sport in place["sports"]:
            insert(db, "place_sports", {"place_id": place["id"],
                                        "sport": sport})
    for day in data["open_days"]:
        insert(db, "open_days", {"day": day})
    for match in data["matches"]:
        score = match["score"] or [None, None]
        row = {k: match.get(k) for k in MATCH_FIELDS}
        row.update(score_a=score[0], score_b=score[1],
                   confirmed_on=match.get("confirmed_on"))
        insert(db, "matches", row)
        for team in ("A", "B"):
            for position, player in enumerate(match[team]):
                insert(db, "match_players",
                       {"match_id": match["id"], "team": team,
                        "position": position, "player": player})
    for key, filename in data["images"].items():
        insert(db, "images", {"key": key, "file": filename})
    for row in data.get("feedback", []):
        insert(db, "feedback", {k: row[k] for k in
                                ("match_id", "player", "knew", "would", "at")})
    for row in data.get("suggestions", []):
        insert(db, "suggestions", {k: row[k] for k in ("at", "by", "sport")})
    for at, actor, action in data.get("new_log", []):
        insert(db, "log", {"at": at, "actor": actor, "action": action})


def load(path):
    """Read only."""
    db = connect(path)
    try:
        db.execute("BEGIN")
        data = read(db)
        db.execute("COMMIT")
        return data
    finally:
        db.close()


@contextmanager
def transaction(path):
    """with transaction(path) as data: change the data."""
    with backup_lock:
        backup(path)
    db = connect(path)
    try:
        db.execute("BEGIN IMMEDIATE")
        data = read(db)
        yield data
        write(db, data)
        db.execute("COMMIT")
    finally:
        db.close()  # a transaction that was not committed is undone


def history(path, limit=100):
    db = connect(path)
    try:
        rows = db.execute("SELECT at, actor, action FROM log "
                          "ORDER BY id DESC LIMIT ?", (limit,))
        return [{"When": r["at"], "Who": r["actor"], "What": r["action"]}
                for r in rows]
    finally:
        db.close()


def keep_copy(path, tag):
    """Copy the database into the backups folder."""
    path = Path(path)
    folder = path.with_name("backups")
    target = folder / f"{path.stem}_{tag}.db"
    if target.exists() or not path.exists():
        return
    folder.mkdir(exist_ok=True)
    part = target.with_suffix(".part")
    source, copy = sqlite3.connect(path, timeout=15), sqlite3.connect(part)
    try:
        source.backup(copy)
    finally:
        source.close()
        copy.close()
    part.replace(target)


def backup(path):
    """Keep one copy per day (made before the first change of the day)."""
    path = Path(path)
    keep_copy(path, sm.now_in_thailand().date())
    folder = path.with_name("backups")
    daily = sorted(folder.glob(f"{path.stem}_[0-9]*.db"))
    for old in daily[:-BACKUPS_KEPT]:
        old.unlink()
