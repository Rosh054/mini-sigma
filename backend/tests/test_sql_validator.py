import pytest

from app.services.sql_validator import extract_table_references, validate_readonly_sql


def test_validate_select_ok():
    sql = validate_readonly_sql("SELECT region, SUM(revenue) FROM u_1.ds_abc GROUP BY region")
    assert "SELECT" in sql


def test_reject_insert():
    with pytest.raises(ValueError, match="Only SELECT"):
        validate_readonly_sql("INSERT INTO t VALUES (1)")


def test_reject_drop():
    with pytest.raises(ValueError, match="single SQL statement"):
        validate_readonly_sql("SELECT * FROM t; DROP TABLE t")


def test_extract_table_reference():
    refs = extract_table_references("SELECT * FROM u_1.ds_salesdemo")
    assert "u_1.ds_salesdemo" in refs or "ds_salesdemo" in refs
