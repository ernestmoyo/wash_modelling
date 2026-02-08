"""Tests for export functionality."""

import pandas as pd

from darwash.export.reports import generate_ward_summary


def test_generate_ward_summary():
    df = pd.DataFrame({
        "ward_name": ["A", "B", "C", "D", "E"],
        "district": ["D1", "D1", "D2", "D2", "D2"],
        "risk_score": [80.0, 60.0, 40.0, 20.0, 10.0],
        "risk_category": ["high", "moderate", "moderate", "low", "very_low"],
    })
    summary = generate_ward_summary(df, top_n=3)
    assert "DarWASH Risk Surface Summary" in summary
    assert "Total wards: 5" in summary
    assert "A (D1): 80.0" in summary
