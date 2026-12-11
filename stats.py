"""Project statistics: numbers for the school report.

Everything is calculated from the saved data. Nothing here changes it.
Times are only known for matches made after v8; older matches are left out
of the time numbers.
"""
import csv
import io
from datetime import datetime
from itertools import combinations
from statistics import mean, median

import school_match as sm

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def minutes_between(first, second):
    if not first or not second:
        return None
    return (datetime.fromisoformat(second)
            - datetime.fromisoformat(first)).total_seconds() / 60


def was_full(match):
    """The teams got full at some point (a score needs full teams)."""
    return bool(match.get("full_at")) or match["status"] in (
        "waiting", "confirmed", "disputed")


def summary_of(values):
    if not values:
        return {"n": 0, "median": None, "mean": None}
    return {"n": len(values), "median": round(median(values), 1),
            "mean": round(mean(values), 1)}


def outside_school(match):
    """Online, at the weekend, or at a time when lessons are not running."""
    if sm.is_online(match["sport"]) or sm.is_weekend(match["day"]):
        return True
    start, end = sm.window_of(match)
    return end <= sm.SCHOOL_HOURS[0] or start >= sm.SCHOOL_HOURS[1]


def share(part, whole):
    return round(100 * part / whole, 1) if whole else None


def compute(data, now=None):
    now = now or sm.now_in_thailand()
    players, matches = data["players"], data["matches"]
    students = {n: p for n, p in players.items() if p["role"] != "teacher"
                and p["status"] == "active"}
    real = [m for m in matches if m["status"] != "cancelled"]
    started = [m for m in real if sm.start_of(m) < now]

    # who played
    played = {}
    for m in real:
        if m["status"] == "cancelled":
            continue
        for name in m["A"] + m["B"]:
            played.setdefault(name, set()).add(m["day"])
    returning = [n for n, days in played.items() if len(days) >= 2]

    # matches that got full, and matches that never did
    full = [m for m in started if was_full(m)]
    never = [m for m in started if not was_full(m)]
    to_first = [x for m in real if (x := minutes_between(
        m.get("created_at"), m.get("first_join_at"))) is not None]
    to_full = [x for m in real if (x := minutes_between(
        m.get("created_at"), m.get("full_at"))) is not None]
    lengths = [m["minutes"] for m in real if m.get("minutes")]

    # new friends: pairs of students who were in the same full match
    seen, new_pairs, cross_class, cross_level = set(), 0, 0, 0
    friends = {}
    for m in sorted((m for m in real if was_full(m)), key=lambda m: m["id"]):
        group = m["A"] + m["B"]
        classes = {players[p]["class"] for p in group if p in players}
        levels = {c.split("/")[0] for c in classes if c}
        cross_class += len(classes) > 1
        cross_level += len(levels) > 1
        for a, b in combinations(sorted(group), 2):
            if (a, b) not in seen:
                seen.add((a, b))
                new_pairs += 1
            friends.setdefault(a, set()).add(b)
            friends.setdefault(b, set()).add(a)

    # feedback
    rows = data.get("feedback", [])
    knew = {k: sum(r["knew"] == k for r in rows) for k in sm.KNEW}
    would = {k: sum(r["would"] == k for r in rows) for k in sm.WOULD}

    # tables for charts
    by_sport, by_slot, by_day, by_week = {}, {}, {}, {}
    for m in real:
        if m["status"] == "cancelled":
            continue
        by_sport[m["sport"]] = by_sport.get(m["sport"], 0) + 1
        label = (m["slot"] if m["slot"] != sm.CUSTOM
                 else f"Any time {m['time'][:2]}:00")
        by_slot[label] = by_slot.get(label, 0) + 1
        weekday = WEEKDAYS[datetime.fromisoformat(m["day"]).weekday()]
        by_day[weekday] = by_day.get(weekday, 0) + 1
        year, week, _ = datetime.fromisoformat(m["day"]).isocalendar()
        by_week[f"{year}-W{week:02d}"] = by_week.get(
            f"{year}-W{week:02d}", 0) + 1
    suggestions = {}
    for r in data.get("suggestions", []):
        key = r["sport"].casefold()
        name, count = suggestions.get(key, (r["sport"], 0))
        suggestions[key] = (name, count + 1)

    return {
        "students": len(students), "players": len(played),
        "returning": len(returning),
        "matches": len(real), "cancelled": len(matches) - len(real), "full": len(full), "never": len(never),
        "fill_rate": share(len(full), len(started)),
        "confirmed": sum(m["status"] == "confirmed" for m in real),
        "ranked": sum(m["mode"] == "ranked" for m in real),
        "online": sum(sm.is_online(m["sport"]) for m in real),
        "outside": sum(outside_school(m) for m in real),
        "outside_rate": share(sum(outside_school(m) for m in real),
                              len(real)),
        "to_first": summary_of(to_first), "to_full": summary_of(to_full),
        "length": summary_of(lengths),
        "new_pairs": new_pairs,
        "cross_class": cross_class, "cross_level": cross_level,
        "cross_class_rate": share(cross_class, len(full)),
        "cross_level_rate": share(cross_level, len(full)),
        "friends_avg": (round(mean(len(v) for v in friends.values()), 1)
                        if friends else None),
        "answers": len(rows), "knew": knew, "would": would,
        "would_not_rate": share(would["No"], len(rows)),
        "knew_none_rate": share(knew["No one"], len(rows)),
        "by_sport": dict(sorted(by_sport.items(), key=lambda x: -x[1])),
        "by_slot": by_slot, "by_day": {d: by_day.get(d, 0) for d in WEEKDAYS},
        "by_week": dict(sorted(by_week.items())),
        "suggestions": sorted(suggestions.values(), key=lambda x: -x[1]),
    }


