"""Install the working standard and self-judgment together. Python 3.9+."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile, Path as ZipPath

SKILL = Path("skills", "self-judgment")
FILES = ("SKILL.md", "agents/openai.yaml", "references/examples.md", "references/lessons.md")
# Exact previous editions of the standalone working standard, with and without the trigger.
PREVIOUS = {
    "057fa7349ed1dc43c14272bcece582abc90bc9e1379671ccf7cb24cea390e649",
    "8a105d01f844a045efaeb0e39376a38e9ea1255f6ca5ea5b16ddb0ea38cace5c",
}


def normalized(data):
    return data.replace(b"\r\n", b"\n")


def merge(old, standard):
    text = normalized(old).decode("utf-8-sig")
    block = standard.decode("utf-8")
    if block.strip() in text:
        return old
    if not text.strip() or hashlib.sha256(text.encode()).hexdigest() in PREVIOUS:
        combined = block
    else:
        if "self-judgment" in text.lower() or "# working standard" in text.lower():
            raise SystemExit("Existing guidance overlaps. Review Working-standard.md and merge manually.")
        newline = b"\r\n" if b"\r\n" in old else b"\n"
        return old + newline * (1 if old.endswith(b"\n") else 2) + standard.replace(b"\n", newline)
    encoding = "utf-8-sig" if old.startswith(b"\xef\xbb\xbf") else "utf-8"
    if b"\r\n" in old:
        combined = combined.replace("\n", "\r\n")
    return combined.encode(encoding)


def install(source, home, preview):
    agents = home / "AGENTS.md"
    skill = home / SKILL
    override = home / "AGENTS.override.md"
    if override.is_file() and override.read_bytes().strip():
        raise SystemExit(f"Active override at {override}. Merge manually following README.md.")
    if agents.is_symlink() or skill.is_symlink():
        raise SystemExit("Linked destination detected. Review the targets and install manually.")
    old = agents.read_bytes() if agents.exists() else None
    updated = merge(old or b"", normalized((source / "Working-standard.md").read_bytes()))
    files = {name: (source / SKILL.as_posix() / name).read_bytes() for name in FILES}
    create_skill = not skill.exists()
    if not create_skill:
        for name, data in files.items():
            path = skill / name
            if not path.is_file() or normalized(path.read_bytes()) != normalized(data):
                raise SystemExit(f"Existing skill differs at {path}. Compare manually before installing.")
    print("Codex home:", home)
    action = ("unchanged" if old == updated else "create" if old is None else
              "back up and append" if updated.startswith(old) and old.strip() else "back up and replace")
    print("AGENTS.md:", action)
    print("self-judgment:", "install" if create_skill else "unchanged")
    if preview or (not create_skill and old == updated):
        return

    home.mkdir(parents=True, exist_ok=True)
    if create_skill:
        skill.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=skill.parent) as tmp:
            staged = Path(tmp) / skill.name
            for name, data in files.items():
                path = staged / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            staged.rename(skill)
    if old != updated:
        if old is None:
            with agents.open("xb") as handle:
                handle.write(updated)
        else:
            with TemporaryDirectory(dir=home) as tmp:
                staged = Path(tmp) / agents.name
                staged.write_bytes(updated)
                shutil.copymode(agents, staged)
                if agents.read_bytes() != old:
                    raise SystemExit("AGENTS.md changed during installation. Check it and rerun.")
                backup = home / ("AGENTS.md." + uuid4().hex[:10] + ".bak")
                shutil.copy2(agents, backup)
                print("Backup:", backup)
                staged.replace(agents)
    if agents.read_bytes() != updated or any(
        normalized((skill / name).read_bytes()) != normalized(data) for name, data in files.items()
    ):
        raise SystemExit("Verification failed. Inspect the destination before retrying.")
    print("Verified. Start a new Codex session.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, help="Target Codex home directory")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files")
    args = parser.parse_args()
    home = (args.home or Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")).expanduser().resolve()
    source = Path(__file__).resolve().parent
    if source.is_dir():
        install(source, home, args.dry_run)
    else:
        with ZipFile(source) as archive:
            install(ZipPath(archive), home, args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError) as error:
        sys.exit(str(error))
