
import pandas as pd
import pytest
from src.explore_waiver_candidates import (
    classify_transaction,
    process_transactions
)

def make_transaction(
    vor_improvement=2.5,
    actual_ppg_difference=1.5,
    weighted_gap_improvement=0.5,
    post_drop_depth=3,
    drop_position="RB",
):
    """Create a mock waiver transaction for testing."""
    return pd.Series({
        "vor_improvement": vor_improvement,
        "actual_ppg_difference": actual_ppg_difference,
        "weighted_gap_improvement": weighted_gap_improvement,
        "post_drop_depth": post_drop_depth,
        "drop_position": drop_position,
    })

def test_strong_candidate():
    transaction = make_transaction()
    result = classify_transaction(transaction)
    assert result == "STRONG CANDIDATE"

def test_worth_considering():
    transaction = make_transaction(vor_improvement=1.0)
    result = classify_transaction(transaction)
    assert result == "WORTH CONSIDERING"

def test_insufficient_positional_depth():
    transaction = make_transaction(post_drop_depth=2)
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_negative_historical_production():
    transaction = make_transaction(actual_ppg_difference=-1.0)
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_zero_vor_improvement():
    transaction = make_transaction(vor_improvement=0)
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_missing_historical_production():
    transaction = make_transaction(actual_ppg_difference=float("nan"))
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_missing_vor_improvement():
    transaction = make_transaction(vor_improvement=float("nan"))
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_missing_weighted_gap_improvement():
    transaction = make_transaction(
        weighted_gap_improvement=float("nan")
    )
    result = classify_transaction(transaction)
    assert result == "LOW PRIORITY"

def test_process_empty_transactions():
    result = process_transactions([])
    assert isinstance(result, pd.DataFrame)
    assert result.empty

def test_process_transactions_filters_nonpositive_vor():
    transaction = {
        "pickup": "Test Pickup",
        "drop": "Test Drop",
        "pickup_position": "RB",
        "drop_position": "RB",
        "vor_improvement": 2.5,
        "actual_ppg_difference": 1.5,
        "projected_ppg_difference": 1.0,
        "weighted_gap_improvement": 0.5,
        "post_drop_depth": 3,
    }

    negative_transaction = {
        **transaction,
        "pickup": "Negative VOR Player",
        "vor_improvement": -1.0,
    }

    result = process_transactions([
        transaction,
        negative_transaction
    ])

    assert len(result) == 1
    assert result.iloc[0]["pickup"] == "Test Pickup"
    assert result.iloc[0]["recommendation"] == "STRONG CANDIDATE"
    assert result.iloc[0]["recommendation_rank"] == 1
