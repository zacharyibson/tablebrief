# TableBrief

A small, honest CSV profiler that runs entirely offline. Point it at a
CSV file and get a faithful first look at the data before you analyze it:
shape, per-column types, missing values, numeric summaries, most common
values, and duplicate rows.

**Live demo:** https://huggingface.co/spaces/zacharyibson6/tablebrief

## Why

Most data problems — a column of numbers stored as text, a fifth of the
rows missing a value, silent duplicate rows — are visible in the first
minute if you look. TableBrief does that first look for you, without
uploading your data anywhere.

## How it works

TableBrief is a **rule-based** tool, not a language model:

1. Parse the CSV (quoted fields and ragged rows handled).
2. Infer each column's type: integer, number, date, boolean, or text.
3. Report missing values, unique counts, top values, and — for numeric
   columns — min, max, mean, and median.

No API key, no network calls, no third-party dependencies — just the
Python standard library. Your data never leaves your machine.

## Quick start

```bash
git clone https://github.com/zacharyibson/tablebrief
cd tablebrief

# Profile the bundled example
python3 tablebrief.py examples/sample.csv

# Profile your own file, or pipe CSV in
python3 tablebrief.py my-data.csv --json
cat data.csv | python3 tablebrief.py
```

Example output for `examples/sample.csv` (also saved in
`examples/sample_output.txt`):

```text
Table: 5 rows x 4 columns, 0 duplicate row(s).
- city (text): 5 unique, 0 missing (0.0%); top: Lisbon x1, Porto x1, Braga x1
- population (integer): 5 unique, 0 missing (0.0%); min 65000, max 545000, mean 236000, median 193000
- founded (integer): 4 unique, 1 missing (20.0%); min 1123, max 1540, mean 1237.25, median 1143
- coastal (boolean): 2 unique, 0 missing (0.0%); top: yes x3, no x2
```

## Use it as a library

```python
from tablebrief import profile_csv

profile = profile_csv(open("data.csv").read())
print(profile.rows, profile.duplicate_rows)
for column in profile.profiles:
    print(column.name, column.kind, column.missing_pct)
```

## Tests

```bash
python3 -m unittest -v
```

## Limitations

- Type inference is all-or-nothing per column: one stray text value makes
  a numeric column "text" (which is often exactly what you want to know).
- Dates are recognized in ISO `YYYY-MM-DD` form only.
- The first row is always treated as the header.

## License

MIT — see [LICENSE](LICENSE).
