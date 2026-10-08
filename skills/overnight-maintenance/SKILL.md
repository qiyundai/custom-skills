---
name: overnight-maintenance
description: Run bounded, self-directed project maintenance to find and verify bug fixes, useful code simplifications, measured optimizations, and documentation corrections without adding clutter. Use for proactive maintenance passes or overnight cleanup across repositories and projects; not for ordinary focused fixes or feature development.
---

# Overnight Maintenance

Deliver complete, evidence-backed improvements, keeping each change small and easy to review. A small change size does not imply a small number of changes. A run with no justified changes is successful. Available time or usage is a ceiling, never a reason to invent work. Do not promise regression-free changes.

## Set the run contract

- Honor the user's scope, project instructions, and existing authorization. Apply this full workflow only to a requested self-directed maintenance pass, not every task that mentions cleanup.
- Default to up to four hours; support six hours or another explicitly requested limit. Record the start time and absolute deadline once. Resuming or compacting the conversation must not reset them.
- Keep each independent improvement localized and reviewable. Roughly 300 meaningful changed lines per improvement is a signal to split genuinely independent work or defer a fix that cannot be completed within the authorized scope. Count tests and docs; do not hide churn as generated output or deliver partial fixes. There is no default run-wide limit on the number of improvements or total changed lines; honor any explicit user-supplied review budget.
- Reserve the final 15 minutes, or a proportionate part of a shorter run, for checking the combined changes and reporting. Check time before each new candidate and after verification. Bound commands where supported and do not launch a long check that cannot reasonably finish in the remaining time. These instructions provide a deadline checked between actions, not a guaranteed process kill; disclose if an external runner is needed for a hard cutoff.
- For continued execution across turns, use a Goal when available and explicitly requested by the user or required by governing instructions. Its objective must name the maintenance scope, deadline, review budget, verification, and final report. Set a token budget only when the user explicitly supplies one. A skill alone cannot schedule or guarantee continuation. Continue useful work in the current turn without requiring a Goal. Absence of an authorized continuation facility is not an early-stop condition. If an actual execution limit requires another turn, preserve the run note and explain how to request a Goal for continuation; do not present that interruption as completion. Create recurring schedules only when requested; do not install background services or launch overlapping runs.
- Continue investigating and verifying useful candidates until the deadline, an explicit user-supplied budget is reached, or an evidence-backed early-stop condition applies. Completing a few fixes, having a green test suite, or keeping individual changes small is not an early-stop condition. Before declaring worthwhile candidates exhausted, review the remaining relevant project areas and record what was checked and why no further candidate warrants work. If one area is blocked, proceed with independent useful work; stop for blockage only when it prevents all useful progress. Keep a supplied usage reserve; never buy credits, redeem resets, or raise budgets to extend a run.

## Adapt to the project

1. Identify the actual project root, instructions, existing working changes, language/toolchain, and documented checks. Read established manifests, CI configuration, and contribution guidance instead of imposing a stack. Scope monorepo work to relevant components and their consumers.
2. For Git projects, fetch the appropriate remote and start a fresh isolated branch/worktree from its latest default branch. Follow an explicit preference such as `origin/main`; if that required ref is unavailable, report the blocker rather than silently choose another base. Do not copy unrelated local changes, reset the current checkout, or discard anyone's work. Record the baseline revision. A failure to fetch prevents claiming the base is current; proceed only with work that does not depend on that claim. Resume the same isolated run rather than creating another worktree every turn.
3. For non-Git projects, use the host's existing revision or recovery mechanism, or a temporary snapshot of affected files outside the project. Preserve existing changes. If reversible edits are unavailable, restrict the pass to inspection and proposals. For non-code projects, focus on inconsistencies and documentation accuracy using the available source material and native validation.
4. Establish a proportionate baseline: relevant tests, lint/type checks, builds, or native project checks. Record pre-existing failures separately. Do not claim a full green baseline if only a subset ran. Use project-prescribed dependency setup; do not upgrade dependencies or rewrite lockfiles just to establish a baseline. If setup or tests are unavailable, continue with independently verifiable candidates and explicitly narrow the confidence claim.

Do not require a new per-project configuration file. Discover conventions each run and use existing configuration. This skill has no language, framework, operating system, hosting, or connector dependency; actual verification depends on tools available in that project.

## Admit changes only with evidence

For each candidate, state in the conversation or run note: the observed problem, evidence, expected benefit, smallest complete fix, and verification method. Prefer reproducible defects and work with a clear benefit over stylistic preferences.

