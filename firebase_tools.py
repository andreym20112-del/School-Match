"""Helpers for Firebase. Run them on your own computer, inside this folder.

  python firebase_tools.py secrets KEY.json   make .streamlit/secrets.toml
  python firebase_tools.py check              test the connection
  python firebase_tools.py upload             copy places and pictures
  python firebase_tools.py upload --all       copy accounts and matches too
  python firebase_tools.py backup             download all the data
  python firebase_tools.py reset-teacher      set a new teacher PIN
"""
import json
import secrets
import sys
from getpass import getpass
from pathlib import Path

import toml  # installed together with Streamlit

import accounts
import database
import firebase_store
import school_match as sm

FOLDER = Path(__file__).parent
SECRETS = FOLDER / ".streamlit" / "secrets.toml"
LOCAL_DB = FOLDER / "school_match.db"


def make_secrets(key_file):
    if SECRETS.exists():
        sys.exit(f"{SECRETS} already exists. Delete it to make a new one.")
    key = json.loads(Path(key_file).read_text(encoding="utf-8-sig"))
    if key.get("type") != "service_account":
        sys.exit("That file is not a service account key.")
    code = input("School code for new students (8 or more characters): ")
    if len(code.strip()) < 8:
        sys.exit("The school code is too short.")
    content = {"setup_code": secrets.token_urlsafe(18),
               "school_code": code.strip(),
               "firebase_database": "(default)", "firebase": key}
    SECRETS.parent.mkdir(exist_ok=True)
    SECRETS.write_text(toml.dumps(content), encoding="utf-8")
    print(f"Made {SECRETS}")
    print("Keep it private. Paste all of it into the 'Secrets' box of your "
          "app in Streamlit Community Cloud.")


def open_cloud():
    if not SECRETS.exists():
        sys.exit("First run: python firebase_tools.py secrets KEY.json")
    settings = toml.loads(SECRETS.read_text(encoding="utf-8"))
    client = firebase_store.connect(
        settings["firebase"],
        settings.get("firebase_database", "(default)"))
    return firebase_store.Cloud(client)


def check(cloud):
    cloud.put("connection_test", b"ok")
    assert cloud.get("connection_test") == b"ok"
    cloud.photos.document("connection_test").delete()
    data = cloud.load()
    print(f"Connection works. Accounts: {len(data['players'])}, "
          f"matches: {len(data['matches'])}.")


def upload(cloud, everything, local_db=LOCAL_DB):
    if not local_db.exists():
        sys.exit("There is no school_match.db in this folder.")
    database.create(local_db)
    local = database.load(local_db)
    parts = [p for p in firebase_store.CORE_PARTS
             if everything or p not in firebase_store.DEFAULT_PARTS]
    if everything:
        parts += ["players", "matches"]
    names = [p["photo"] for p in local["places"] if p["photo"]]
    names += list(local["images"].values())
    for name in names:
        path = sm.PHOTO_DIR / name
        if path.exists():
            cloud.put(name, path.read_bytes())

    def copy(data):
        if data["players"] and (everything or data["matches"]):
            raise ValueError("Firebase already has data. Nothing was changed.")
        for part in parts:
            data[part] = local[part]
        sm.log(data, "computer", f"uploaded: {', '.join(parts)}")

    cloud.update(copy)
    print(f"Uploaded {', '.join(parts)} and {len(names)} picture(s).")


def backup(cloud, folder=FOLDER / "backups"):
    data = cloud.load()
    folder.mkdir(exist_ok=True)
    stamp = sm.now_in_thailand().strftime("%Y-%m-%d_%H%M%S")
    target = folder / f"firebase_{stamp}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    sm.PHOTO_DIR.mkdir(exist_ok=True)
    names = [p["photo"] for p in data["places"] if p["photo"]]
    for name in names + list(data["images"].values()):
        content = cloud.get(name)
        if content:
            (sm.PHOTO_DIR / name).write_bytes(content)
    print(f"Saved {target} and the pictures. Keep this file private.")


def reset_teacher(cloud):
    new = getpass("New teacher PIN (typing is hidden): ")
    if new != getpass("Type it again: "):
        sys.exit("The two PINs are different. Nothing changed.")

    def change(data):
        name = next((n for n, p in data["players"].items()
                     if p["role"] == "teacher"), None)
        if not name:
            raise ValueError("There is no teacher account yet.")
        accounts.check_new_pin(new, name)
        accounts.set_pin(data["players"][name], new)
        data["players"][name]["must_change"] = False
        sm.log(data, name, "PIN reset from the teacher's computer")
        return name

    print(f"Done. Log in as {cloud.update(change)} with the new PIN.")


def main(args):
    try:
        if len(args) == 2 and args[0] == "secrets":
            make_secrets(args[1])
        elif args == ["check"]:
            check(open_cloud())
        elif args in (["upload"], ["upload", "--all"]):
            upload(open_cloud(), "--all" in args)
        elif args == ["backup"]:
            backup(open_cloud())
        elif args == ["reset-teacher"]:
            reset_teacher(open_cloud())
        else:
            print(__doc__)
    except (ValueError, OSError) as error:
        sys.exit(f"Problem: {error}")


if __name__ == "__main__":
    main(sys.argv[1:])
