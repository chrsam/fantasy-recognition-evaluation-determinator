
import pandas as pd
import pytest
from src.explore_waiver_candidates import (
    classify_recent_form,
)

def make_transaction(
    recent_ppg_difference=2.0,
    recent_5_ppg_difference=1.5,
    pickup_freshness="CURRENT",
    drop_freshness="CURRENT",
):
    """Create a mock transaction for recent-form testing."""
    return pd.Series({
        "recent_ppg_difference": recent_ppg_difference,
        "recent_5_ppg_difference": recent_5_ppg_difference,
        "pickup_freshness": pickup_freshness,
        "drop_freshness": drop_freshness,
    })

def test_supports_pickup():
    transaction = make_transaction()
    assert classify_recent_form(transaction) == "SUPPORTS PICKUP"

def test_mixed_recent_performance():
    transaction = make_transaction(
        recent_ppg_difference=-1.0,
        recent_5_ppg_difference=2.0,
    )
    assert classify_recent_form(transaction) == "MIXED"

def test_caution():
    transaction = make_transaction(
        recent_ppg_difference=-2.0,
        recent_5_ppg_difference=-1.0,
    )
    assert classify_recent_form(transaction) == "CAUTION"

def test_stale_data():
    transaction = make_transaction(
        pickup_freshness="STALE"
    )
    assert classify_recent_form(transaction) == "STALE DATA"

def test_insufficient_data():
    transaction = make_transaction(
        recent_ppg_difference=float("nan")
    )
    assert classify_recent_form(transaction) == "INSUFFICIENT DATA"

def test_one_week_old_data():
    transaction = make_transaction(
        pickup_freshness="ONE WEEK OLD"
    )
    assert classify_recent_form(transaction) == "SUPPORTS PICKUP"

def test_zero_recent_difference():
    transaction = make_transaction(
        recent_ppg_difference=0.0
    )
    assert classify_recent_form(transaction) == "MIXED"

def test_unknown_freshness():
    transaction = make_transaction(
        pickup_freshness="UNKNOWN"
    )
    assert classify_recent_form(transaction) == "INSUFFICIENT DATA"
