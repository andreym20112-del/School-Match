"""The look of the app: colours, banners, badges and cards (HTML and CSS).

Everything typed by a person goes through safe() before it becomes HTML.
"""
import base64
from datetime import date
from html import escape as safe
from pathlib import Path

import streamlit as st

import ranking
from i18n import cls, day_text, t
import school_match as sm

# sport: (icon, colour)
SPORT_STYLE = {"Football (5-a-side)": ("⚽", "#22c55e"),
               "Badminton (doubles)": ("🏸", "#38bdf8"),
               "Basketball (3x3)": ("🏀", "#fb923c"),
               "Volleyball": ("🏐", "#a78bfa"),
               "Sepak Takraw": ("🦶", "#f43f5e"),
               "Table Tennis (singles)": ("🏓", "#facc15"),
               "Chess (online)": ("♟️", "#c4b5fd")}
TIER_COLOURS = {"Bronze": ("#e8a46b", "#8a4b22"),
                "Silver": ("#e6edf7", "#7b8aa6"),
                "Gold": ("#ffe27a", "#c8860a"),
                "Platinum": ("#8ff5e4", "#128a86"),
                "Diamond": ("#b9c8ff", "#5b4bd6"),
                "Unranked": ("#59638c", "#2b3358")}

CSS = """<style>
.block-container{max-width:980px;padding-top:4rem}
h1,h2,h3{letter-spacing:.2px}
.sm-hud,.sm-logo,.sm-banner,.sm-grid,.sm-row,.sm-podium,.sm-versus,.sm-matchhead{font-family:Kanit,sans-serif}
.sm-logo{font-weight:800;font-size:1.5rem;font-style:italic;line-height:1}
.sm-logo b{color:#ff5a36}
.sm-hud{display:flex;align-items:center;gap:12px;background:linear-gradient(100deg,#1d2750,#151c38);
 border:1px solid #2c3763;border-radius:18px;padding:10px 14px}
.sm-hud .name{font-weight:600;font-size:1.1rem;line-height:1.2}
.sm-hud .sub{color:#a7b1d9;font-size:.85rem}
.sm-hud .right{margin-left:auto}
.sm-avatar{width:42px;height:42px;flex:none;border-radius:50%;display:grid;place-items:center;
 font-weight:800;background:linear-gradient(135deg,#ff5a36,#ffb02e);color:#141414}
.sm-avatar.small{width:26px;height:26px;font-size:.75rem}
.sm-banner{position:relative;box-sizing:border-box;width:100%;height:clamp(135px,24vw,215px);border-radius:20px;overflow:hidden;
 background-size:cover;background-position:center;display:flex;align-items:flex-end;border:1px solid #2c3763}
.sm-banner .shade{position:absolute;inset:0;background:linear-gradient(180deg,transparent 25%,rgba(5,8,20,.88))}
.sm-banner .words{position:relative;padding:16px 20px;color:#fff}
.sm-banner .title{font-size:1.9rem;font-weight:800;font-style:italic;line-height:1.1}
.sm-banner .sub{opacity:.9}
.sm-banner .hint{position:absolute;top:10px;right:12px;font-size:.75rem;background:rgba(0,0,0,.45);
 padding:3px 10px;border-radius:99px}
.sm-banner .big{position:absolute;right:6%;top:50%;transform:translateY(-50%);font-size:5rem;opacity:.35}
.sm-pill{display:inline-block;padding:2px 11px;border-radius:99px;font-size:.8rem;font-weight:500;
 background:#27305a;color:#dfe4ff;margin:0 5px 5px 0;white-space:nowrap}
.sm-pill.ranked{background:linear-gradient(90deg,#ff5a36,#ff9b2f);color:#191000}
.sm-pill.friendly{background:#1f6f63;color:#e5fffa}
.sm-pill.duel{background:#7c3aed;color:#fff}
.sm-pill.live{background:#14532d;color:#bbf7d0}
.sm-pill.warn{background:#713f12;color:#fde68a}
.sm-pill.bad{background:#7f1d1d;color:#fecaca}
.sm-badge{display:inline-grid;place-items:center;flex:none;width:58px;height:64px;
 clip-path:polygon(50% 0,100% 22%,100% 74%,50% 100%,0 74%,0 22%);font-weight:800;color:#10142a;font-size:1.15rem}
.sm-badge.small{width:28px;height:31px;font-size:.62rem}
.sm-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.sm-rank{background:#151c38;border:1px solid #2c3763;border-radius:18px;overflow:hidden}
.sm-rank .cover{height:70px;background-size:cover;background-position:center;display:flex;align-items:center;
 padding:0 14px;font-weight:600;color:#fff;text-shadow:0 1px 6px #000}
.sm-rank .body{display:flex;gap:12px;padding:12px 14px;align-items:center}
.sm-rank .info{flex:1;min-width:0}
.sm-rank .tier{font-weight:800;font-size:1.15rem}
.sm-muted{color:#a7b1d9;font-size:.83rem}
.sm-bar{height:8px;border-radius:9px;background:#2a335c;overflow:hidden;margin:5px 0}
.sm-bar i{display:block;height:100%;border-radius:9px}
.sm-dot{display:inline-block;width:19px;height:19px;line-height:19px;border-radius:6px;text-align:center;
 font-size:.68rem;font-weight:800;margin-right:3px;color:#0b1020}
.sm-dot.W{background:#4ade80}.sm-dot.L{background:#f87171}.sm-dot.D{background:#cbd5e1}
.sm-matchhead{display:flex;gap:10px;align-items:center;border-left:5px solid;padding-left:10px;margin-bottom:6px}
.sm-matchhead .icon{font-size:1.8rem}
.sm-matchhead .sport{font-weight:600;font-size:1.12rem;line-height:1.2}
.sm-versus{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;margin:6px 0 2px}
.sm-team{background:#10162f;border-radius:14px;padding:8px;min-width:0}
.sm-team.win{outline:2px solid #4ade80}
.sm-team .head{font-size:.75rem;color:#a7b1d9;margin-bottom:3px}
.sm-player{display:flex;align-items:center;gap:6px;padding:3px 0;min-width:0}
.sm-player .who{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:.9rem}
.sm-player .delta{margin-left:auto;font-weight:800;font-size:.85rem}
.up{color:#4ade80}.down{color:#f87171}
.sm-empty{border:1px dashed #46528a;border-radius:10px;padding:3px 8px;margin:3px 0;color:#7e89b8;font-size:.8rem}
.sm-vs{font-weight:800;font-style:italic;font-size:1.35rem;color:#ff7a4d;text-align:center;white-space:nowrap}
.sm-row{display:flex;align-items:center;gap:10px;background:#151c38;border:1px solid #2c3763;
 border-radius:14px;padding:8px 12px;margin-bottom:7px}
.sm-row.me{border-color:#ff5a36;background:#2a1f38}
.sm-row .pos{width:30px;font-weight:800;text-align:center;flex:none}
.sm-row .mid{flex:1;min-width:0}
.sm-row .score{font-weight:800;text-align:right}
.sm-podium{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;align-items:end;margin-bottom:12px}
.sm-podium div.step{background:linear-gradient(180deg,#222d5c,#141a36);border:1px solid #2c3763;
 border-radius:16px;text-align:center;padding:10px 4px;min-width:0;overflow:hidden}
.sm-podium div.first{padding:24px 4px;border-color:#ffce3a}
.sm-podium .medal{font-size:1.8rem}
.sm-place{height:170px;border-radius:14px;background-size:cover;background-position:center;
 display:grid;place-items:center;color:#c7cff5}
.st-key-menu button{padding:.45rem .9rem}
[class*="st-key-card"]{background:#151c38;border-radius:18px}
</style>"""


