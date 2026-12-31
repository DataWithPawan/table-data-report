import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from report import report


def test_finds_problems(capsys):
    report(pd.DataFrame({"city": ["Delhi", "delhi ", None]}))
    out = capsys.readouterr().out
    assert "extra leading/trailing spaces" in out
    assert "MISSING VALUES" in out


def test_does_not_change_data():
    df = pd.DataFrame({"a": [1, None, 1], "b": ["x", "x", None]})
    before = df.copy()
    report(df)
    pd.testing.assert_frame_equal(df, before)


def test_excel_links(tmp_path, capsys):
    path = tmp_path / "book.xlsx"
    with pd.ExcelWriter(path) as writer:
        pd.DataFrame({"Customer ID": ["a", "a"]}).to_excel(writer, sheet_name="orders", index=False)
        pd.DataFrame({"Customer ID": ["a", "b"]}).to_excel(writer, sheet_name="customers", index=False)
    report(path)
    assert "orders.Customer ID -> customers.Customer ID" in capsys.readouterr().out


def test_sqlite(tmp_path, capsys):
    path = tmp_path / "shop.db"
    con = sqlite3.connect(path)
    con.execute("create table orders (id integer primary key)")
    con.execute("insert into orders values (1)")
    con.commit()
    con.close()
    report(path)
    assert "Primary key: id" in capsys.readouterr().out
