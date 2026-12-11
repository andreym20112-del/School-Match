"""Save everything in Firebase (Cloud Firestore), for the web version.

To use few reads, the data is kept in a few documents of the collection
"state", each one holding text in JSON format:
  core        places, sports, open weekends, pictures of the app
  players     all accounts
  matches_0   matches 1 to 400, matches_1: 401 to 800, and so on
Pictures are in the collection "photos" and the history in "log".

A change runs inside a Firestore transaction: if two people click at the same
time, one of them is repeated with the newest data.
"""
import json
import threading
import time

from google.api_core import exceptions
from google.cloud import firestore
from google.oauth2 import service_account

import school_match as sm

CHUNK = 400             # matches per document
LIMIT = 950_000         # a Firestore document must stay under 1 MiB
CORE_PARTS = ("places", "sports", "open_days", "images", "feedback",
              "suggestions", "sport_flags")
DEFAULT_PARTS = {"feedback": list, "suggestions": list,
                 "sport_flags": dict}  # older databases
TRIES = 5
# The web app is one program: its users save one after another. The
# transaction still protects against changes made from somewhere else.
write_lock = threading.Lock()


class StoreError(OSError):
    """Something went wrong while talking to Firebase."""


def connect(info, database="(default)"):
    """info: the service account key as a dictionary."""
    credentials = service_account.Credentials.from_service_account_info(info)
    return firestore.Client(project=info["project_id"],
                            credentials=credentials, database=database)


def empty():
    return {"players": {}, "matches": [], "places": sm.default_places(),
            "sports": {}, "open_days": [], "images": {}, "feedback": [],
            "suggestions": [], "sport_flags": {}}


def pack(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=False,
                      separators=(",", ":"))


def documents(data):
    """Split the data into the documents of the collection "state"."""
    chunks = {}
    for match in data["matches"]:
        chunks.setdefault((match["id"] - 1) // CHUNK, []).append(match)
    core = {part: data[part] for part in CORE_PARTS}
    core["chunks"] = sorted(chunks)
    texts = {"core": pack(core), "players": pack(data["players"])}
    for number, matches in chunks.items():
        texts[f"matches_{number}"] = pack(matches)
    return texts


class Cloud:
    def __init__(self, client, prefix="schoolmatch"):
        self.client = client
        self.state = client.collection(f"{prefix}_state")
        self.photos = client.collection(f"{prefix}_photos")
        self.log = client.collection(f"{prefix}_log")

    # ---------- reading ----------

    def _text(self, transaction, name):
        snapshot = self.state.document(name).get(transaction=transaction)
        return snapshot.to_dict()["json"] if snapshot.exists else None

    def _read(self, transaction):
        """Return (data, the texts as they are saved now)."""
        texts = {}
        core_text = self._text(transaction, "core")
        if core_text is None:  # first use: nothing is saved yet
            data = empty()
        else:
            texts["core"] = core_text
            texts["players"] = self._text(transaction, "players")
            core = json.loads(core_text)
            data = {part: core[part] if part in core else DEFAULT_PARTS[part]()
                    for part in CORE_PARTS}
            data["players"] = json.loads(texts["players"])
            data["matches"] = []
            for number in core["chunks"]:
                name = f"matches_{number}"
                texts[name] = self._text(transaction, name)
                data["matches"] += json.loads(texts[name])
        sm.apply_sports(data)
        return data, texts

    def _run(self, work, read_only=False):
        wrapped = firestore.transactional(work)
        for attempt in range(TRIES):
            try:
                return wrapped(self.client.transaction(
                    max_attempts=TRIES, read_only=read_only))
            except exceptions.Aborted as error:  # someone else was saving
                if attempt == TRIES - 1:
                    raise StoreError("The database is busy. Try again.") \
                        from error
                time.sleep(0.2 * (attempt + 1))
            except exceptions.GoogleAPIError as error:
                raise StoreError(f"Firebase: {error}") from error
            except ValueError as error:
                if str(error).startswith("Failed to commit"):
                    raise StoreError("The database is busy. Try again.") \
                        from error
                raise  # a rule of the app said no

    def prepare(self):
        pass  # the documents are made by the first change

    def load(self):
        return self._run(lambda transaction: self._read(transaction)[0],
                         read_only=True)

    def history(self, limit=100):
        try:
            query = self.log.order_by(
                "at", direction=firestore.Query.DESCENDING).limit(limit)
            rows = [snapshot.to_dict() for snapshot in query.stream()]
        except exceptions.GoogleAPIError as error:
            raise StoreError(f"Firebase: {error}") from error
        return [{"When": r["at"], "Who": r["actor"], "What": r["action"]}
                for r in rows]

    # ---------- writing ----------

    def update(self, change):
        """change(data) may run more than once, always with fresh data."""
        def work(transaction):
            data, before = self._read(transaction)  # all reads come first
            result = change(data)
            after = documents(data)
            for name, text in after.items():
                if before.get(name) == text:
                    continue
                if len(text.encode()) > LIMIT:
                    raise ValueError("The database is full. Tell the "
                                     "developer.")
                transaction.set(self.state.document(name), {"json": text})
            for name in set(before) - set(after):
                transaction.delete(self.state.document(name))
            for at, actor, action in data.get("new_log", []):
                transaction.set(self.log.document(),
                                {"at": at, "actor": actor, "action": action})
            return result

        with write_lock:
            return self._run(work)

    # ---------- pictures ----------

    def put(self, name, content):
        try:
            self.photos.document(name).set({"data": content})
        except exceptions.GoogleAPIError as error:
            raise StoreError(f"Firebase: {error}") from error

    def get(self, name):
        try:
            snapshot = self.photos.document(name).get()
        except exceptions.GoogleAPIError as error:
            raise StoreError(f"Firebase: {error}") from error
        return snapshot.to_dict()["data"] if snapshot.exists else None
