
import sqlite3
from pathlib import Path

# Locate database
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "fantasy_league.db"
ESPN_SEASON = 2026

def get_rostered_player(connection, team_id, player_id):
    """Retrieve a player owned by a specific fantasy team."""

    query = """
        SELECT
            r.fantasy_team_id,
            r.player_id,
            p.player_name,
            p.position,
            r.average_points,
            r.projected_avg_points
        FROM roster_entries AS r
        JOIN players AS p
            ON r.player_id = p.player_id
        WHERE 
            r.fantasy_team_id = ?
            AND r.player_id = ?
            AND r.season = ?
    """

    return connection.execute(
        query,
        (team_id, player_id, ESPN_SEASON)
    ).fetchone()

def evaluate_trade(
    team_a_id,
    team_b_id,
    team_a_sends,
    team_b_sends,
):
    """Evaluate a one for one trade between two fantasy teams."""
    if team_a_id == team_b_id:
        raise ValueError("A team cannot trade with itself.")

    if len(team_a_sends) != 1 or len(team_b_sends) != 1:
        raise ValueError(
            "This version only support one for one trades."
        )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        player_a = get_rostered_player(
            connection,
            team_a_id,
            team_a_sends[0]
        )

        player_b = get_rostered_player(
            connection,
            team_b_id,
            team_b_sends[0]
        )

        if player_a is None:
            raise ValueError(
                f"Team {team_a_id} does not own "
                f"player {team_a_sends[0]}"
            )

        if player_b is None:
            raise ValueError(
                f"Team {team_b_id} does not own "
                f"player {team_b_sends[0]}"
            )

        # Player tuple:
        # team_id, player_id, name, position,
        # average_points, projected_avg_points
        player_a_ppg = player_a[4]
        player_b_ppg = player_b[4]

        if player_a_ppg is None or player_b_ppg is None:
            raise ValueError(
                "Cannot evaluate players with missing PPG."
            )

        team_a_ppg_change = player_b_ppg - player_a_ppg
        team_b_ppg_change = player_a_ppg - player_b_ppg

        return {
            "team_a_id": team_a_id,
            "team_b_id": team_b_id,
            "team_a_sends": player_a[2],
            "team_b_sends": player_b[2],
            "team_a_ppg_change": round(team_a_ppg_change, 2),
            "team_b_ppg_change": round(team_b_ppg_change, 2),
        }

    finally:
        connection.close()

