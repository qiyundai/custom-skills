#!/usr/bin/env python3
"""Private, local-only learning records. Python standard library; no networking."""

import argparse
from contextlib import closing
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import uuid

MAX_OUTPUT_BYTES = 6000
MAX_TOPICS = 5
MAX_EVIDENCE = 3


def git(path, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["LC_ALL"] = "C"
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", *args],
        capture_output=True, text=True, env=env, timeout=10,
    )
    if result.returncode:
        if "not a git repository" in result.stderr.lower():
            return None
        raise ValueError("Git inspection failed; refusing to guess a safe storage path.")
    return result.stdout.strip()


def identity(project):
    project = Path(project).resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Project must be a directory.")
    common = git(project, "--path-format=absolute", "--git-common-dir")
    anchor = Path(common).resolve() if common else project
    key = hashlib.sha256(os.path.normcase(str(anchor)).encode()).hexdigest()
    return project, anchor, key


def storage(project, anchor):
    override = os.environ.get("CODEBASE_COACH_STATE_DIR")
    if override:
        root = Path(override)
        if not root.is_absolute():
            raise ValueError("CODEBASE_COACH_STATE_DIR must be absolute.")
    elif os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "codebase-coach"
    else:
        root = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state")) / "codebase-coach"
    root = root.resolve()
    db = root / "learning.sqlite3"
    if db.is_symlink() or db.resolve() != db:
        raise ValueError("Refusing a redirected database file.")
    if root.is_relative_to(project) or root.is_relative_to(anchor):
        raise ValueError("Learning records must stay outside the project and its Git metadata.")
    existing = root
    while not existing.exists():
        existing = existing.parent
    if not existing.is_dir():
        raise ValueError("Storage parent must be a directory.")
    if git(existing, "--absolute-git-dir") is not None:
        raise ValueError("Learning records must stay outside all Git repositories.")
    # Detect .git metadata directories even when rev-parse would not recognize them.
    if any(p.name.lower() == ".git" for p in (root, *root.parents)):
        raise ValueError("Learning records cannot be stored under .git.")
    return db


def connect(db=None):
    if db is not None:
        db.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    conn = sqlite3.connect(db if db is not None else ":memory:", timeout=5)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN IMMEDIATE")
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2):
            raise ValueError("Unsupported learning record schema; history was not changed.")
        with conn:
            if version == 0:
                if conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone():
                    raise ValueError("Unrecognized database; history was not changed.")
                conn.execute("CREATE TABLE preferences (project TEXT PRIMARY KEY, level INTEGER, cadence TEXT)")
                conn.execute("""CREATE TABLE attempts (
                    project TEXT, id TEXT, session TEXT, created TEXT, topic TEXT,
                    level INTEGER, score INTEGER, help TEXT, format TEXT, confidence TEXT,
                    objective TEXT, feedback TEXT, source TEXT, revision TEXT,
                    PRIMARY KEY(project, id))""")
            if version < 2:
                conn.execute("""CREATE TABLE topic_state (
                    project TEXT, topic TEXT, attempts INTEGER, independent_correct INTEGER,
                    streak INTEGER, last_success_day TEXT, due TEXT, latest_id TEXT,
                    PRIMARY KEY(project, topic))""")
                conn.execute("CREATE INDEX attempts_topic_time ON attempts(project, topic, created, id)")
                conn.execute("CREATE INDEX attempts_level_time ON attempts(project, level, created, id)")
                # Stream old evidence once; the migration and its summaries commit together.
                for row in conn.execute("SELECT * FROM attempts ORDER BY project, topic, created, id"):
                    update_topic(conn, row)
                conn.execute("PRAGMA user_version=2")
        if db is not None and os.name != "nt":
            db.chmod(0o600)
        return conn
    except Exception:
        conn.close()
        raise


def recommendation(eligible, selected):
    """The caller supplies at most twelve recent, independent recall attempts."""
    correct = sum(r["score"] >= 2 for r in eligible)
    enough = (len(eligible) >= 6 and len({r["session"] for r in eligible}) >= 2
              and len({r["topic"] for r in eligible}) >= 2)
    suggested = None
    reason = "Insufficient recent independent recall at the selected level."
    if enough:
        rate = correct / len(eligible)
        suggested = min(5, selected + 1) if rate >= .85 else max(1, selected - 1) if rate < .5 else selected
        reason = "Heuristic suggestion only; learner chooses whether to apply it."
    return {"selected_level": selected, "suggested_level": suggested,
            "sample_size": len(eligible), "correct": correct, "reason": reason,
            "scope": "project; not proof of familiarity with the current subsystem"}


