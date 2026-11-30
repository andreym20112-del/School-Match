"""Run on the school computer if the teacher PIN is forgotten:
    python reset_teacher.py
"""
from getpass import getpass
from pathlib import Path

import accounts
import database
import school_match as sm

DB = Path(__file__).with_name("school_match.db")


def main():
    if not DB.exists():
        print("There is no database yet. Start the app first.")
        return
    new = getpass("New teacher PIN (typing is hidden): ")
    if new != getpass("Type it again: "):
        print("The two PINs are different. Nothing changed.")
        return
    try:
        with database.transaction(DB) as data:
            name = next((n for n, p in data["players"].items()
                         if p["role"] == "teacher"), None)
            if not name:
                raise ValueError("There is no teacher account yet.")
            accounts.check_new_pin(new, name)
            accounts.set_pin(data["players"][name], new)
            data["players"][name]["must_change"] = False
            sm.log(data, name, "PIN reset on the school computer")
    except ValueError as error:
        print(error)
        return
    print(f"Done. Log in as {name} with the new PIN.")


if __name__ == "__main__":
    main()
