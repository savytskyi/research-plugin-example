"""A dependency-free plugin. Run by the host over newline-delimited JSON."""

import json
import math
from pathlib import Path
import sqlite3
import sys


class Service:
    def __init__(self):
        self.db = None
        self.amplitude = 10

    def hello(self, params):
        if params["apiVersion"] != 1:
            raise ValueError("Unsupported protocol")
        self.amplitude = float(params["settings"]["amplitude"])
        if not math.isfinite(self.amplitude) or not 0 < self.amplitude <= 1000:
            raise ValueError("Amplitude must be between 0 and 1000")
        self.db = sqlite3.connect(Path(params["dataDirectory"]) / "synthetic.sqlite")
        with self.db:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS samples (scheduled INTEGER PRIMARY KEY, value REAL NOT NULL)"
            )
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS sample_metadata (name TEXT PRIMARY KEY, value TEXT NOT NULL)"
            )
            self.db.execute("INSERT OR REPLACE INTO sample_metadata VALUES ('source', 'synthetic')")
        return {"apiVersion": 1}

    def health(self, _params):
        latest, = self.db.execute("SELECT max(scheduled) FROM samples").fetchone()
        updates = {} if latest is None else dict.fromkeys(("series", "shipping-sample"), str(latest))
        return {"healthy": True, "updates": updates}

    def job(self, params):
        if params["id"] != "collect":
            raise ValueError("Unknown job")
        scheduled = params["scheduled"]
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO samples VALUES (?, ?)",
                (scheduled, round(100 + self.amplitude * math.sin(scheduled / 600), 3)),
            )
        return {}

    def request(self, params):
        if params["method"] != "GET" or params["path"] != "/series":
            return {"status": 404, "data": {"error": "Unknown endpoint"}}
        rows = self.db.execute(
            "SELECT scheduled, value FROM samples ORDER BY scheduled DESC LIMIT 200"
        ).fetchall()
        return {
            "status": 200,
            "data": {
                "count": len(rows),
                "points": [[time * 1000, value] for time, value in reversed(rows)],
            },
        }


def main():
    service = Service()
    handlers = {name: getattr(service, name) for name in ("hello", "health", "job", "request")}
    try:
        for line in sys.stdin:
            message = json.loads(line)
            try:
                result = handlers[message["method"]](message["params"])
                response = {"id": message["id"], "ok": True, "result": result}
            except (KeyError, ValueError, sqlite3.Error):
                response = {"id": message["id"], "ok": False}
            print(json.dumps(response, allow_nan=False), flush=True)
    finally:
        if service.db is not None:
            service.db.close()


if __name__ == "__main__":
    main()