# ---------- CSV files for the report ----------

def code_names(data, hide):
    """P01, P02... so the report does not show nicknames."""
    names = sorted(data["players"])
    return {n: (f"P{i:03d}" if hide else n) for i, n in enumerate(names, 1)}


def to_csv(rows, columns):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(columns)
    writer.writerows(rows)
    return "﻿" + out.getvalue()  # BOM: Excel reads Thai text right


def matches_csv(data, hide=True):
    who = code_names(data, hide)
    columns = ["match_id", "sport", "mode", "status", "day", "weekday",
               "slot", "start", "end", "online", "outside_school_hours",
               "place", "players", "classes_levels", "created_at",
               "first_join_at", "full_at", "minutes_to_first_join",
               "minutes_to_full", "reported_at", "minutes_played", "score_a",
               "score_b"]
    rows = []
    for m in data["matches"]:
        group = m["A"] + m["B"]
        levels = sorted({data["players"][p]["class"].split("/")[0]
                         for p in group if p in data["players"]
                         and data["players"][p]["class"]})
        rows.append([
            m["id"], m["sport"], m["mode"], m["status"], m["day"],
            WEEKDAYS[datetime.fromisoformat(m["day"]).weekday()], m["slot"],
            m["time"], sm.window_of(m)[1], int(sm.is_online(m["sport"])),
            int(outside_school(m)), m["place"], " ".join(who.get(p, "?") for p in group),
            " ".join(levels), m.get("created_at") or "",
            m.get("first_join_at") or "", m.get("full_at") or "",
            _round(minutes_between(m.get("created_at"),
                                   m.get("first_join_at"))),
            _round(minutes_between(m.get("created_at"), m.get("full_at"))),
            m.get("reported_at") or "", m.get("minutes") or "",
            (m["score"] or ["", ""])[0], (m["score"] or ["", ""])[1]])
    return to_csv(rows, columns)


def _round(value):
    return "" if value is None else round(value, 1)


def feedback_csv(data, hide=True):
    who = code_names(data, hide)
    rows = [[r["match_id"], who.get(r["player"], "?"), r["knew"], r["would"],
             r["at"]] for r in data.get("feedback", [])]
    return to_csv(rows, ["match_id", "player", "knew_before",
                         "would_play_without_app", "answered_at"])


def players_csv(data, hide=True):
    who = code_names(data, hide)
    rows = [[who[n], p["class"].split("/")[0] if p["class"] else "",
             p["class"] if (p["class"] and not hide) else "", p["status"],
             p["role"]] for n, p in data["players"].items()
            if p["role"] != "teacher"]
    return to_csv(rows, ["player", "level", "class", "status", "role"])
