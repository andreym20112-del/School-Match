"""Where the data is saved: on this computer, or in Firebase.

Both have the same four functions, so the rest of the app does not care:
  prepare()   get ready
  load()      read everything
  update(f)   run f(data) and save the changes, all or nothing
  history()   the latest changes
"""
import database


class Local:
    """A SQLite file on this computer."""

    def __init__(self, path, old_json=None):
        self.path, self.old_json = path, old_json

    def prepare(self):
        database.create(self.path, self.old_json)

    def load(self):
        return database.load(self.path)

    def update(self, change):
        with database.transaction(self.path) as data:
            return change(data)

    def history(self, limit=100):
        return database.history(self.path, limit)
