"""Accounts: registration, PIN, approval and roles.

A PIN is never saved. Only a salted hash is saved, which cannot be turned
back into the PIN.
"""
import base64
import hashlib
import hmac
import secrets
import time
from datetime import datetime, timedelta

import school_match as sm

ROUNDS = 200_000  # makes guessing a stolen hash slow
MIN_PIN, MAX_PIN = 6, 30
MAX_TRIES = 5
LOCK_MINUTES = 5
MAX_PENDING = 100
WEAK = {"123456", "654321", "123123", "password", "qwerty"}


def hash_pin(pin, salt):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salt),
                               ROUNDS).hex()


def check_new_pin(pin, name):
    if not MIN_PIN <= len(pin) <= MAX_PIN:
        raise ValueError(f"The PIN needs {MIN_PIN} to {MAX_PIN} characters.")
    if pin.lower() in WEAK or len(set(pin)) == 1 or pin.lower() == name.lower():
        raise ValueError("That PIN is too easy to guess.")


def set_pin(account, pin):
    account["salt"] = secrets.token_hex(16)
    account["pin_hash"] = hash_pin(pin, account["salt"])
    account["failed"] = 0
    account["locked_until"] = None


def pin_matches(account, pin):
    return hmac.compare_digest(account["pin_hash"],
                               hash_pin(pin, account["salt"]))


def find_name(players, text):
    """Find an account without caring about capital letters."""
    wanted = " ".join(text.split()).casefold()
    return next((n for n in players if n.casefold() == wanted), None)


def new_account(players, name, pin, role, status, class_name=None):
    name = " ".join(name.split())
    if not 2 <= len(name) <= 15 or any(c in "*_[]()<>#`:|~$\\" for c in name):
        raise ValueError("Use a nickname of 2 to 15 letters or numbers.")
    if find_name(players, name):
        raise ValueError("That nickname is already used.")
    check_new_pin(pin, name)
    players[name] = {"class": class_name, "role": role, "status": status,
                     "must_change": False}
    set_pin(players[name], pin)
    return name


def register(data, name, level, room, pin):
    """A student asks for an account. An admin must approve it."""
    players = data["players"]
    waiting = sum(p["status"] == "pending" for p in players.values())
    if waiting >= MAX_PENDING:
        raise ValueError("Too many accounts are waiting. Tell your teacher.")
    name = new_account(players, name, pin, "student", "pending",
                       sm.class_name(level, room))
    sm.log(data, name, "asked for an account")
    return name


def create_teacher(data, name, pin):
    if any(p["role"] == "teacher" for p in data["players"].values()):
        raise ValueError("The teacher account already exists.")
    name = new_account(data["players"], name, pin, "teacher", "active")
    sm.log(data, name, "created the teacher account")
    return name


def login(data, text, pin, now=None):
    """Return (name, "") or (None, message). It never raises, so that the
    count of wrong tries is always saved."""
    now = now or sm.now_in_thailand()
    wrong = "Wrong nickname or PIN."
    name = find_name(data["players"], text)
    if not name:
        return None, wrong
    account = data["players"][name]
    until = account["locked_until"]
    if until and now < datetime.fromisoformat(until):
        return None, f"Too many tries. Wait {LOCK_MINUTES} minutes."
    if not pin_matches(account, pin):
        account["failed"] += 1
        if account["failed"] >= MAX_TRIES:
            account["failed"] = 0
            account["locked_until"] = (
                now + timedelta(minutes=LOCK_MINUTES)).isoformat()
            sm.log(data, name, "locked after wrong PINs")
        return None, wrong
    account["failed"] = 0
    account["locked_until"] = None
    if account["status"] == "pending":
        return None, "Your account is waiting for an admin to approve it."
    if account["status"] == "blocked":
        return None, "This account is blocked. Talk to your teacher."
    return name, ""


def stamp(account):
    """Changes when the PIN changes, so old sessions stop working."""
    return account["pin_hash"][:16]


SESSION_DAYS = 14


