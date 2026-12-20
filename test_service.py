"""Exercise the reference protocol using only the Python standard library."""

import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class ServiceTest(unittest.TestCase):
    def call(self, directory, *requests):
        lines = [
            {"id": index, "method": method, "params": params}
            for index, (method, params) in enumerate(requests)
        ]
        process = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("service.py"))],
            input="".join(json.dumps(line) + "\n" for line in lines),
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
            cwd=directory,
        )
        responses = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([frame["id"] for frame in responses], list(range(len(lines))))
        self.assertTrue(all(frame["ok"] for frame in responses))
        return [frame["result"] for frame in responses]

    def test_retains_v1_data_and_updates_once_per_slot(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "synthetic.sqlite"
            connection = sqlite3.connect(database)
            try:
                connection.execute(
                    "CREATE TABLE samples (scheduled INTEGER PRIMARY KEY, value REAL NOT NULL)"
                )
                connection.execute("INSERT INTO samples VALUES (60, 101.0)")
                connection.commit()
            finally:
                connection.close()
            hello = (
                "hello",
                {"apiVersion": 1, "dataVersion": 2, "dataDirectory": directory,
                 "settings": {"amplitude": "10"}},
            )
            sample = ("job", {"id": "collect", "scheduled": 120})
            read = ("request", {"method": "GET", "path": "/series"})
            _, _, _, state = self.call(directory, hello, sample, sample, ("health", {}))
            self.assertEqual(state["updates"], {"series": "120", "shipping-sample": "120"})
            _, response = self.call(directory, hello, read)
            self.assertEqual(response["status"], 200)
            self.assertEqual(response["data"]["count"], 2)
            self.assertEqual(response["data"]["points"][0], [60000, 101.0])
