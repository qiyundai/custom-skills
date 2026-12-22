"""Rebuild the portable installer from the public sources in this checkout."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent.parent
SKILL = ROOT / "skills" / "self-judgment"
OUTPUT = PACKAGE.parent / "Codex-Judgment.zip"


def main():
    sources = [PACKAGE / name for name in ("Working-standard.md", "README.md", "__main__.py")]
    sources.extend(SKILL / name for name in (
        "SKILL.md", "agents/openai.yaml", "references/examples.md", "references/lessons.md"
    ))
    payload = {}
    for path in sources:
        name = path.name if path.parent == PACKAGE else path.relative_to(ROOT).as_posix()
        payload[name] = path.read_bytes().replace(b"\r\n", b"\n")
    with ZipFile(OUTPUT, "w") as archive:
        for name, data in payload.items():
            info = ZipInfo(name)
            info.create_system = 0
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    print(OUTPUT)


if __name__ == "__main__":
    main()
