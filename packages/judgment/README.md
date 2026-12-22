# Judgment and reliability for Codex

Carry this ZIP to another machine. It contains a short working standard and the self-judgment skill. Project instructions, account settings and credentials stay on the original machine.

## Install

In a terminal beside the ZIP, preview the destination and then install. Use Python 3.9 or newer with its standard library. On systems where the executable is named `python3`, use that spelling.

```sh
python Codex-Judgment.zip --dry-run
python Codex-Judgment.zip
```

You can also extract the ZIP and run `python __main__.py` in the extracted directory. To choose a destination add `--home "path/to/codex-home"`. The default is `CODEX_HOME` when set, otherwise `~/.codex`. Use a personal Codex home, not a project directory.

The installer creates the skill if missing. It compares existing skill files and stops on differences. It appends the working standard to unrelated global instructions and replaces only a blank file or either recognized, unmodified earlier edition of the working standard. Changes to an existing AGENTS.md leave a backup named `AGENTS.md.<id>.bak`. An active override or potentially overlapping guidance requires a manual merge. Run the preview again to confirm both components report `unchanged`.

## Manual setup

Copy `skills/self-judgment` into the skills directory of your Codex home. Merge `Working-standard.md` into your active global AGENTS.md, or AGENTS.override.md if you use an override. Preserve your own rules. Replace any older working standard once, keeping a single invocation rule.

For another assistant, use the working standard in its instructions and map the skill reference to the included SKILL.md using that assistant's supported mechanism. If it cannot load a skill, substitute the body of SKILL.md for the invocation paragraph. Keep project and technology choices in local guidance.

## Check and undo

Start a fresh session. Try an open-ended request such as “Design a way for strangers to collaborate without speaking.” Check whether the result anticipates an obstacle you left implicit. A routine request like “Alphabetize pear, apricot, plum” should stay brief. You can also invoke `$self-judgment` directly.

To undo, restore the backup if you have made no later changes. Otherwise remove only the inserted working standard or merge back the earlier version. Remove the skill folder only if this installation created it and you have preserved any later edits.
