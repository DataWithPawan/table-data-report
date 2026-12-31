# data-report

A health report for any data in one line of Python.

```python
from report import report
report("examples/orders.csv")
```

## Features
- Rows, columns, memory, data types, unique values
- Null and duplicate detection
- Text problems: extra spaces, `Delhi` vs `delhi`, numbers stored as text
- Statistics: mean, median, mode, variance, standard deviation, IQR, skewness, kurtosis, outliers, correlation
- Date ranges
- Suggestions for missing values (printed only, never applied)
- Excel: every sheet, plus columns that can link sheets
- Databases: every table, with primary and foreign keys

## Supported sources
pandas DataFrame or Series, list, dict, CSV, TSV, Excel, JSON, Parquet, SQLite, and any SQLAlchemy database such as MySQL or PostgreSQL.

## Installation
```bash
git clone https://github.com/wd993236-sudo/table-data-report.git
cd table-data-report
pip install -r requirements.txt
```
Or download the ZIP from the green **Code** button.

## Example Output
```text
======================================================================
  DataFrame
======================================================================
Rows: 4 | Columns: 3 | Memory: 0.00 MB
Duplicate rows: 0

--- STRUCTURE ---
column    type  nulls  null_%  unique example
  city     str      1    25.0       3   Delhi
 sales float64      1    25.0       3   100.0
    id   int64      0     0.0       4       1

--- STATISTICS ---
             sales
count         3.00
sum         700.00
mean        233.33
median      200.00
mode           NaN
min         100.00
max         400.00
range       300.00
variance  23333.33
std_dev     152.75
cv_%         65.47
Q1          150.00
Q3          300.00
IQR         150.00
skewness      0.94
kurtosis       NaN
outliers      0.00

--- MISSING VALUES: WHAT YOU CAN DO ---
  city (25.0%) - personal / unique text: don't guess
      df['city'] = df['city'].fillna('Not provided')
  sales (25.0%) - number: the median is a safe fill
      df['sales'] = df['sales'].fillna(df['sales'].median())

--- ISSUES TO CHECK ---
  ! city: 25.0% of values are null
  ! city: 1 values have extra leading/trailing spaces
  ! city: inconsistent capitals or spaces (Delhi vs delhi)
  ! sales: 25.0% of values are null
  ! id: every value is unique (possible ID / primary key)
```

## Documentation
- [Usage guide](docs/USAGE.md)

## Limitations
- Dates in CSV files are read as text, so they get no date range.
- Database reports use the first 100,000 rows of each table (`limit=None` reads all).
- `.xls`, Parquet, MySQL and PostgreSQL need extra packages (see the usage guide).
- ID columns are recognised by name (`id`, or ending in ` id` / `_id`).

## Author
Pawan Kumar

## License
[MIT](LICENSE)
