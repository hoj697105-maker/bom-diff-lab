"""Compare two BOM CSVs using only the Python standard library."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import sys

HEAD = ("part", "quantity", "unit")
OUT = ("part", "change", "old_quantity", "old_unit", "new_quantity", "new_unit")


def load(path):
    items = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        if tuple(next(rows, ())) != HEAD:
            raise ValueError(f"{path}: expected part,quantity,unit")
        for row in rows:
            if not row:
                continue
            if len(row) != 3:
                raise ValueError(f"{path}:{rows.line_num}: expected three fields")
            part, qty, unit = (v.strip() for v in row)
            if not part or not unit or part in items:
                raise ValueError(f"{path}:{rows.line_num}: blank part/unit or duplicate part")
            try:
                amount = Decimal(qty)
            except InvalidOperation as exc:
                raise ValueError(f"{path}:{rows.line_num}: invalid quantity") from exc
            if not amount.is_finite() or amount < 0:
                raise ValueError(f"{path}:{rows.line_num}: quantity must be finite and nonnegative")
            items[part] = (amount, unit.upper())
    return items


def compare(old, new):
    missing = ("", "")
    for part in sorted(old.keys() | new.keys()):
        a, b = old.get(part, missing), new.get(part, missing)
        if part not in old:
            kind = "ADDED"
        elif part not in new:
            kind = "REMOVED"
        elif a[1] != b[1]:
            kind = "UNIT_REVIEW"
        elif a[0] != b[0]:
            kind = "QUANTITY_CHANGED"
        else:
            continue
        yield (part, kind, *a, *b)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old_csv")
    p.add_argument("new_csv")
    args = p.parse_args()
    try:
        changes = list(compare(load(args.old_csv), load(args.new_csv)))
    except (OSError, ValueError, csv.Error) as exc:
        p.exit(2, f"Input error: {exc}\n")
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(OUT)
    for row in changes:
        # Protect string fields from spreadsheet formula interpretation.
        w.writerow([("'" + x if x.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else x)
                    if isinstance(x, str) else x for x in row])


if __name__ == "__main__":
    main()
