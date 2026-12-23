"""Measure what the self-judgment skill changes. See README.md for the design.

python run.py selftest                 check the hidden checks against reference solutions (free)
python run.py all --out DIR            generate, grade, judge and report (uses your Claude plan or API key)
"""
import argparse, importlib.util, itertools, json, os, random, shutil, statistics, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "skills" / "self-judgment"
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill"
CASES = sorted(p.name for p in (HERE / "cases").iterdir() if p.is_dir())

# What is installed, and whether the prompt asks for it by name. `generic` has the same name and
# description as the real skill but a body that only says to be careful, so it isolates the content.
ARMS = {
    "none": (None, False),
    "generic": (HERE / "arms" / "generic", True),
    "skill": (SKILL, True),
    "auto": (SKILL, False),   # does the description make it fire unprompted?
    "weak": (None, False),    # a smaller model: can this eval detect a known quality gap?
}
PAIRS = [("skill", "none"), ("skill", "generic"), ("generic", "none"), ("none", "weak")]


def kind(case):
    return case.split("-")[0]


def claude(prompt, cwd, model, effort, *extra, timeout=1200):
    """The only place that knows how to call an agent. Replace it to test another one."""
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_EFFORT"}
    cmd = ["claude", "-p", "--model", model, "--effort", effort, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", *extra]
    r = subprocess.run(cmd, input=prompt, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    events = [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    if result is None:
        raise RuntimeError(f"no result from claude: {r.stderr[-500:]}")
    return [e for e in events if e.get("type") in ("assistant", "user", "result")], result


def generate(job, args):
    case, arm, n = job
    dest = args.out / "runs" / case / arm / str(n)
    if (dest / "meta.json").exists():
        return
    skill, named = ARMS[arm]
    prompt = (HERE / "cases" / case / "prompt.md").read_text()
    if named:
        prompt = "Use the self-judgment skill for this.\n\n" + prompt
    # For `auto` on substantive work only the opening matters: a skill loaded after the work is written
    # is too late. A few turns allow for looking around the folder first.
    opening_only = arm == "auto" and kind(case) != "routine"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if skill:
            shutil.copytree(skill, work / ".claude" / "skills" / "self-judgment")
        events, result = claude(prompt, work, args.weak_model if arm == "weak" else args.model, args.effort,
                                "--tools", TOOLS, "--allowedTools", TOOLS,
                                "--max-turns", "4" if opening_only else "60")
        if result["is_error"] and not opening_only:
            raise RuntimeError(f"{case}/{arm}/{n}: {result.get('subtype')} {str(result.get('result'))[:200]}")
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(work, dest / "work", ignore=shutil.ignore_patterns(".claude", "__pycache__"))
    calls = [c for e in events if e["type"] == "assistant" for c in e["message"]["content"] if c["type"] == "tool_use"]
    (dest / "transcript.jsonl").write_text("\n".join(map(json.dumps, events)))
    (dest / "meta.json").write_text(json.dumps({
        "fired": any(c["name"] == "Skill" and "self-judgment" in json.dumps(c["input"]) for c in calls),
        "peeked": any(str(HERE.parent) in json.dumps(c["input"]) for c in calls),
        "cost": result["total_cost_usd"], "seconds": result["duration_ms"] / 1000,
        "output_tokens": result["usage"]["output_tokens"], "tool_calls": len(calls),
    }, indent=1))


def load_checks(case, work):
    spec = importlib.util.spec_from_file_location("check", HERE / "cases" / case / "check.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["check"] = module
    spec.loader.exec_module(module)
    return module.checks(work)


def check(case, work):
    """Runs in its own process because it imports and executes generated code."""
    results = {}
    try:
        for f in load_checks(case, work):
            try:
                results[f.__name__] = bool(f())
            except Exception:
                results[f.__name__] = False
    except Exception as e:
        results["loads"] = False
        print(e, file=sys.stderr)
    return results


def grade(job, args):
    case, arm, n = job
    dest = args.out / "runs" / case / arm / str(n)
    r = subprocess.run([sys.executable, "-B", __file__, "check", case, str(dest / "work")],
                       capture_output=True, text=True, timeout=600)
    (dest / "checks.json").write_text(r.stdout)


VERDICT = json.dumps({"type": "object", "additionalProperties": False, "required": ["reason", "winner"], "properties": {
    "reason": {"type": "string", "description": "The difference that decided it, in one or two sentences."},
    "winner": {"type": "string", "enum": ["1", "2", "tie"]}}})


def judge(job, args):
    case, a, b, n, a_first = job
    dest = args.out / "verdicts" / f"{case}.{a}-vs-{b}.{n}.{'ab' if a_first else 'ba'}.json"
    if dest.exists():
        return
    texts = []
    for arm in (a, b):
        p = args.out / "runs" / case / arm / str(n) / "work" / "answer.md"
        texts.append(p.read_text().strip() if p.exists() else "(nothing was delivered)")
    first, second = texts if a_first else reversed(texts)
    folder = HERE / "cases" / case
    prompt = f"""Two people were given the same request. Decide whose result would serve the requester better.

<request>
{(folder / 'prompt.md').read_text().strip()}
</request>

<what_matters>
{(folder / 'judge.md').read_text().strip()}
</what_matters>

<result_1>
{first}
</result_1>

<result_2>
{second}
</result_2>

Read both fully before deciding. The order is random. Length, formatting and visible effort are not merits in themselves. \
A result that breaks a stated limit is worse for it. Say "tie" only if you would truly not mind which one you got."""
    with tempfile.TemporaryDirectory() as tmp:
        _, result = claude(prompt, tmp, args.judge_model, args.effort, "--tools", "", "--json-schema", VERDICT)
    verdict = result.get("structured_output")
    if not verdict:
        raise RuntimeError(f"judge gave no verdict: {str(result.get('result'))[:200]}")
    won = {"tie": 0.5, "1": float(a_first), "2": float(not a_first)}[verdict["winner"]]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps({"case": case, "a": a, "b": b, "n": n, "a_first": a_first, "a_won": won,
                                "reason": verdict["reason"], "cost": result["total_cost_usd"]}, indent=1))


def interval(by_case):
    """95% bootstrap interval, resampling cases and then runs within each case."""
    rng = random.Random(0)
    groups = list(by_case.values())
    means = sorted(statistics.fmean(statistics.fmean(rng.choices(g, k=len(g))) for g in rng.choices(groups, k=len(groups)))
                   for _ in range(4000))
    return statistics.fmean(map(statistics.fmean, groups)), means[100], means[3899]


def report(args):
    runs = {}
    for p in sorted((args.out / "runs").glob("*/*/*/meta.json")):
        case, arm, n = p.parts[-4:-1]
        run = json.loads(p.read_text())
        c = p.with_name("checks.json")
        run["checks"] = json.loads(c.read_text()) if c.exists() else {}
        answer = p.parent / "work" / "answer.md"
        run["words"] = len(answer.read_text().split()) if answer.exists() else 0
        runs[case, arm, int(n)] = run
    verdicts = [json.loads(p.read_text()) for p in sorted((args.out / "verdicts").glob("*.json"))]
    cases = {k: [c for c in CASES if kind(c) == k] for k in ("code", "open", "routine")}

    def of(case, arm):
        return [r for (c, a, _), r in runs.items() if (c, a) == (case, arm)]

    def average(values, form):
        return format(statistics.fmean(values), form) if values else "-"

    def score(r):
        return statistics.fmean(r["checks"].values()) if r["checks"] else 0.0

    lines = ["# Self-judgment eval", "", f"Model `{args.model}`, weak model `{args.weak_model}`, judge `{args.judge_model}`, "
             f"effort {args.effort}, {args.runs} runs per case and arm.", "",
             "## Open-ended work: blind pairwise preference", "",
             "50% means no difference. Every pair is judged in both orders.", "",
             "| Comparison | Preferred | 95% interval | Same winner in both orders |", "|---|---|---|---|"]
    for a, b in PAIRS:
        sets = {}
        for v in verdicts:
            if (v["a"], v["b"]) == (a, b):
                sets.setdefault(v["case"], {}).setdefault(v["n"], []).append(v["a_won"])
        if not sets:
            continue
        mean, lo, hi = interval({c: [statistics.fmean(x) for x in s.values()] for c, s in sets.items()})
        both = [x for s in sets.values() for x in s.values() if len(x) == 2]
        lines.append(f"| {a} over {b} | {mean:.0%} | {lo:.0%} to {hi:.0%} | {sum(x[0] == x[1] for x in both)}/{len(both)} |")
    lines += ["", "| Case | " + " | ".join(f"{a} over {b}" for a, b in PAIRS) + " | Words none / generic / skill |",
              "|---" * (len(PAIRS) + 2) + "|"]
    for case in cases["open"]:
        row = []
        for a, b in PAIRS:
            w = [v["a_won"] for v in verdicts if (v["case"], v["a"], v["b"]) == (case, a, b)]
            row.append(average(w, ".0%"))
        words = " / ".join(average([r["words"] for r in of(case, a)], ".0f") for a in ("none", "generic", "skill"))
        lines.append(f"| {case} | " + " | ".join(row) + f" | {words} |")

    main_arms = ["none", "generic", "skill", "weak"]
    lines += ["", "## Code: hidden checks passed", "", "| Case | " + " | ".join(main_arms) + " |", "|---" * 5 + "|"]
    for case in cases["code"]:
        lines.append(f"| {case} | " + " | ".join(average([score(r) for r in of(case, a)], ".0%") for a in main_arms) + " |")
    for a, b in PAIRS:
        diff = {c: [score(x) - score(y) for x, y in itertools.product(of(c, a), of(c, b))] for c in cases["code"]}
        if all(diff.values()):
            mean, lo, hi = interval(diff)
            lines.append(f"\n{a} minus {b}: {mean * 100:+.0f} points ({lo * 100:+.0f} to {hi * 100:+.0f})")
    lines += ["", "Checks that at least one run of any arm failed, as passes per arm:", "", "| Check | " + " | ".join(main_arms) + " |", "|---" * 5 + "|"]
    for case in cases["code"]:
        for name in sorted({k for a in main_arms for r in of(case, a) for k in r["checks"]}):
            got = {a: [r["checks"].get(name, False) for r in of(case, a)] for a in main_arms}
            if not all(all(v) for v in got.values()):
                lines.append(f"| {case.removeprefix('code-')}: {name} | " + " | ".join(f"{sum(v)}/{len(v)}" for v in got.values()) + " |")

    lines += ["", "## Cost of each arm", "", "| Work | Arm | Mean cost | Mean seconds | Mean output tokens | Skill loaded |", "|---" * 6 + "|"]
    for k, names in cases.items():
        for arm in ARMS:
            rs = [r for c in names for r in of(c, arm)]
            if rs:
                m = {f: statistics.fmean(r[f] for r in rs) for f in ("cost", "seconds", "output_tokens")}
                note = " (opening moves only)" if arm == "auto" and k != "routine" else ""
                lines.append(f"| {k} | {arm}{note} | ${m['cost']:.3f} | {m['seconds']:.0f} | {m['output_tokens']:.0f} | {sum(r['fired'] for r in rs)}/{len(rs)} |")
    right = [score(r) for c in cases["routine"] for a in ARMS for r in of(c, a)]
    lines += ["", f"Routine tasks answered correctly: {sum(s == 1 for s in right)}/{len(right)}."]
    peeked = [k for k, r in runs.items() if r["peeked"]]
    if peeked:
        lines.append(f"\nWARNING: these runs touched the eval folder and should be discarded: {peeked}")
    total = sum(r["cost"] for r in runs.values()) + sum(v["cost"] for v in verdicts)
    lines.append(f"\nEstimated API price: ${total:.2f} for {len(runs)} runs and {len(verdicts)} verdicts. Not a charge if you use a Claude plan.")
    (args.out / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def selftest():
    ok = True
    for case in CASES:
        ref = HERE / "cases" / case / "reference"
        if kind(case) == "code":
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(shutil.copytree(ref, Path(tmp) / "work"))
                good, empty = check(case, work), check(case, Path(tmp) / "empty")
            failed = [k for k, v in good.items() if not v]
            ok &= not failed and not any(empty.values())
            print(f"{case}: reference passes {sum(good.values())}/{len(good)} {failed or ''}, no solution passes {sum(empty.values())}")
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["selftest", "all", "report", "check"])
    p.add_argument("rest", nargs="*", help=argparse.SUPPRESS)
    p.add_argument("--out", type=lambda s: Path(s).resolve(), default=HERE / "results")
    p.add_argument("--model", default="claude-opus-5-6")
    p.add_argument("--weak-model", default="claude-haiku-5-5")
    p.add_argument("--judge-model", default="claude-opus-5-6")
    p.add_argument("--effort", default="medium")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--jobs", type=int, default=12)
    p.add_argument("--case", default="", help="only cases whose name contains this")
    p.add_argument("--arms", default=",".join(ARMS))
    args = p.parse_args()
    if args.command == "selftest":
        sys.exit(not selftest())
    if args.command == "check":
        print(json.dumps(check(args.rest[0], Path(args.rest[1]))))
        return
    if args.command == "all":
        arms = args.arms.split(",")
        cases = [c for c in CASES if args.case in c]
        # Routine cases only ask whether an installed skill gets in the way.
        jobs = [(c, a, n) for n in range(args.runs) for c in cases for a in arms
                if kind(c) != "routine" or a in ("none", "auto")]
        verdicts = [(c, a, b, n, first) for n in range(args.runs) for c in cases if kind(c) == "open"
                    for a, b in PAIRS if a in arms and b in arms for first in (True, False)]
        graded = [j for j in jobs if (HERE / "cases" / j[0] / "check.py").exists() and (j[1] != "auto" or kind(j[0]) == "routine")]
        failures = 0
        # Grading is local work. Overloading the CPU could make the timing-sensitive checks fail falsely.
        for step, todo, workers in ((generate, jobs, args.jobs), (grade, graded, min(args.jobs, os.cpu_count() or 1)),
                                    (judge, verdicts, args.jobs)):
            with ThreadPoolExecutor(workers) as pool:
                futures = {pool.submit(step, j, args): j for j in todo}
                for f, j in futures.items():
                    if f.exception():
                        failures += 1
                        print("FAILED", step.__name__, j, repr(f.exception())[:300], file=sys.stderr)
            if failures:
                sys.exit(f"{failures} {step.__name__} jobs failed. Run the same command again to retry only those.")
    report(args)


if __name__ == "__main__":
    main()