| Candidate | Evidence required before keeping it |
| --- | --- |
| Bug fix | A reproduction, failing meaningful test, or demonstrable contract violation; evidence that the complete fix resolves it. |
| Simplification | A concrete reduction in duplication or complexity with relevant behavior preserved; follow local conventions. |
| Optimization | A representative baseline and comparable measurement after the change, with correctness checks; avoid claims from intuition or noisy single samples. |
| Documentation | A specific mismatch with actual behavior or an authoritative source; correct the existing canonical location. |
| Test improvement | Coverage of a real missing behavior or a demonstrated unreliable test; the assertion must distinguish correct from incorrect behavior. |

Before editing, verify intended behavior from contracts, tests, callers, or documentation. Do not treat an unfamiliar design as a defect. Report ambiguous product decisions and proceed with independent work. Defer public API changes, behavior redesigns, dependency upgrades, migrations, broad architecture work, and sensitive authentication, payment, or data-retention changes unless specifically authorized and verifiable.

## Enforce the clutter budget

- Prefer a localized edit in existing code or documentation. Add a file, abstraction, wrapper, helper, configuration option, or dependency only when an admitted fix needs it and the benefit outweighs its ongoing maintenance cost. Do not introduce a reusable framework for one call site or speculative future requirements.
- Do not perform mass formatting, cosmetic renaming, opportunistic reorganizations, generic defensive checks, or incidental cleanup unrelated to the admitted fix. Preserve established style. A reduction in line count alone is not evidence of improvement.
- Prove a deletion is safe, accounting for dynamic imports, reflection, plugin registration, build tools, external consumers, and documented APIs. A text search with no matches does not prove code is unused.
- Extend the established test suite when a regression test adds confidence. For a bug, demonstrate that the new test fails against the baseline and passes with the fix where practical. Do not add a parallel test harness, tests that mirror implementation, or tests for trivial reversible edits. Never weaken assertions, suppress failures, skip checks, or change coverage thresholds to manufacture a pass.
- Keep reports, candidate lists, benchmarks, screenshots, scratch scripts, and memory consolidation outside the repository, using thread state or an isolated temporary run directory. Do not commit run journals, duplicate READMEs, changelogs, TODO inventories, agent instructions, or memory files unless requested or required by project conventions. Update existing product docs only when the accepted change warrants it.
- Record reusable lessons as evidence in the run note; do not automatically edit personal skills, project instructions, or global settings. A discovery during maintenance is not authorization to change how every future task runs.

## Execute, verify, and continue

Work on one coherent candidate at a time: reproduce or measure, make the smallest complete change, run the relevant checks, inspect the diff, then checkpoint. After each verified checkpoint, check the remaining time and continue with the next useful candidate; a checkpoint is not the end of the run. If the current candidate list is empty, investigate another relevant area before concluding that the search is exhausted. Do not fill the run window with cosmetic changes, repeated green checks, idle waiting, or invented work. Use existing project tools; add temporary diagnostic scripts outside the repository only when they materially help verification. Prefer an existing benchmark harness; if none exists, keep the temporary measurement method and results in the run note.

Keep a compact durable note only when needed for continued execution. Store it outside the project and record its exact path in the thread. Include the run ID, project/worktree and baseline, fixed deadline and budgets, baseline failures, accepted changes and verification, current candidate, deferred findings, and next action. On continuation, read this note and inspect actual diffs and outputs; do not trust a prior agent summary as proof of correctness. Do not rescan rejected candidates without new evidence.

Accept a change only when its verification supports the claimed benefit and the diff passes the clutter budget. If a candidate fails, investigate with a bounded retry effort, then remove only that candidate's own changes and retain its evidence as deferred. Preserve previously verified improvements and other people's work. Do not blindly reset a worktree. Check that rejected edits and temporary outputs are absent from the final diff.

When Git is available, keep verified improvements in small coherent local commits when permitted. Do not push, open a PR, merge, or deploy unless the user or project instructions authorize that action. Do not disable safeguards to achieve unattended execution. A blocked action does not stop other independent useful work.

Before finishing, inspect the full diff against the baseline for interactions and unrelated churn, run the relevant combined checks, and use available remaining time for broader checks when justified. An affected-component pass is not a whole-project guarantee. Stop substantive work at the deadline or an explicit user-supplied budget boundary, report incomplete verification honestly, and do not mark an unfinished Goal achieved merely because time or tokens ran out.

## Final handoff

Report concisely:

- Where the results live: worktree/branch or edited project, baseline revision when applicable, and local commits.
- Each accepted improvement and why it earns its place.
- Checks actually run, results, pre-existing failures, and material verification gaps; include comparable measurements for optimizations.
- Deferred findings worth the user's attention and why they were deferred.
- Why the run stopped and whether anything still needs verification or review. State explicitly when no changes were justified.

Keep artifacts needed to review or resume. Clean only this run's disposable temporary outputs; retain the worktree containing changes. Do not leave automation enabled beyond the requested schedule or run window. Do not claim installation, scheduling, completion, or verification without observing it.
