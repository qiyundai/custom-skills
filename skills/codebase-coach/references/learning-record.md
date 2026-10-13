# Local learning record

Run with Python 3.10+ and its standard library, with Git available for repository and storage inspection. Substitute the installed skill directory and absolute project directory; use proper shell quoting. The helper performs no network operations.

```text
python <skill>/scripts/learning_record.py --project <project> status --level 2 --file src/cache.py --focus cache
python <skill>/scripts/learning_record.py --project <project> topic --topic dependencies/cache
python <skill>/scripts/learning_record.py --project <project> progress --level 2
python <skill>/scripts/learning_record.py --project <project> preferences --level 2 --cadence light
python <skill>/scripts/learning_record.py --project <project> record --id <attempt-uuid> --session <session-uuid> --topic dependencies/cache --level 2 --score 1 --assistance independent --format recall --confidence low --objective "Explain cache invalidation ownership" --feedback "Recognized cache purpose; missed invalidation boundary" --source "src/cache.py:invalidate" --revision <commit>
python <skill>/scripts/learning_record.py --project <project> remove-attempt --id <attempt-uuid>
python <skill>/scripts/learning_record.py --project <project> forget
```

Generate a fresh UUID for each learning session and each question; keep the question UUID on record retries. An identical repeated write is ignored; conflicting data for an existing ID is rejected. To correct an assessment, remove that attempt and record the corrected one with the same ID and session. Use `remove-attempt` only for an assessment correction/withdrawal or the user's deletion request; use `forget` only when the developer requests resetting this project's record. Other projects remain intact. `forget` deletes the database's project rows, not filesystem backups or prior chat content; secure erasure is not promised.

## Bounded retrieval

| View | Purpose | Maximum detail |
| --- | --- | --- |
| `status` | Start or materially refocus a task | Five topic summaries, preferences, counts, and a project-wide level recommendation; no raw attempts. |
| `topic --topic <id>` | Inspect evidence for one selected topic | Three most recent attempts for that exact topic, newest first. |
| `progress --level <n>` | Answer an explicit progress request | Six calendar months of aggregates at one level, including the current partial month. |

The rendered JSON is capped at **6,000 ASCII bytes including JSON escapes and the output newline**. This is a byte budget, not an exact token count. The renderer drops lower-priority items and, if necessary, excerpts objectives/feedback; `truncated: true` reports budget reductions. `more_topics: true` means additional matches exist or topic items were omitted. Omission never deletes archive entries. Extreme field sizes may leave no detail within budget; acknowledge the limitation instead of dumping the archive. Every view returns valid JSON. The helper's read views do not create an on-disk database when none exists.

For `status`, pass up to eight combined, repeatable filters:

- `--topic flow/cache`: exact topic ID, highest priority.
- `--file src/cache.py`: repo-relative path matching any recorded source for a topic, even if its latest source differs. Both slash styles are accepted in paths; an optional `:symbol` suffix is allowed in recorded sources. Paths are case sensitive; match the repository's spelling. This is file matching, not directory or glob matching.
- `--focus cache`: case-insensitive literal substring of the topic ID, latest objective, or latest source. This is not semantic search and `%`/`_` are not wildcards.

Filters combine as **OR**. Ranking prefers exact topics, then file matches, then keywords; within a rank it favors due reviews, latest gaps/assistance, and older due dates. No matches returns an empty topic list with no unrelated fallback. Without filters, `status` selects up to five review candidates across the project; do not assume they matter to the current task. The level recommendation always uses the bounded project-wide calibration sample and is explicitly labeled as such.

Use one briefing per task scope. Fetch topic evidence only if the briefing is insufficient. Record writes return a small acknowledgment, not another briefing. Do not repeatedly query every topic or read the database into context to reconstruct a larger history. Source revisions still need verification against the current code. The agent chooses and grades questions; these summaries reflect its judgments, not an independent assessment of understanding.

