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
git clone https://github.com/YOUR-USERNAME/data-report.git
cd data-report
pip install -r requirements.txt
```
Or download the ZIP from the green **Code** button.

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