def update_topic(conn, row):
    previous = conn.execute("SELECT * FROM topic_state WHERE project=? AND topic=?",
                            (row["project"], row["topic"])).fetchone()
    state = dict(previous) if previous else dict(project=row["project"], topic=row["topic"],
        attempts=0, independent_correct=0, streak=0, last_success_day=None)
    state["attempts"] += 1
    date = datetime.fromisoformat(row["created"])
    if row["help"] == "independent" and row["format"] == "recall" and row["score"] >= 2:
        state["independent_correct"] += 1
        if state["last_success_day"] != date.date().isoformat():
            state["streak"] += 1
            state["last_success_day"] = date.date().isoformat()
    else:
        state["streak"] = 0
        state["last_success_day"] = None
    interval = [1, 3, 7, 14, 30][max(0, min(state["streak"] - 1, 4))]
    state.update(due=(date + timedelta(days=interval)).isoformat(), latest_id=row["id"])
    conn.execute("""INSERT OR REPLACE INTO topic_state
        (project, topic, attempts, independent_correct, streak, last_success_day, due, latest_id)
        VALUES (:project, :topic, :attempts, :independent_correct, :streak, :last_success_day, :due, :latest_id)""", state)


def rebuild_topic(conn, project, topic):
    """Corrections replay only the affected topic; no history enters model context."""
    conn.execute("DELETE FROM topic_state WHERE project=? AND topic=?", (project, topic))
    for row in conn.execute("SELECT * FROM attempts WHERE project=? AND topic=? ORDER BY created, id",
                            (project, topic)):
        update_topic(conn, row)


def focus_expression(args):
    """Parameterized literal matching. Topic > historical file > current keywords."""
    clauses, params = [], []
    topics, files, words = args.topics or [], args.files or [], args.focus or []
    if len(topics) + len(files) + len(words) > 8:
        raise ValueError("Supply at most eight topic, file, and keyword filters combined.")
    for topic in topics:
        clauses.append("WHEN s.topic=? THEN 3")
        params.append(topic)
    for file in files:
        file = file.replace("\\", "/").removeprefix("./")
        clauses.append("""WHEN EXISTS (SELECT 1 FROM attempts f
            WHERE f.project=s.project AND f.topic=s.topic
            AND (replace(f.source, char(92), '/')=?
                 OR instr(replace(f.source, char(92), '/'), ?)=1)) THEN 2""")
        params.extend((file, file + ":"))
    for word in words:
        clauses.append("WHEN instr(lower(s.topic || ' ' || a.objective || ' ' || a.source), lower(?)) > 0 THEN 1")
        params.append(word)
    return ("CASE " + " ".join(clauses) + " ELSE 0 END" if clauses else "0"), params