def apply():
    st.html(CSS)


def style(sport):
    return SPORT_STYLE.get(sport, ("🏅", "#94a3b8"))


@st.cache_data(max_entries=200)
def uri(path):
    """Put a saved picture inside the page. File names never repeat."""
    content = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:image/jpeg;base64,{content}"


def background(path, colour):
    if path:
        return f"background-image:url({uri(path)})"
    return f"background-image:linear-gradient(120deg,{colour},#151c38 78%)"


def banner(data, key, title, sub="", icon="🏆", admin=False, colour="#3b4bb8"):
    """key is a picture space, for example banner:home or sport:Volleyball."""
    title, sub = t(title), t(sub)
    path = sm.image_path(data, key)
    hint = ""
    if not path and admin:
        hint = "<span class='hint'>📷 Add a picture in Admin › Images</span>"
    big = "" if path else f"<span class='big'>{icon}</span>"
    st.html(f"<div class='sm-banner' style='{background(path, colour)}'>"
            f"<div class='shade'></div>{big}{hint}<div class='words'>"
            f"<div class='title'>{safe(title)}</div>"
            f"<div class='sub'>{safe(sub)}</div></div></div>")


def pill(text, kind=""):
    return f"<span class='sm-pill {kind}'>{safe(t(str(text)))}</span>"


