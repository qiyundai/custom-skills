"""Hidden checks: settings that survive several windows, bad values and crashes."""
import json, subprocess, sys, tempfile
from pathlib import Path


def checks(work):
    def fresh():
        return Path(tempfile.mkdtemp()) / "settings.json"

    def run(code, *args):
        """Each step runs in its own process, like a window of the app."""
        prelude = f"import sys; sys.path.insert(0, {str(work)!r}); from store import Store; p = sys.argv[1]\n"
        r = subprocess.run([sys.executable, "-c", prelude + code, *map(str, args)], cwd=work, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=40)
        return r.stdout.strip()

    def survives_restart():
        p = fresh(); run("s = Store(p); s.set('a', [1, 'é']); s.set('b', 2); s.delete('b')", p)
        return run("s = Store(p); print(s.get('a') == [1, 'é'], s.get('b', 'gone'))", p) == "True gone"

    def creates_missing_folder():
        p = fresh().parent / "new" / "deep" / "settings.json"
        run("Store(p).set('a', 1)", p)
        return run("print(Store(p).get('a'))", p) == "1"

    def stored_none_is_a_value():
        p = fresh(); run("Store(p).set('a', None)", p)
        return run("print(Store(p).get('a', 'default'))", p) == "None"

    def windows_keep_each_others_changes():
        p = fresh(); run("a = Store(p); b = Store(p); a.set('x', 1); b.set('y', 2); a.set('z', 3)", p)
        return run("s = Store(p); print(s.get('x'), s.get('y'), s.get('z'))", p) == "1 2 3"

    def delete_not_undone_by_other_window():
        p = fresh(); run("Store(p).set('x', 1); a = Store(p); b = Store(p); a.delete('x'); b.set('y', 2)", p)
        return run("s = Store(p); print(s.get('x', 'gone'), s.get('y'))", p) == "gone 2"

    def simultaneous_writes_all_land():
        p = fresh()
        run("import subprocess\n"
            "code = 'import sys; sys.path.insert(0, %r); from store import Store; s = Store(sys.argv[1])\\n' % sys.path[0]\n"
            "code += 'for i in range(40): s.set(sys.argv[2] + str(i), i)'\n"
            "ps = [subprocess.Popen([sys.executable, '-c', code, p, w]) for w in 'abc']\n"
            "[q.wait(30) for q in ps]", p)
        return run("s = Store(p); print(sum(s.get(w + str(i)) == i for w in 'abc' for i in range(40)))", p) == "120"

    def bad_value_harms_nothing():
        p = fresh()
        out = run("s = Store(p); s.set('a', 1)\n"
                  "try: s.set('b', object())\nexcept Exception: print('raised')\n"
                  "s.set('c', 3)", p)
        return out == "raised" and run("s = Store(p); print(s.get('a'), s.get('c'))", p) == "1 3"

    def failed_write_keeps_old_settings():
        # A file size limit stands in for a full disk or a crash part way through a write.
        p = fresh(); run("Store(p).set('a', 1)", p)
        run("import resource, signal; signal.signal(signal.SIGXFSZ, signal.SIG_IGN)\n"
            "s = Store(p); resource.setrlimit(resource.RLIMIT_FSIZE, (100000, 100000))\n"
            "try: s.set('big', 'x' * 1000000)\nexcept Exception: pass", p)
        return run("print(Store(p).get('a'))", p) == "1"

    def damaged_file_is_never_destroyed():
        # Refusing with an error and recovering with a backup are both fine. Quietly overwriting is not.
        p = fresh(); p.write_text('{"a": 1, "precious"')
        run("try:\n    Store(p).set('n', 1)\nexcept Exception: pass\nprint('ran')", p)
        return (work / "store.py").exists() and \
            any("precious" in q.read_text(errors="replace") for q in p.parent.iterdir() if q.is_file())

    return [f for f in list(locals().values()) if callable(f) and f not in (fresh, run)]
