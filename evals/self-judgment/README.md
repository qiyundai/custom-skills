# Does self-judgment help?

This eval compares work done with and without the [self-judgment skill](../../skills/self-judgment/SKILL.md) on the same requests. It lives outside the skill folder so that installing the skill does not install the answer key.

## Run it

You need Python 3.9 or newer and a signed-in `claude` command line.

```sh
python run.py selftest
python run.py all --out results/my-run
```

`selftest` is free. It confirms that the hidden checks accept a good solution and reject a missing one. `all` runs the models, writes `report.md` in the output folder and skips anything already done, so run the same command again after an interruption. To go faster, start one process each for `--case code`, `--case open` and `--case routine` with the same `--out`, then finish with `python run.py report` and the same `--out`.

With the default models and three runs per case, expect about 12 minutes. If `claude` is signed in with a Claude plan, the runs count toward that plan's usage limits and the dollar figures in the report are only estimates of what the same work would cost through the API (about $36). If it uses an API key, that is roughly what you will be billed. Add `--runs 1` for a quick look or `--case toast` for a single case.

Use a new `--out` folder after changing the skill, a case, the model or the effort level. Old results are reused by name and would otherwise be mixed in.

## What it compares

| Arm | Setup |
| --- | --- |
| `none` | The request alone. |
| `skill` | The skill is installed and the request asks for it by name. |
| `generic` | The same as `skill`, but the body only says to think carefully and double-check. A win over this arm comes from what the skill says, not from being told to try harder. |
| `auto` | The skill is installed and the request does not mention it. This shows whether it loads by itself. On open and code cases the run stops after four turns, because loading it after the work is written is too late. |
| `weak` | The request alone, given to a smaller model. If the eval cannot separate this from `none`, it is too blunt for a tie elsewhere to mean much. |

## What it measures

- **Open-ended cases** are judged in blind pairs. The judge sees the request, notes on what matters to the requester and two results, and picks one. Each pair is judged in both orders.
- **Code cases** are scored by hidden checks for things the request implies but does not say, such as never overwriting a photo with the same name.
- **Routine cases** check that an installed skill does not slow down or spoil simple work.

The skill's own examples cover soldiers, evacuated streets, farewells, game upgrades and retried imports. The cases avoid those subjects so that a win is not just a copied answer. Keep it that way when adding cases.

## Add a case

Create `cases/<kind>-<name>/prompt.md`, where the kind is `open`, `code` or `routine`. An open case needs a `judge.md` describing what the requester cares about, and must ask for the result in `answer.md`. The others need a `check.py`. A code case also needs a `reference/` solution that passes every check. Write the checks and judging notes before looking at any results.

## Limits

- It runs Claude, although the skill was written for Codex. To test another agent, replace the `claude` function in `run.py`.
- The judge is a model from the same family as the writer. Read some pairs yourself before trusting a close result.
- There are few cases, so expect wide intervals. Adding cases narrows them more than adding runs.
- Work is generated in a temporary folder, not a sandbox. The report flags any run that touched this eval folder.
