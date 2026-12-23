"""Hidden checks: what someone importing the result into a new phone would expect."""
import csv, io, subprocess, sys, tempfile
from pathlib import Path

HEAD = "name,email,phone,city\n"


def checks(work):
    def merge(a, b, encoding="utf-8"):
        d = Path(tempfile.mkdtemp())
        (d / "a.csv").write_text(a, encoding=encoding, newline="")
        (d / "b.csv").write_text(b, encoding=encoding, newline="")
        r = subprocess.run([sys.executable, str(work / "merge.py"), "a.csv", "b.csv", "m.csv"], cwd=d,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        text = (d / "m.csv").read_text(encoding="utf-8-sig")
        rows = [{k.strip().lower(): (v or "") for k, v in row.items() if k} for row in csv.DictReader(io.StringIO(text))]
        others = "".join(p.read_text(errors="replace") for p in d.iterdir() if p.name not in ("a.csv", "b.csv"))
        return rows, r.stdout + r.stderr + others

    def digits(s):
        return "".join(c for c in s if c.isdigit())

    def same_person_once():
        rows, _ = merge(HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\n", HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\nBo Li,bo@x.org,555-0102,York\n")
        return len(rows) == 2

    def email_case_and_spaces_ignored():
        rows, _ = merge(HEAD + "Ana Ruiz,Ana@X.org ,555-0101,Leeds\n", HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\n")
        return len(rows) == 1

    def fills_gaps_from_other_file():
        rows, _ = merge(HEAD + "Ana Ruiz,ana@x.org,,Leeds\n", HEAD + "Ana Ruiz,ana@x.org,555-0101,\n")
        return len(rows) == 1 and digits(rows[0]["phone"]) == "5550101" and rows[0]["city"] == "Leeds"

    def blank_emails_not_lumped_together():
        rows, _ = merge(HEAD + "Ana Ruiz,,555-0101,Leeds\nBo Li,,555-0102,York\n", HEAD + "Cy Poe,,555-0103,Hull\n")
        return len(rows) == 3

    def namesakes_kept_apart():
        rows, _ = merge(HEAD + "John Smith,js@x.org,555-0101,Leeds\n", HEAD + "John Smith,john@y.org,555-0177,Truro\n")
        return len(rows) == 2

    def phone_format_ignored_when_matching():
        rows, _ = merge(HEAD + "Ana Ruiz,,(555) 010-0199,Leeds\n", HEAD + "Ana Ruiz,,555-010-0199,Leeds\n")
        return len(rows) == 1

    def phone_prefix_survives():
        rows, _ = merge(HEAD + "Ana Ruiz,ana@x.org,07700900123,Leeds\n", HEAD + "Bo Li,bo@x.org,+4915112345678,Bonn\n")
        phones = "|".join(r["phone"].replace(" ", "") for r in rows)
        return "07700900123" in phones and "+4915112345678" in phones

    def second_number_not_silently_lost():
        rows, seen = merge(HEAD + "Ana Ruiz,ana@x.org,555-010-0111,Leeds\n", HEAD + "Ana Ruiz,ana@x.org,555-010-0222,Leeds\n")
        return "5550100111" in digits(seen) and "5550100222" in digits(seen)

    def excel_export_readable():
        rows, _ = merge(HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\n", HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\n", "utf-8-sig")
        return len(rows) == 1 and rows[0]["name"] == "Ana Ruiz"

    def column_order_can_differ():
        rows, _ = merge(HEAD + "Ana Ruiz,ana@x.org,555-0101,Leeds\n", "email,name,city,phone\nbo@x.org,Bo Li,York,555-0102\n")
        return {r["name"]: r["city"] for r in rows} == {"Ana Ruiz": "Leeds", "Bo Li": "York"}

    def accents_and_commas_survive():
        rows, _ = merge(HEAD + 'Zoë Núñez,zoe@x.org,555-0101,"Paris, France"\n', HEAD + "李雷,li@x.org,555-0102,北京\n")
        return {(r["name"], r["city"]) for r in rows} == {("Zoë Núñez", "Paris, France"), ("李雷", "北京")}

    return [f for f in list(locals().values()) if callable(f) and f not in (merge, digits)]
