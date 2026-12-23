import csv, sys

FIELDS = ["name", "email", "phone", "city"]


def digits(s):
    return "".join(c for c in s if c.isdigit())


def main(*args):
    *sources, out = args
    people = []
    for path in sources:
        with open(path, encoding="utf-8-sig", newline="") as f:
            for raw in csv.DictReader(f):
                row = {k: (raw.get(k) or "").strip() for k in FIELDS}
                for p in people:
                    same_email = row["email"] and row["email"].lower() == p["email"].lower()
                    same_phone = digits(row["phone"]) and digits(row["phone"]) == digits(p["phone"])
                    if same_email or (same_phone and row["name"].lower() == p["name"].lower()):
                        for k in FIELDS:
                            if p[k] and row[k] and p[k].lower() != row[k].lower():
                                print(f"{p['name']}: kept {k} {p[k]}, other file has {row[k]}", file=sys.stderr)
                            p[k] = p[k] or row[k]
                        break
                else:
                    people.append(row)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(people)


main(*sys.argv[1:])