def _signature(key, name, expiry, account):
    """Signed with a secret of the server and the PIN stamp, so the token
    stops working when the PIN changes or the account is blocked."""
    text = f"{name}|{expiry}|{stamp(account)}"
    return hmac.new(key.encode(), text.encode(), "sha256").hexdigest()


def session_token(key, name, account, now=None):
    """Text kept in a cookie of this device so a reload does not log out."""
    expiry = int((now or time.time()) + SESSION_DAYS * 86400)
    raw = f"{name}|{expiry}|{_signature(key, name, expiry, account)}"
    return base64.urlsafe_b64encode(raw.encode()).decode()


def session_from_token(players, key, token, now=None):
    """The nickname the token belongs to, or None."""
    if not isinstance(token, str):
        return None
    try:
        name, expiry, sig = base64.urlsafe_b64decode(
            (token or "").encode()).decode().split("|")
        account = players.get(name)
        if (account and account["status"] == "active"
                and int(expiry) > (now or time.time())
                and hmac.compare_digest(
                    sig, _signature(key, name, expiry, account))):
            return name
    except (ValueError, UnicodeError):
        pass
    return None


def session_ok(players, name, saved_stamp):
    account = players.get(name)
    return bool(account and account["status"] == "active"
                and stamp(account) == saved_stamp)


def change_pin(data, name, old, new):
    account = data["players"].get(name)
    if not account or not pin_matches(account, old):
        raise ValueError("The current PIN is wrong.")
    if old == new:
        raise ValueError("Choose a different PIN.")
    check_new_pin(new, name)
    set_pin(account, new)
    account["must_change"] = False
    sm.log(data, name, "changed their PIN")


def can_manage(players, actor, name):
    """The teacher manages everyone else. Student admins manage students."""
    boss, other = players.get(actor), players.get(name)
    if not boss or not other or actor == name or boss["status"] != "active":
        return False
    if boss["role"] == "teacher":
        return other["role"] != "teacher"
    return boss["role"] == "admin" and other["role"] == "student"


def managed(data, actor, name):
    if not can_manage(data["players"], actor, name):
        raise ValueError("You cannot manage this account.")
    return data["players"][name]


def approve(data, actor, name, admin=False):
    """Approve a student. The teacher can also make them a project admin."""
    account = managed(data, actor, name)
    if account["status"] != "pending":
        raise ValueError("This account is not waiting.")
    if admin:
        sm.require_teacher(data, actor)
        account["role"] = "admin"
    account["status"] = "active"
    sm.log(data, actor, f"approved {name}" + (" as admin" if admin else ""))


def reject(data, actor, name):
    if managed(data, actor, name)["status"] != "pending":
        raise ValueError("Only a waiting account can be rejected.")
    del data["players"][name]
    sm.log(data, actor, f"rejected {name}")


def set_blocked(data, actor, name, blocked):
    account = managed(data, actor, name)
    if account["status"] == "pending":
        raise ValueError("Approve or reject this account first.")
    account["status"] = "blocked" if blocked else "active"
    if blocked:  # take the player out of matches that are still open
        sm.drop_player(data, name)
    sm.log(data, actor, f"{'blocked' if blocked else 'unblocked'} {name}")


def reset_pin(data, actor, name, temporary):
    """Give a temporary PIN. The student must change it at the next login."""
    account = managed(data, actor, name)
    check_new_pin(temporary, name)
    set_pin(account, temporary)
    account["must_change"] = True
    sm.log(data, actor, f"reset the PIN of {name}")


def change_class(data, actor, name, level, room):
    account = managed(data, actor, name)
    account["class"] = sm.class_name(level, room)
    sm.log(data, actor, f"moved {name} to {account['class']}")


def set_role(data, actor, name, role):
    sm.require_teacher(data, actor)
    account = managed(data, actor, name)
    if role not in ("student", "admin") or account["status"] != "active":
        raise ValueError("Only an active student can get that role.")
    account["role"] = role
    sm.log(data, actor, f"made {name} {role}")
