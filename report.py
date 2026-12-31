"""report.py - a health report for any data in one line.

    from report import report
    report(df)                       # DataFrame
    report("sales.csv")              # csv / tsv / xlsx / json / parquet
    report("shop.db")                # SQLite: all tables
    report(engine)                   # MySQL / PostgreSQL (SQLAlchemy engine or URL)
    report(engine, table="orders")   # one table only
"""
import os
import pandas as pd


def _statistics(num):
    table = {}
    for i, col in enumerate(num.columns):
        x = num.iloc[:, i].dropna().astype(float)
        if x.empty:
            continue
        q1, q3 = x.quantile(0.25), x.quantile(0.75)
        iqr, mean, std, mode = q3 - q1, x.mean(), x.std(), x.mode()
        table[col] = {
            "count": len(x), "sum": x.sum(), "mean": mean, "median": x.median(),
            # no mode when every value appears only once
            "mode": mode.iloc[0] if x.duplicated().any() else float("nan"),
            "min": x.min(), "max": x.max(), "range": x.max() - x.min(),
            "variance": x.var(), "std_dev": std,
            "cv_%": std / abs(mean) * 100 if mean else float("nan"),
            "Q1": q1, "Q3": q3, "IQR": iqr,
            "skewness": x.skew(), "kurtosis": x.kurt(),
            "outliers": ((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).sum(),
        }
    if not table:
        return
    print("\n--- STATISTICS ---")
    print(pd.DataFrame(table).round(2).to_string())

    if num.shape[1] > 1 and len(num) > 2:
        print("\n--- CORRELATION (-1 to +1) ---")
        print(num.corr().round(2).to_string())


def _missing_advice(df):
    """Suggest what to do with each column that has missing values."""
    lines = []
    for i, col in enumerate(df.columns):
        s = df.iloc[:, i]
        pct = s.isna().mean() * 100
        if pct == 0:
            continue
        c = f"df[{col!r}]"
        name = str(col).lower().replace("_", " ")
        if pct == 100:
            tip, code = "fully empty: look it up from another table, or drop it", f"df = df.drop(columns={col!r})"
        elif name == "id" or name.endswith(" id"):
            tip, code = "missing ID: check the source, never invent one", f"df[{c}.isna()]"
        elif pct > 50:
            tip, code = "more than half missing: drop it unless it matters", f"df = df.drop(columns={col!r})"
        elif pd.api.types.is_datetime64_any_dtype(s):
            tip, code = "missing date: check the source", f"df[{c}.isna()]"
        elif pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            tip, code = "number: the median is a safe fill", f"{c} = {c}.fillna({c}.median())"
        elif s.nunique() <= 0.5 * s.count():
            tip, code = "category: label it", f"{c} = {c}.fillna('Unknown')"
        else:
            tip, code = "personal / unique text: don't guess", f"{c} = {c}.fillna('Not provided')"
        lines.append(f"  {col} ({pct:.1f}%) - {tip}\n      {code}")
    if lines:
        print("\n--- MISSING VALUES: WHAT YOU CAN DO ---")
        print("\n".join(lines))


def _summary(df, naam="DataFrame"):
    print(f"\n{'=' * 70}\n  {naam}\n{'=' * 70}")
    rows, cols = df.shape
    mb = df.memory_usage(deep=True).sum() / 1024**2
    print(f"Rows: {rows:,} | Columns: {cols} | Memory: {mb:.2f} MB")
    if rows == 0 or cols == 0:
        print("Table is empty. Columns:", list(df.columns))
        return

    # turn list/dict columns into text, else the duplicate check fails
    safe = df.copy()
    for i in range(cols):
        s = safe.iloc[:, i]
        if s.dtype == object and s.map(lambda v: isinstance(v, (list, dict, set))).any():
            safe.isetitem(i, s.astype(str))

    print(f"Duplicate rows: {safe.duplicated().sum():,}")

    info, problems = [], []
    for i, col in enumerate(safe.columns):
        s = safe.iloc[:, i]
        nulls, unique = int(s.isna().sum()), s.nunique()
        pct = nulls / rows * 100
        sample = s.dropna()
        info.append({"column": col, "type": str(s.dtype), "nulls": nulls,
                     "null_%": round(pct, 1), "unique": unique,
                     "example": str(sample.iloc[0])[:25] if len(sample) else "-"})

        if pct > 5 and nulls < rows:
            problems.append(f"{col}: {pct:.1f}% of values are null")
        if unique == 1 and rows > 1:
            problems.append(f"{col}: has only one distinct value")
        if unique == rows and rows > 1 and not pd.api.types.is_float_dtype(s) and not pd.api.types.is_datetime64_any_dtype(s):
            problems.append(f"{col}: every value is unique (possible ID / primary key)")
        if pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s):
            text = sample[sample.map(lambda v: isinstance(v, str))]
            if len(text):
                spaces = int((text != text.str.strip()).sum())
                if spaces:
                    problems.append(f"{col}: {spaces} values have extra leading/trailing spaces")
                if text.str.strip().str.lower().nunique() < text.nunique():
                    problems.append(f"{col}: inconsistent capitals or spaces (Delhi vs delhi)")
                if pd.to_numeric(text, errors="coerce").notna().all():
                    problems.append(f"{col}: numbers are stored as text")

    print("\n--- STRUCTURE ---")
    print(pd.DataFrame(info).to_string(index=False))

    empty = [str(c) for c, e in zip(safe.columns, safe.isna().all()) if e]
    if empty:
        print(f"\nEmpty columns ({len(empty)}): {', '.join(empty)}")

    num = safe.select_dtypes("number").dropna(axis=1, how="all")
    num = num.loc[:, [not str(c).lower().replace("_", " ").endswith(" id")
                      and str(c).lower() != "id" for c in num.columns]]
    if num.shape[1]:
        _statistics(num)

    dates = safe.select_dtypes(["datetime", "datetimetz"]).dropna(axis=1, how="all")
    if dates.shape[1]:
        print("\n--- DATE RANGE ---")
        for i, col in enumerate(dates.columns):
            d = dates.iloc[:, i]
            print(f"  {col}: {d.min():%d %b %Y} to {d.max():%d %b %Y}")


    _missing_advice(safe)

    print("\n--- ISSUES TO CHECK ---")
    print("\n".join(f"  ! {p}" for p in problems) if problems else "  No major issues found")


