# Usage guide

## Basic use
```python
from report import report

report(df)                        # DataFrame
report("data.csv")                # file
report("book.xlsx")               # all sheets
report("shop.db")                 # all SQLite tables
report("shop.db", table="orders") # one table
report("mysql+pymysql://user:password@localhost/shop", limit=None)
```
Never commit real passwords to GitHub.

## Extra packages
| Source | Install |
|---|---|
| MySQL | `pip install pymysql` |
| PostgreSQL | `pip install psycopg2-binary` |
| Parquet | `pip install pyarrow` |
| Old Excel `.xls` | `pip install xlrd` |

## Load automatically in Jupyter (macOS / Linux)
```bash
mkdir -p ~/.ipython/profile_default/startup
cp report.py ~/.ipython/profile_default/startup/
```
Restart the kernel. `report()` now works without an import.

## Reading the output
| Section | Meaning |
|---|---|
| STRUCTURE | Type, nulls and unique values for each column |
| STATISTICS | Summary of number columns |
| CORRELATION | -1 to +1; it does not prove cause |
| DATE RANGE | First and last date |
| MISSING VALUES | Suggested actions; review before running |
| ISSUES TO CHECK | Things to look at, not always errors |
| LINKS BETWEEN SHEETS | Shared columns you can merge on |

An outlier is a value below Q1 − 1.5×IQR or above Q3 + 1.5×IQR.
