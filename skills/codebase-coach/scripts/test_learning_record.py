"""Behavioral checks using synthetic learner records outside the checkout."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import uuid
from unittest.mock import patch

import learning_record as lr


def store_rows(conn, rows, project="test"):
    for row in rows:
        row = {"confidence": "unknown", **row, "project": project}
        conn.execute("INSERT INTO attempts (" + ",".join(row) + ") VALUES ("
                     + ",".join("?" for _ in row) + ")", list(row.values()))
        lr.update_topic(conn, row)
    conn.commit()


def query(conn, *args, project="test", now=None):
    return lr.retrieve(conn, project, lr.parser().parse_args(["--project", "fixture", *args]), now)


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="coach-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.state = self.root / "state"
        self.env = {**os.environ, "CODEBASE_COACH_STATE_DIR": str(self.state)}
        self.patch = patch.dict(os.environ, {"CODEBASE_COACH_STATE_DIR": str(self.state)})
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def cli(self, *args, project=None, success=True):
        result = subprocess.run([sys.executable, str(Path(lr.__file__)), "--project",
                                 str(project or self.project), *args],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return json.loads(result.stdout if success else result.stderr)

    def record_args(self, attempt=None):
        return ["record", "--id", attempt or str(uuid.uuid4()), "--session", str(uuid.uuid4()),
                "--topic", "flow/cache", "--level", "2", "--score", "2",
                "--assistance", "independent", "--format", "recall",
                "--objective", "Explain ownership", "--feedback", "Correct boundary",
                "--source", "src/cache.py:invalidate", "--revision", "synthetic-test"]

    def test_status_without_database_does_not_write(self):
        status = self.cli("status")
        self.assertEqual(status["total_attempts"], 0)
        self.assertIsNone(status["recommendation"]["suggested_level"])
        self.assertFalse(self.state.exists())

    def test_round_trip_idempotence_and_conflict(self):
        args = self.record_args()
        self.assertTrue(self.cli(*args)["recorded"])
        self.assertFalse(self.cli(*args)["recorded"])
        args[args.index("--score") + 1] = "0"
        self.assertIn("different data", self.cli(*args, success=False)["error"])
        self.assertEqual(self.cli("status")["total_attempts"], 1)
        self.assertEqual(self.cli("remove-attempt", "--id", args[2])["deleted"], 1)
        self.assertTrue(self.cli(*args)["recorded"])
        self.assertEqual(self.cli("topic", "--topic", "flow/cache")["recent_attempts"][0]["score"], 0)

    def test_project_isolation_preferences_and_forget(self):
        second = self.root / "second"
        second.mkdir()
        self.cli("preferences", "--level", "4", "--cadence", "keen")
        self.cli("preferences", "--cadence", "light")
        self.cli(*self.record_args())
        self.cli(*self.record_args(), project=second)
        self.assertEqual(self.cli("status")["preferences"], {"level": 4, "cadence": "light"})
        self.cli("forget")
        self.assertEqual(self.cli("status")["total_attempts"], 0)
        self.assertEqual(self.cli("status", project=second)["total_attempts"], 1)

    def test_simultaneous_initialization_and_writes(self):
        args = self.record_args()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.cli(*args), range(4)))
        self.assertEqual(sum(r["recorded"] for r in results), 1)
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda _: self.cli(*self.record_args()), range(8)))
        self.assertEqual(self.cli("status")["total_attempts"], 9)

    def init_git(self, path):
        subprocess.run(["git", "init", str(path)], check=True, capture_output=True)

    def test_storage_rejects_active_and_other_repositories(self):
        for root in (self.project / "history", self.root / "other" / "history"):
            if root.parent != self.project:
                self.init_git(root.parent)
            self.env["CODEBASE_COACH_STATE_DIR"] = str(root)
            self.assertIn("outside", self.cli(*self.record_args(), success=False)["error"])
            self.assertFalse(root.exists())

    def test_symlink_into_repository_rejected(self):
        repo = self.root / "repo"
        self.init_git(repo)
        link = self.root / "alias"
        try:
            link.symlink_to(repo, target_is_directory=True)
        except OSError:
            self.skipTest("OS does not permit symlinks for this user")
        self.env["CODEBASE_COACH_STATE_DIR"] = str(link / "history")
        self.cli(*self.record_args(), success=False)
        self.assertFalse((repo / "history").exists())

    def test_linked_worktrees_share_identity(self):
        self.init_git(self.project)
        subprocess.run(["git", "-C", str(self.project), "-c", "user.name=Test",
                        "-c", "user.email=test@example.invalid", "commit", "--allow-empty", "-m", "fixture"],
                       check=True, capture_output=True)
        worktree = self.root / "worktree"
        subprocess.run(["git", "-C", str(self.project), "worktree", "add", "--detach", str(worktree)],
                       check=True, capture_output=True)
        self.assertEqual(lr.identity(self.project)[2], lr.identity(worktree)[2])
        self.cli(*self.record_args())
        self.assertEqual(self.cli("status", project=worktree)["total_attempts"], 1)

    def test_unknown_schema_and_corruption_preserved(self):
        self.state.mkdir()
        db = self.state / "learning.sqlite3"
        with closing(sqlite3.connect(db)) as conn, conn:
            conn.execute("PRAGMA user_version=99")
        before = db.read_bytes()
        self.cli("status", success=False)
        self.assertEqual(db.read_bytes(), before)
        db.write_bytes(b"not a database")
        self.cli(*self.record_args(), success=False)
        self.assertEqual(db.read_bytes(), b"not a database")

    def test_v1_migration_preserves_history_and_builds_summaries(self):
        self.cli("preferences", "--level", "4")
        self.cli(*self.record_args())
        db = self.state / "learning.sqlite3"
        with closing(sqlite3.connect(db)) as conn, conn:
            before = conn.execute("SELECT * FROM attempts").fetchall()
            conn.execute("DROP TABLE topic_state")
            conn.execute("DROP INDEX attempts_topic_time")
            conn.execute("DROP INDEX attempts_level_time")
            conn.execute("PRAGMA user_version=1")
        result = self.cli("status")
        self.assertEqual(result["total_attempts"], 1)
        self.assertEqual(result["topics"][0]["attempts"], 1)
        self.assertEqual(result["preferences"]["level"], 4)
        with closing(sqlite3.connect(db)) as conn:
            self.assertEqual(conn.execute("SELECT * FROM attempts").fetchall(), before)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 2)

    def test_removing_attempt_recomputes_only_its_topic(self):
        self.cli("preferences", "--level", "3")
        key = lr.identity(self.project)[2]
        rows = CalibrationTests().rows(3)
        rows = [{**r, "id": str(uuid.uuid4()), "topic": "one"} for r in rows]
        with closing(lr.connect(self.state / "learning.sqlite3")) as conn:
            store_rows(conn, rows, key)
        self.cli("remove-attempt", "--id", rows[-1]["id"])
        result = self.cli("topic", "--topic", "one")
        self.assertEqual(result["summary"]["attempts"], 2)
        latest = datetime.fromisoformat(rows[-2]["created"])
        self.assertEqual(datetime.fromisoformat(result["summary"]["due"]) - latest, timedelta(days=3))

    def test_failed_migration_rolls_back_without_discarding_records(self):
        self.cli(*self.record_args())
        db = self.state / "learning.sqlite3"
        with closing(sqlite3.connect(db)) as conn, conn:
            conn.execute("DROP TABLE topic_state")
            conn.execute("DROP INDEX attempts_topic_time")
            conn.execute("DROP INDEX attempts_level_time")
            conn.execute("UPDATE attempts SET created='invalid-date'")
            conn.execute("PRAGMA user_version=1")
            before = conn.execute("SELECT * FROM attempts").fetchall()
        self.cli("status", success=False)
        with closing(sqlite3.connect(db)) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(conn.execute("SELECT * FROM attempts").fetchall(), before)
            self.assertIsNone(conn.execute("SELECT name FROM sqlite_master WHERE name='topic_state'").fetchone())


class CalibrationTests(unittest.TestCase):
    def summarize(self, rows, level):
        with closing(lr.connect()) as conn:
            store_rows(conn, rows)
            result = query(conn, "status", "--level", str(level))
            result["topics"] = {r["topic"]: r for r in result["topics"]}
            return result

    def rows(self, n=6):
        now = datetime.now(timezone.utc)
        return [{"id": str(i), "session": str(i % 2), "topic": "topic-" + str(i % 2),
                 "created": (now - timedelta(days=n - i)).isoformat(), "level": 3,
                 "score": 2, "help": "independent", "format": "recall",
                 "objective": "Synthetic", "feedback": "Correct", "source": "fixture", "revision": "test"}
                for i in range(n)]

    def test_suggestions_require_breadth_and_independent_recall(self):
        rows = self.rows()
        self.assertEqual(self.summarize(rows, 3)["recommendation"]["suggested_level"], 4)
        for field, value in (("help", "hinted"), ("format", "recognition"),
                             ("session", "same"), ("topic", "same"), ("level", 2),
                             ("created", "2000-01-01T00:00:00+00:00")):
            changed = [{**r, field: value} for r in rows]
            self.assertIsNone(self.summarize(changed, 3)["recommendation"]["suggested_level"])
        for r in rows:
            r["score"] = 0
        self.assertEqual(self.summarize(rows, 3)["recommendation"]["suggested_level"], 2)

    def test_review_intervals_and_assistance_reset(self):
        rows = [{**r, "topic": "one"} for r in self.rows(3)]
        result = self.summarize(rows, 3)["topics"]["one"]
        latest = datetime.fromisoformat(rows[-1]["created"])
        self.assertEqual(datetime.fromisoformat(result["due"]) - latest, timedelta(days=7))
        rows[-1]["help"] = "hinted"
        result = self.summarize(rows, 3)["topics"]["one"]
        self.assertEqual(datetime.fromisoformat(result["due"]) - latest, timedelta(days=1))
        rows = [{**r, "topic": "one", "created": latest.isoformat()} for r in self.rows()]
        result = self.summarize(rows, 3)["topics"]["one"]
        self.assertEqual(datetime.fromisoformat(result["due"]) - latest, timedelta(days=1))


class RetrievalTests(unittest.TestCase):
    rows = CalibrationTests.rows

    def setUp(self):
        self.conn = lr.connect()
        self.addCleanup(self.conn.close)

    def test_growth_keeps_output_bounded_without_losing_archive(self):
        base = self.rows(1)[0]
        for count in (10, 1000, 10000):
            with self.subTest(topics=count), closing(lr.connect()) as conn:
                store_rows(conn, ({**base, "id": str(i), "topic": "topic-" + str(i)} for i in range(count)))
                result = query(conn, "status")
                self.assertEqual(result["total_attempts"], count)
                self.assertEqual(result["total_topics"], count)
                self.assertEqual(len(result["topics"]), 5)
                self.assertTrue(result["more_topics"])
                self.assertNotIn("recent_attempts", result)
                self.assertLessEqual(len(lr.render(result).encode()) + 2, lr.MAX_OUTPUT_BYTES)
                self.assertEqual(conn.execute("SELECT count(*) FROM attempts").fetchone()[0], count)

    def test_scope_uses_historical_files_and_literal_keywords(self):
        rows = self.rows(4)
        rows[0].update(topic="cache", source="src/cache.py:invalidate")
        rows[1].update(topic="cache", source="src/router.py:dispatch")
        rows[2].update(topic="rpc", objective="Protocol flow")
        rows[3].update(topic="other", source="src/cache.py2", objective="a_b% boundary")
        store_rows(self.conn, rows)
        result = query(self.conn, "status", "--file", "src\\cache.py")
        self.assertEqual([t["topic"] for t in result["topics"]], ["cache"])
        ranked = query(self.conn, "status", "--topic", "rpc", "--file", "src/cache.py", "--focus", "a_b%")
        self.assertEqual([t["topic"] for t in ranked["topics"]], ["rpc", "cache", "other"])
        self.assertEqual(query(self.conn, "status", "--focus", "missing")["topics"], [])
        self.assertEqual(query(self.conn, "status", "--file", "src/missing.py")["topics"], [])
        self.assertEqual(query(self.conn, "status", "--focus", "%")["topics"][0]["topic"], "other")
        self.assertEqual(query(self.conn, "status", "--focus", "' OR 1=1 --")["topics"], [])

    def test_one_topic_evidence_is_limited_and_project_isolated(self):
        rows = [{**r, "topic": "one"} for r in self.rows(20)]
        store_rows(self.conn, rows)
        store_rows(self.conn, [{**rows[0], "feedback": "Different project"}], project="other")
        result = query(self.conn, "topic", "--topic", "one")
        self.assertEqual(result["summary"]["attempts"], 20)
        self.assertEqual([r["id"] for r in result["recent_attempts"]], ["19", "18", "17"])
        self.assertNotIn("Different project", lr.render(result))
        self.assertEqual(query(self.conn, "topic", "--topic", "absent")["recent_attempts"], [])

    def test_progress_compares_same_level_and_separates_assistance(self):
        now = datetime(2026, 10, 13, tzinfo=timezone.utc)
        base = self.rows(1)[0]
        rows = []
        for month in range(4, 11):
            for i, (level, help_kind, form, score) in enumerate([
                (3, "independent", "recall", 2), (3, "independent", "recall", 0),
                (3, "hinted", "recall", 2), (3, "independent", "recognition", 2),
                (5, "independent", "recall", 2)]):
                rows.append({**base, "id": f"{month}-{i}", "level": level, "help": help_kind,
                             "format": form, "score": score,
                             "created": now.replace(month=month, day=1).isoformat()})
        store_rows(self.conn, rows)
        result = query(self.conn, "progress", "--level", "3", now=now)
        self.assertEqual(len(result["trends"]), 6)
        self.assertEqual(result["trends"][0]["month"], "2026-05")
        for row in result["trends"]:
            self.assertEqual((row["attempts"], row["independent_recall"], row["independent_correct"],
                              row["assisted"], row["recognition"]), (4, 2, 1, 1, 1))

    def test_unicode_and_escaping_cannot_break_budget_or_json(self):
        rows = [{**r, "topic": "one", "objective": "\U0001f9e0" * 300,
                 "feedback": "\U0001f9e0" * 300, "source": "\U0001f9e0" * 300,
                 "revision": "\U0001f9e0" * 300} for r in self.rows(3)]
        store_rows(self.conn, rows)
        for command in (("status",), ("topic", "--topic", "one")):
            raw = query(self.conn, *command)
            result = lr.render(raw)
            self.assertLessEqual(len(result.encode()) + 2, lr.MAX_OUTPUT_BYTES)
            parsed = json.loads(result)
            self.assertTrue(parsed["truncated"])
        # Ordinary text still leaves useful evidence even when its objectives need excerpts.
        result = json.loads(lr.render({"recent_attempts": [{**rows[0], "source": "src/cache.py", "revision": "test"}]}))
        self.assertEqual(len(result["recent_attempts"]), 1)


if __name__ == "__main__":
    unittest.main()
