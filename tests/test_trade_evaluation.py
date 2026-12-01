
import sqlite3
import pytest
import src.evaluate_trades as trade_module

@pytest.fixture
def trade_database(tmp_path, monkeypatch):
    """Create an isolated database for trade evaluation tests."""

    database_path = tmp_path / "test_fantasy_league.db"

    connection = sqlite3.connect(database_path)

    try:
        connection.executescript("""
            CREATE TABLE players (
                player_id INTEGER PRIMARY KEY,
                player_name TEXT,
                position TEXT
            );

            CREATE TABLE roster_entries (
                id INTEGER PRIMARY KEY,
                season INTEGER,
                fantasy_team_id INTEGER,
                player_id INTEGER,
                average_points REAL,
                projected_avg_points REAL
            );

            INSERT INTO players VALUES
                (101, 'Test Running Back', 'RB'),
                (102, 'Test Tight End', 'TE'),
                (103, 'Test Wide Receiver', 'WR');

            INSERT INTO roster_entries VALUES
                (1, 2026, 8, 101, 15.68, 14.50),
                (2, 2026, 1, 102, 13.92, 15.00),
                (3, 2026, 1, 103, NULL, 10.00);
        """)

        connection.commit()

    finally:
        connection.close()

    monkeypatch.setattr(
        trade_module,
        "DATABASE_PATH",
        database_path
    )

    monkeypatch.setattr(
        trade_module,
        "ESPN_SEASON",
        2026
    )

    return database_path

def test_valid_trade(trade_database):
    result = trade_module.evaluate_trade(
        team_a_id=8,
        team_b_id=1,
        team_a_sends=[101], 
        team_b_sends=[102], 
    )

    assert result["team_a_sends"] == "Test Running Back"
    assert result["team_b_sends"] == "Test Tight End"

    assert result["team_a_ppg_change"] == pytest.approx(-1.76)
    assert result["team_b_ppg_change"] == pytest.approx(1.76)

def test_invalid_team_a_ownership(trade_database):
    with pytest.raises(ValueError, match="does not own"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[102], 
            team_b_sends=[101], 
        )

def test_invalid_team_b_ownership(trade_database):
    with pytest.raises(ValueError, match="does not own"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[101], 
            team_b_sends=[101], 
        )

def test_trade_with_same_team(trade_database):
    with pytest.raises(ValueError, match="trade with itself"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=8,
            team_a_sends=[101], 
            team_b_sends=[102], 
        )

def test_unsupported_multi_player_trade(trade_database):
    with pytest.raises(ValueError, match="one for one"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[101], 
            team_b_sends=[102, 103], 
        )

def test_empty_trade(trade_database):
    with pytest.raises(ValueError, match="one for one"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[], 
            team_b_sends=[102], 
        )

def test_missing_ppg(trade_database):
    with pytest.raises(ValueError, match="missing PPG"):
        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[101], 
            team_b_sends=[103], 
        )

def test_trade_does_not_modify_rosters(trade_database):
    connection = sqlite3.connect(trade_database)

    try:
        before = connection.execute("""
            SELECT *
            FROM roster_entries
            ORDER BY id
        """).fetchall()

        trade_module.evaluate_trade(
            team_a_id=8,
            team_b_id=1,
            team_a_sends=[101], 
            team_b_sends=[102], 
        )

        after = connection.execute("""
            SELECT *
            FROM roster_entries
            ORDER BY id
        """).fetchall()

        assert before == after

    finally:
        connection.close()