def retrieve(conn, key, args, now=None):
    now = now or datetime.now(timezone.utc)
    prefs = conn.execute("SELECT level, cadence FROM preferences WHERE project=?", (key,)).fetchone()
    prefs = dict(prefs) if prefs else {"level": None, "cadence": "light"}
    level = args.level or prefs["level"] or 2
    counts = conn.execute("SELECT coalesce(sum(attempts),0), count(*) FROM topic_state WHERE project=?", (key,)).fetchone()
    eligible = conn.execute("""SELECT score, session, topic FROM attempts
        WHERE project=? AND level=? AND help='independent' AND format='recall'
        AND created>=? AND created<=? ORDER BY created DESC, id DESC LIMIT 12""",
        (key, level, (now - timedelta(days=90)).isoformat(), now.isoformat())).fetchall()
    output = dict(preferences=prefs, total_attempts=counts[0], total_topics=counts[1],
                  recommendation=recommendation(eligible, level))
    if args.command == "progress":
        # Six calendar months, including the current partial month, at one level.
        month_index = now.year * 12 + now.month - 1 - 5
        start = now.replace(year=month_index // 12, month=month_index % 12 + 1,
                            day=1, hour=0, minute=0, second=0, microsecond=0)
        output["level"] = level
        output["since"] = start.isoformat()
        output["trends"] = [dict(r) for r in conn.execute("""SELECT substr(created,1,7) AS month,
            count(*) AS attempts,
            sum(help='independent' AND format='recall') AS independent_recall,
            sum(help='independent' AND format='recall' AND score>=2) AS independent_correct,
            sum(help!='independent') AS assisted, sum(format='recognition') AS recognition
            FROM attempts WHERE project=? AND level=? AND created>=? AND created<=?
            GROUP BY substr(created,1,7) ORDER BY month LIMIT 6""",
            (key, level, start.isoformat(), now.isoformat()))]
        return output
    if args.command == "topic":
        output["topic"] = args.topic
        state = conn.execute("SELECT attempts, independent_correct, due FROM topic_state WHERE project=? AND topic=?",
                             (key, args.topic)).fetchone()
        output["summary"] = dict(state) if state else None
        output["recent_attempts"] = [dict(r) for r in conn.execute("""SELECT id, created, level, score,
            help, format, confidence, objective, feedback, source, revision FROM attempts
            WHERE project=? AND topic=? ORDER BY created DESC, id DESC LIMIT ?""", (key, args.topic, MAX_EVIDENCE))]
        return output
    rank, params = focus_expression(args)
    filtered = bool(params)
    output["selection"] = "task matches only" if filtered else "due reviews; no task filter supplied"
    output["topics"] = []
    # Fetch only six rows (one extra signals omitted matches), never all topics.
    for row in conn.execute("""WITH candidates AS (
        SELECT s.topic, s.attempts, s.independent_correct, s.due,
            a.level, a.score, a.help, a.format, a.objective, a.feedback, a.source, a.revision,
            """ + rank + """ AS relevance FROM topic_state s JOIN attempts a
            ON a.project=s.project AND a.id=s.latest_id WHERE s.project=?)
        SELECT * FROM candidates WHERE relevance>0 OR ?=0
        ORDER BY relevance DESC, (due<=?) DESC,
            (score<2 OR help!='independent' OR format!='recall') DESC, due, topic LIMIT ?""",
        (*params, key, int(filtered), now.isoformat(), MAX_TOPICS + 1)):
        item = dict(row)
        item["review_due"] = item["due"] <= now.isoformat()
        # Briefing excerpts only. Full evidence is available via the topic command.
        for field in ("objective", "feedback"):
            if len(item[field]) > 120:
                item[field] = item[field][:117] + "..."
        output["topics"].append(item)
    output["more_topics"] = len(output["topics"]) > MAX_TOPICS
    output["topics"] = output["topics"][:MAX_TOPICS]
    return output


def render(output):
    """Hard cap includes the newline and JSON escaping; never cut JSON mid-record."""
    output = dict(output)
    for field in ("topics", "recent_attempts", "trends"):
        if field in output:
            output[field] = list(output[field])
    def encoded():
        return json.dumps(output, ensure_ascii=True, separators=(",", ":"))
    while len(encoded()) + 2 > MAX_OUTPUT_BYTES:
        output["truncated"] = True
        for field in ("topics", "recent_attempts", "trends"):
            if output.get(field):
                if len(output[field]) == 1:
                    item = dict(output[field][0])
                    excerpts = [k for k in ("objective", "feedback") if len(item.get(k, "")) > 60]
                    if excerpts:
                        for key in excerpts:
                            item[key] = item[key][:57] + "..."
                        output[field][0] = item
                        break
                output[field].pop()
                if field == "topics":
                    output["more_topics"] = True
                break
        else:
            # Paths/errors can be long; preserve the operation result and valid JSON.
            long_fields = [k for k, v in output.items() if isinstance(v, str) and len(v) > 160]
            if not long_fields:
                raise ValueError("Response metadata exceeds the output budget.")
            field = max(long_fields, key=lambda k: len(output[k]))
            output[field] = output[field][:157] + "..."
    return encoded()


def bounded_text(value):
    if not value.strip() or len(value) > 300 or any(ord(c) < 32 for c in value):
        raise argparse.ArgumentTypeError("Use 1–300 characters without control characters.")
    return value


def uuid_text(value):
    try:
        return str(uuid.UUID(value))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Expected a UUID.") from exc


