# BOM Diff Lab CLI

A small offline tool for comparing two revisions of a flat bill of materials. Intended for engineering teams that need to inspect additions, removals, quantity changes, and unit mismatches before handing a BOM downstream.

## Run

Requires Python 3.9+; no dependencies, accounts, network calls, or ERP access.

```sh
python3 bomdiff.py examples/old.csv examples/new.csv > changes.csv
python3 -m unittest -v
```

Input: UTF-8 CSV with header `part,quantity,unit`. Use one row per part; duplicates are rejected, not summed. Quantities are nonnegative decimals. Part IDs are case-sensitive; units are normalized to uppercase. For a unit change such as 2 BOX to 24 PCS, review the packaging specification separately. The tool does not assume a conversion and never edits the inputs. All included records are synthetic.

## Limits and contributions

Flat BOMs only; no supplier prices, data upload, ERP integration, or automatic approval. For bug reports, include a minimal synthetic example and expected output. Planned maintenance focuses on CSV validation, regression tests, and clear release notes.

License: MIT. See LICENSE.