def _links(sheets):
    """Find columns that can join one sheet to another."""
    found = []
    for a, left in sheets.items():
        for b, right in sheets.items():
            if a == b:
                continue
            for col in left.columns.intersection(right.columns):
                key, values = right[col].dropna(), left[col].dropna()
                if len(key) and len(values) and key.is_unique:
                    match = values.isin(key).mean() * 100
                    if match > 0:
                        found.append(f"  {a}.{col} -> {b}.{col} ({match:.0f}% match)")
    if found:
        print("\n--- LINKS BETWEEN SHEETS ---")
        print("\n".join(found))


def _database(source, table, limit):
    from sqlalchemy import create_engine, inspect, text
    engine = create_engine(source) if isinstance(source, str) else source
    insp = inspect(engine)
    q = engine.dialect.identifier_preparer.quote
    names = [table] if table else insp.get_table_names()
    print(f"Tables ({len(names)}): {', '.join(names)}")

    for t in names:
        with engine.connect() as con:
            total = con.execute(text(f"SELECT COUNT(*) FROM {q(t)}")).scalar()
            sql = f"SELECT * FROM {q(t)}" + (f" LIMIT {int(limit)}" if limit else "")
            df = pd.read_sql(text(sql), con)
        _summary(df, f"Table: {t} ({total:,} rows in database)")
        if len(df) < total:
            print(f"  Note: report is based on the first {len(df):,} rows only")
        pk = insp.get_pk_constraint(t).get("constrained_columns") or []
        print(f"\nPrimary key: {', '.join(pk) or 'not defined'}")
        for fk in insp.get_foreign_keys(t):
            print(f"Foreign key: {', '.join(fk['constrained_columns'])} -> "
                  f"{fk['referred_table']}.{', '.join(fk['referred_columns'])}")


def report(source, table=None, limit=100_000):
    """Report on any data. limit=None reads the full database table."""
    if isinstance(source, pd.DataFrame):
        return _summary(source)
    if isinstance(source, pd.Series):
        return _summary(source.to_frame())
    if not isinstance(source, (str, os.PathLike)):
        if hasattr(source, "dialect"):                 # SQLAlchemy engine
            return _database(source, table, limit)
        return _summary(pd.DataFrame(source))           # list / dict

    path = os.fspath(source)
    if "://" in path:
        return _database(path, table, limit)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext in (".db", ".sqlite", ".sqlite3"):
        return _database(f"sqlite:///{path}", table, limit)
    if ext in (".xlsx", ".xls"):
        sheets = pd.read_excel(path, sheet_name=None)
        print(f"Sheets ({len(sheets)}): {', '.join(sheets)}")
        for sheet, df in sheets.items():
            _summary(df, f"Sheet: {sheet}")
        return _links(sheets)
    readers = {".csv": pd.read_csv, ".json": pd.read_json, ".parquet": pd.read_parquet,
               ".tsv": lambda p: pd.read_csv(p, sep="\t")}
    if ext not in readers:
        raise ValueError(f"Unsupported file type: {ext}")
    _summary(readers[ext](path), os.path.basename(path))