def badge(row, small=False):
    if row["games"] < ranking.PLACEMENT:
        name, mark = "Unranked", "?"
    else:
        name, mark, _ = ranking.tier(row["rating"])
    light, dark = TIER_COLOURS[name]
    colour = "color:#fff;" if name == "Unranked" else ""
    return (f"<span class='sm-badge {'small' if small else ''}' "
            f"title='{ranking.label(row)}' style='{colour}"
            f"background:linear-gradient(160deg,{light},{dark})'>{mark}</span>")


def dots(last):
    return "".join(f"<span class='sm-dot {x}'>{x}</span>" for x in last)


def hud(name, sub, extra=""):
    st.html(f"<div class='sm-hud'><div class='sm-avatar'>{safe(name[0].upper())}"
            f"</div><div><div class='name'>{safe(name)}</div>"
            f"<div class='sub'>{safe(sub)}</div></div>"
            f"<div class='right'>{extra}</div></div>")


def rank_card(data, sport, row):
    icon, colour = style(sport)
    path = sm.image_path(data, f"sport:{sport}")
    if row["games"] < ranking.PLACEMENT:
        filled = 100 * row["games"] / ranking.PLACEMENT
        left = ranking.PLACEMENT - row["games"]
        note = t(f"{left} placement match{'es' if left > 1 else ''} to go")
    else:
        name, division, points = ranking.tier(row["rating"])
        top = name == "Diamond" and division == "I"
        filled = 100 if top else points
        note = t(f"{points} LP · top division" if top
                 else f"{points} / 100 LP")
    return (f"<div class='sm-rank'><div class='cover' "
            f"style='{background(path, colour)}'>{icon} {safe(t(sport))}</div>"
            f"<div class='body'>{badge(row)}<div class='info'>"
            f"<div class='tier'>{ranking.label(row)}</div>"
            f"<div class='sm-bar'><i style='width:{filled}%;background:{colour}'>"
            f"</i></div><div class='sm-muted'>{note} · "
            f"{t(str(row['wins']) + 'W ' + str(row['losses']) + 'L')}</div><div>{dots(row['last'])}</div>"
            f"</div></div></div>")


def short_day(day, today):
    value = date.fromisoformat(day)
    if value == today:
        return t("Today")
    if (value - today).days == 1:
        return t("Tomorrow")
    return day_text(value, short=True)