The archive remains in `attempts`. A per-topic `topic_state` table maintains counts, review timing, and the latest evidence reference incrementally in the same transaction as each new answer. Corrections replay only the affected topic; forgetting a project deletes its archive, summaries, and preferences together. Recommendations read at most 12 eligible rows; topic evidence reads at most three; default retrieval reads at most six summaries (the sixth only detects omitted matches). Aggregations and filtering run locally in SQL. SQL work may grow with the matching archive, but unselected history is not loaded into Python or sent into model context during normal retrieval.

On opening a version-1 store, a transaction builds version-2 topic summaries and indexes by streaming the existing archive once. Attempts and preferences are preserved. A failed migration rolls back rather than partially upgrading or discarding history.

## Storage and identity

Default directory:

- Windows: `%LOCALAPPDATA%/codebase-coach`, falling back to `~/AppData/Local/codebase-coach`.
- Other platforms: `$XDG_STATE_HOME/codebase-coach`, falling back to `~/.local/state/codebase-coach`.
- Optional override: `CODEBASE_COACH_STATE_DIR`, an absolute local directory outside repositories. Avoid shared or synchronized folders.

The file is `learning.sqlite3`. The helper resolves paths and rejects storage beneath the active project, its Git metadata, or any detectable Git repository, including a symlink into one. It fails closed on Git inspection errors. No fallback writes into the checkout. OS user permissions apply; the database is not encrypted. Do not claim protection against another program copying the file or a future repository being initialized around it.

Git identity is a hash of the normalized, resolved common Git directory; the remote URL is neither read nor stored. Linked worktrees share progress, projects with identical directory names do not, and different clones stay independent. Moving a clone changes its identity. For a non-Git project, consistently supply its root directory because there is no automatic root marker. The helper stores neither a user account identifier nor an absolute project path. One OS user's local store represents one learner; use a separate state directory when sharing an account.

SQLite transactions and a bounded busy timeout protect concurrent writers. An unsupported schema, corrupt database, or unavailable store is an error, never a reason to overwrite existing history. Report the issue and coach in memory.

## Interpretation

Grade `0` for an attempted but incorrect answer or an explicit "I don't know"; `1` for a partial model with a material gap; `2` for a correct explanation; `3` for correct reasoning plus justified transfer, an edge case, or a tradeoff when the question asks for it. A correct basic question merits `2`; do not require unasked advanced reasoning. Scores 2 and 3 both count as correct for calibration.

Use assistance `independent`, `hinted`, `lookup`, or `revealed`, and format `recall` or `recognition`. Immediately repeating a taught answer is assisted. Multiple-choice recognition is excluded from calibration. Skipped, unanswered, obsolete, and unresolved disputed questions must not be recorded as failures. Record confidence `low`, `medium`, or `high` only when the developer states it; otherwise use `unknown`. Reuse attempt IDs on write retries.

Question level and learner self-confidence are separate fields. Topic IDs are short consistent labels such as `vocabulary/rpc`, `flow/checkout`, or `testing/retries`; use existing IDs where appropriate.

Recommendations use up to 12 most recent independent, free-response answers at the selected level within 90 days. At least 6 answers, 2 sessions, and 2 topics are needed. At least 85% correct suggests trying one level higher; below 50% suggests one lower; otherwise keep the chosen level. Bounds are 1–5. These thresholds are transparent heuristics, not psychometric scores. The developer chooses whether to apply the suggestion. An age filter cannot detect changed code: disregard inapplicable records when the source contract has changed.

For each topic, successive independent correct answers on different days schedule review after 1, 3, 7, 14, then 30 days. Assisted answers or mistakes reset review to one day. Same-day repeats do not advance the interval. Topic summaries are practice evidence, not permanent mastery. Select due topics opportunistically during related work; do not create a reminder or wakeup.

Use `progress` to discuss trends at one familiarity level. It returns counts for attempts, independent recall, independently correct recall, assisted answers, and recognition. Assisted and recognition categories can overlap; do not sum them as mutually exclusive buckets. The current month is partial; months without answers are absent, not failed practice. Divide independently correct recall by independent recall only when that denominator is nonzero, and disclose small samples. Full history remains local until deleted; the six-month progress view is a retrieval window, not a retention limit. No-tracking mode bypasses the helper entirely, including reading history, unless the developer explicitly asks to inspect it.
