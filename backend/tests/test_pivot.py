import pandas as pd
import pytest

from app.services.pivot_service import AGG_MAP


def test_pivot_table_logic():
    df = pd.DataFrame(
        [
            {"region": "North", "month": "2025-01", "revenue": 100},
            {"region": "North", "month": "2025-02", "revenue": 120},
            {"region": "South", "month": "2025-01", "revenue": 80},
        ]
    )
    pivot = pd.pivot_table(
        df, index="region", columns="month", values="revenue", aggfunc="sum", fill_value=0
    ).reset_index()
    assert "region" in pivot.columns
    assert pivot.shape[0] == 2


def test_agg_map_has_sum():
    assert AGG_MAP["sum"] == "sum"
