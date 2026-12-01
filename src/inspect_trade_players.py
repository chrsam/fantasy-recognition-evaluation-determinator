
import sqlite3

from src.evaluate_trades import DATABASE_PATH, ESPN_SEASON

def inspect_trade_players():
    connection = sqlite3.connect(DATABASE_PATH)\

    try:
        query = """
            SELECT
                t.team_id,
                t.team_name,
                p.player_id,
                p.player_name,
                p.position,
                r.average_points
            FROM roster_entries AS r
            JOIN teams AS t
                ON r.fantasy_team_id = t.team_id
            JOIN players AS p
                ON r.player_id = p.player_id
            WHERE r.season = ?
            ORDER BY
                t.team_id,
                r.average_points DESC
        """

        rows = connection.execute(
            query,
            (ESPN_SEASON,)
        ).fetchall()

        print("\n===== AVAILABLE TRADE PLAYERS =====")

        for row in rows:
            print(
                f"Team {row[0]} | "
                f"{row[1]} | "
                f"Player ID: {row[2]} | "
                f"{row[3]} ({row[4]}) |"
                f"{row[5]} PPG"
            )

    finally:
        connection.close()

if __name__ == "__main__":
    inspect_trade_players() 