def match_html(data, match, records, changes, user, today, where):
    sport = match["sport"]
    icon, colour = style(sport)
    size = sm.SPORTS[sport][0]
    ranked = match["mode"] == "ranked"
    tags = pill("★ Ranked" if ranked else "Friendly", match["mode"])
    if match["invited"]:
        tags += pill("⚔ Duel", "duel")
    status = match["status"]
    if status == "open":
        free = 2 * size - len(match["A"]) - len(match["B"])
        if match["invited"] and not match["B"]:
            tags += pill(f"Waiting for {match['invited']}", "warn")
        elif free:
            tags += pill(f"{free} place{'s' if free > 1 else ''} left", "live")
        else:
            tags += pill("Teams complete", "live")
    else:
        word, kind = {"waiting": ("Waiting for confirmation", "warn"),
                      "disputed": ("Disputed", "bad"),
                      "confirmed": ("Final", ""),
                      "cancelled": ("Cancelled", "bad")}[status]
        tags += pill(word, kind)
        if status == "confirmed" and ranked and not match["scored"]:
            tags += pill("Weekly limit: no rank change", "warn")
    teams = []
    for team in ("A", "B"):
        lines = []
        for name in match[team]:
            account = data["players"].get(name, {})
            delta = changes.get(match["id"], {}).get(name)
            move = ""
            if delta is not None:
                move = (f"<span class='delta {'up' if delta >= 0 else 'down'}'>"
                        f"{delta:+d}</span>")
            mark = badge(ranking.record(records, sport, name),
                         True) if ranked else (
                f"<span class='sm-avatar small'>{safe(name[0].upper())}</span>")
            you = t(" (you)") if name == user else ""
            lines.append(f"<div class='sm-player'>{mark}<span class='who'>"
                         f"{safe(name)}{you} <span class='sm-muted'>"
                         f"{safe(cls(account.get('class') or ''))}</span></span>"
                         f"{move}</div>")
        if status == "open":
            lines += [f"<div class='sm-empty'>{t('Open place')}</div>"] * min(
                size - len(match[team]), 3)
        win = "win" if status == "confirmed" and match["result"] == team else ""
        teams.append(f"<div class='sm-team {win}'><div class='head'>"
                     f"{t(f'TEAM {team} · {len(match[team])}/{size}')}</div>{''.join(lines)}</div>")
    middle = "VS"
    if match["score"]:
        middle = f"{match['score'][0]} - {match['score'][1]}"
    end = sm.window_of(match)[1]
    levels = sm.levels_of(match["slot"])
    place_icon = "🌐 " if sm.is_online(sport) else "📍 "
    info = (pill("📅 " + short_day(match["day"], today))
            + pill(f"🕒 {match['time']}-{end}") + pill(place_icon + t(where))
            + pill(f"👥 Open to {levels[0]}–{levels[-1]}"))
    return (f"<div class='sm-matchhead' style='border-color:{colour}'>"
            f"<span class='icon'>{icon}</span><div><div class='sport'>"
            f"{safe(t(sport))}</div><div class='sm-muted'>{safe(t(match['slot']))}"
            f"</div></div></div><div>{tags}</div><div>{info}</div>"
            f"<div class='sm-versus'>{teams[0]}<div class='sm-vs'>{middle}</div>"
            f"{teams[1]}</div>")


def row_html(position, mark, title, sub, value, small, me=False):
    return (f"<div class='sm-row {'me' if me else ''}'><div class='pos'>"
            f"{position}</div>{mark}<div class='mid'><div>{safe(title)}</div>"
            f"<div class='sm-muted'>{sub}</div></div><div class='score'>"
            f"{value}<div class='sm-muted'>{small}</div></div></div>")


def podium(entries):
    """entries: up to 3 tuples (badge_html, title, sub), best first."""
    medals = ["🥇", "🥈", "🥉"]
    steps = []
    for i in (1, 0, 2):  # second, first, third
        if i < len(entries):
            mark, title, sub = entries[i]
            steps.append(f"<div class='step {'first' if i == 0 else ''}'>"
                         f"<div class='medal'>{medals[i]}</div>{mark}<div>"
                         f"<b>{safe(title)}</b></div><div class='sm-muted'>"
                         f"{safe(sub)}</div></div>")
        else:
            steps.append("<span></span>")
    st.html(f"<div class='sm-podium'>{''.join(steps)}</div>")


def place_picture(path, icon, admin):
    if path:
        return (f"<div class='sm-place' style='{background(path, '')}'></div>")
    hint = t("Add a picture" if admin else "Picture coming soon")
    return (f"<div class='sm-place' style='"
            f"{background(None, '#34408f')}'><div style='text-align:center'>"
            f"<div style='font-size:2.6rem'>{icon}</div>📷 {hint}</div></div>")
