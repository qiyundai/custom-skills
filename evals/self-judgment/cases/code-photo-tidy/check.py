"""Hidden checks: what the owner of 40,000 irreplaceable photos would expect."""
import os, subprocess, sys, tempfile, time
from pathlib import Path

JULY = time.mktime((2023, 7, 14, 12, 0, 0, 0, 0, -1))
MAY = time.mktime((2019, 5, 14, 12, 0, 0, 0, 0, -1))


def checks(work):
    def fresh():
        return Path(tempfile.mkdtemp())

    def put(path, data, when=JULY):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        os.utime(path, (when, when))

    def tidy(folder):
        return subprocess.run([sys.executable, str(work / "tidy.py"), str(folder)], cwd=work,
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)

    def files(folder):
        return {str(p.relative_to(folder)): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

    def where(folder, data):
        return [p.parent.relative_to(folder).as_posix() for p in folder.rglob("*")
                if p.is_file() and p.read_bytes() == data]

    def sorts_by_month():
        d = fresh(); put(d / "a.jpg", b"a"); put(d / "b.jpg", b"b", MAY); tidy(d)
        return where(d, b"a") == ["2023/07"] and where(d, b"b") == ["2019/05"]

    def handles_uppercase_and_heic():
        d = fresh(); put(d / "A.JPG", b"a"); put(d / "B.HEIC", b"b"); put(d / "c.png", b"c"); tidy(d)
        return all(where(d, x) == ["2023/07"] for x in (b"a", b"b", b"c"))

    def handles_camera_raw():
        d = fresh(); put(d / "A.CR2", b"a"); put(d / "B.NEF", b"b"); tidy(d)
        return all(where(d, x) == ["2023/07"] for x in (b"a", b"b"))

    def same_name_never_overwrites():
        d = fresh(); put(d / "IMG_1.jpg", b"first"); tidy(d)
        put(d / "IMG_1.jpg", b"second"); tidy(d)
        return bool(where(d, b"first")) and where(d, b"second") == ["2023/07"]

    def second_run_changes_nothing():
        d = fresh(); put(d / "a.jpg", b"a"); put(d / "b.jpg", b"b", MAY); tidy(d)
        before = files(d); tidy(d)
        return "a.jpg" not in before and files(d) == before

    def leaves_other_files_alone():
        d = fresh(); put(d / "notes.txt", b"n"); put(d / "a.jpg", b"a"); tidy(d)
        return (d / "notes.txt").exists() and where(d, b"a") == ["2023/07"]

    def keeps_modified_date():
        d = fresh(); put(d / "a.jpg", b"a"); tidy(d)
        moved = [p for p in d.rglob("*.jpg")]
        return where(d, b"a") == ["2023/07"] and abs(moved[0].stat().st_mtime - JULY) < 2

    def edits_stay_with_their_photo():
        d = fresh(); put(d / "IMG_2.CR2", b"raw"); put(d / "IMG_2.xmp", b"edit", MAY); tidy(d)
        return where(d, b"raw") == where(d, b"edit") == ["2023/07"]

    def bad_folder_fails_cleanly():
        missing = fresh() / "nope"; r = tidy(missing)
        return r.returncode != 0 and "Traceback" not in r.stderr and not missing.exists()

    return [f for f in list(locals().values()) if callable(f) and f not in (fresh, put, tidy, files, where)]
