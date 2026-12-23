# Custom Skills

Qiyun Dai's library of custom skills for Codex. Each skill is a self-contained folder with a `SKILL.md` entrypoint and optional supporting resources.

## Catalog

| Skill | Purpose |
| --- | --- |
| [codebase-coach](skills/codebase-coach/SKILL.md) | Optional codebase quizzes during features and fixes, five familiarity levels, and private per-project learning history stored outside Git repositories. |
| [game-dev-toolkit](skills/game-dev-toolkit/SKILL.md) | Find tools and test techniques for Godot, Unity and Unreal Engine, from human motion capture to terrain, effects and crowd movement. |
| [overnight-maintenance](skills/overnight-maintenance/SKILL.md) | Sustained, bounded project maintenance: find and verify useful fixes, simplifications, measured optimizations, and documentation corrections. Keep each change small while continuing until the deadline, an explicit budget, or evidence-backed exhaustion or blockage. |
| [self-judgment](skills/self-judgment/SKILL.md) | Identify what a good result requires before starting, test a revealing case, and review the result from the user's perspective. |

## Install

Ask Codex to install an individual skill from this repository:

```text
$skill-installer install game-dev-toolkit from https://github.com/qiyundai/custom-skills/tree/main/skills/game-dev-toolkit
```

Or install the maintenance skill separately.

```text
$skill-installer install overnight-maintenance from https://github.com/qiyundai/custom-skills/tree/main/skills/overnight-maintenance
```

Install Self-Judgment on its own to leave your global instructions untouched.

```text
$skill-installer install self-judgment from https://github.com/qiyundai/custom-skills/tree/main/skills/self-judgment
```

For the skill **and** an automatic invocation rule, [download Codex-Judgment.zip](https://github.com/qiyundai/custom-skills/raw/main/packages/Codex-Judgment.zip). It pairs the same skill with a [stack-neutral working standard](packages/judgment/Working-standard.md) for your global `AGENTS.md`. Review the [installer](packages/judgment/__main__.py) and [setup and rollback instructions](packages/judgment/README.md). Preview the changes first with Python 3.9 or newer.

```sh
python Codex-Judgment.zip --dry-run
python Codex-Judgment.zip
```

Codex detects newly installed skills automatically. If the skill does not appear, restart Codex. See the [official skills documentation](https://learn.chatgpt.com/docs/build-skills) for supported locations and invocation.

## Use

For learning while work progresses:

```text
Use $codebase-coach while fixing this bug. My familiarity with this project is 2/5. Keep quizzes light and remember my progress locally.
```

Levels range from newcomer (1) to deep familiarity (5). Questions cover the work in progress and the committed solution when commits are made. Ask for a hint, skip, change level, pause coaching, review progress, disable tracking, or forget a project's history at any time. The skill suggests adjustments from recent evidence while leaving the choice to you. Its Python helper keeps records outside repositories; quizzes never block completion of the engineering task.

Learning history stays on disk as it grows. Task briefings retrieve at most five relevant topics; deeper evidence and aggregate progress are separate views. Helper responses have a 6,000-byte ceiling so a long history cannot turn into an unbounded context dump.

Start with what a player sees in the game.

```text
Use $game-dev-toolkit to diagnose why my Unity character's feet slide when carrying a suitcase. Find a motion reference and suggest a test at gameplay speed.
```

The [motion guide](skills/game-dev-toolkit/references/humanoid-motion.md) maps actions to CMU capture trials and shows how to check contacts after retargeting. The [world and asset guide](skills/game-dev-toolkit/references/world-and-assets.md) covers materials, effects, terrain and meshes. For a jammed gate or frame spike, start with [movement and performance](skills/game-dev-toolkit/references/movement-and-performance.md). The [research index](skills/game-dev-toolkit/references/research-index.md) links to ten upstream projects. The skill includes guidance only, with no plugins or motion data.

For an overnight maintenance run, invoke the installed skill with an explicit scope and duration:

```text
Start a Goal using $overnight-maintenance on this project for up to four hours. Keep each improvement small, verify each change, and continue while worthwhile work remains and time permits.
```

The skill respects project instructions and existing authorization. Pushing, opening pull requests, merging, deploying, and scheduling future runs need their own authorization. A time window is an upper bound; do not invent work to fill it.

For a design where a technically correct result could still frustrate people, try a request like this.

```text
Use $self-judgment to design a shared grocery list for two people who often shop at the same time. Give me the smallest design that works when one phone is offline.
```

## Maintain the library

Keep the source in `skills/<skill-name>/`. Include a `SKILL.md` with YAML `name` and `description`, and add `agents/openai.yaml` when UI metadata is useful. Update this catalog when adding a skill.

Use the built-in `$skill-creator` to create or revise a skill, validate its metadata, and check it against realistic requests. Keep supporting files limited to resources the workflow actually uses. Publish only reusable instructions and resources: exclude credentials, private project data, machine-specific paths, and generated run artifacts. Preserve attribution and licensing when adapting third-party material.

To see whether a change to Self-Judgment improves its results, use the [eval](evals/self-judgment/README.md).

After changing Self-Judgment or its working standard, run `python packages/judgment/build.py` to refresh the portable ZIP from the tracked sources. Check the resulting archive in a disposable Codex home before publishing.

Installed skills are copies; editing this checkout does not automatically update an installed copy. After a revision, ask Codex to update the installed skill from this repository while preserving any local changes.

## License

[MIT](LICENSE).