def topic_text(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9/_-]{0,79}", value):
        raise argparse.ArgumentTypeError("Use a short lowercase topic such as flow/checkout.")
    return value


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    commands = p.add_subparsers(dest="command", required=True)
    status = commands.add_parser("status")
    status.add_argument("--level", type=int, choices=range(1, 6))
    status.add_argument("--topic", dest="topics", action="append", type=topic_text)
    status.add_argument("--file", dest="files", action="append", type=bounded_text)
    status.add_argument("--focus", action="append", type=bounded_text)
    detail = commands.add_parser("topic")
    detail.add_argument("--topic", required=True, type=topic_text)
    detail.add_argument("--level", type=int, choices=range(1, 6))
    progress = commands.add_parser("progress")
    progress.add_argument("--level", type=int, choices=range(1, 6))
    prefs = commands.add_parser("preferences")
    prefs.add_argument("--level", type=int, choices=range(1, 6))
    prefs.add_argument("--cadence", choices=("light", "standard", "keen"))
    record = commands.add_parser("record")
    record.add_argument("--id", required=True, type=uuid_text)
    record.add_argument("--session", required=True, type=uuid_text)
    record.add_argument("--topic", required=True, type=topic_text)
    record.add_argument("--level", required=True, type=int, choices=range(1, 6))
    record.add_argument("--score", required=True, type=int, choices=range(4))
    record.add_argument("--assistance", dest="help_kind", required=True,
                        choices=("independent", "hinted", "lookup", "revealed"))
    record.add_argument("--format", required=True, choices=("recall", "recognition"))
    record.add_argument("--confidence", default="unknown", choices=("unknown", "low", "medium", "high"))
    for key in ("objective", "feedback", "source", "revision"):
        record.add_argument("--" + key, required=True, type=bounded_text)
    remove = commands.add_parser("remove-attempt")
    remove.add_argument("--id", required=True, type=uuid_text)
    commands.add_parser("forget")
    return p


def run(args):
    project, anchor, key = identity(args.project)
    db = storage(project, anchor)
    output = {"project_key": key, "storage": str(db)}
    if not db.exists() and args.command in ("status", "topic", "progress", "forget", "remove-attempt"):
        if args.command in ("status", "topic", "progress"):
            with closing(connect()) as conn:
                output.update(retrieve(conn, key, args))
        else:
            output["deleted"] = 0
        return output
    with closing(connect(db)) as conn, conn:
        if args.command == "preferences":
            previous = conn.execute("SELECT level, cadence FROM preferences WHERE project=?", (key,)).fetchone()
            level = args.level if args.level is not None else previous["level"] if previous else None
            cadence = args.cadence or (previous["cadence"] if previous else "light")
            conn.execute("INSERT OR REPLACE INTO preferences VALUES (?, ?, ?)", (key, level, cadence))
            output["preferences"] = {"level": level, "cadence": cadence}
        elif args.command == "record":
            record = {"project": key, "id": args.id, "session": args.session,
                      "topic": args.topic, "level": args.level, "score": args.score,
                      "help": args.help_kind, "format": args.format, "confidence": args.confidence,
                      "objective": args.objective, "feedback": args.feedback,
                      "source": args.source, "revision": args.revision}
            # Acquire the write lock before checking idempotence across processes.
            conn.execute("BEGIN IMMEDIATE")
            old = conn.execute("SELECT * FROM attempts WHERE project=? AND id=?", (key, args.id)).fetchone()
            if old:
                if any(old[k] != v for k, v in record.items()):
                    raise ValueError("Attempt ID already exists with different data; remove it before correcting.")
                output["recorded"] = False
            else:
                record["created"] = datetime.now(timezone.utc).isoformat()
                keys = list(record)
                conn.execute("INSERT INTO attempts (" + ",".join(keys) + ") VALUES ("
                             + ",".join("?" for _ in keys) + ")", list(record.values()))
                latest = conn.execute("""SELECT a.created, a.id FROM topic_state s JOIN attempts a
                    ON s.project=a.project AND s.latest_id=a.id WHERE s.project=? AND s.topic=?""",
                    (key, args.topic)).fetchone()
                if latest and (record["created"], record["id"]) < tuple(latest):
                    rebuild_topic(conn, key, args.topic)
                else:
                    update_topic(conn, record)
                output["recorded"] = True
            output["attempt_id"] = args.id
        elif args.command == "remove-attempt":
            conn.execute("BEGIN IMMEDIATE")
            old = conn.execute("SELECT topic FROM attempts WHERE project=? AND id=?", (key, args.id)).fetchone()
            output["deleted"] = conn.execute("DELETE FROM attempts WHERE project=? AND id=?", (key, args.id)).rowcount
            if old:
                rebuild_topic(conn, key, old["topic"])
        elif args.command == "forget":
            output["deleted"] = conn.execute("DELETE FROM attempts WHERE project=?", (key,)).rowcount
            conn.execute("DELETE FROM preferences WHERE project=?", (key,))
            conn.execute("DELETE FROM topic_state WHERE project=?", (key,))
        else:
            output.update(retrieve(conn, key, args))
    return output


def main():
    try:
        print(render(run(parser().parse_args())))
    except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
        print(render({"error": str(exc), "action": "Continue coaching without persistent history."}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
