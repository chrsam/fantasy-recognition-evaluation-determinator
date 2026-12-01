
import sqlite3
from pathlib import Path

# Locate database
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "fantasy_league.db"

def inspect_trade_data():
    """Inspect database tables needed for trade evaluation."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        print("\n===== DATABASE TABLES =====")

        tables = cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """).fetchall()

        for (table_name,) in tables:
            print(table_name)

        for table_name in [
            "teams",
            "players",
            "roster_entries",
        ]:
            print(f"\n===== {table_name.upper()} SCHEMA =====")

            columns = cursor.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()

            for column in columns:
                print(
                    f"{column[1]} ({column[2]})"
                )

            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            print(f"Total records: {count}")

        print("\n===== ROSTER DISTRIBUTION =====")

        roster_counts = cursor.execute("""
            SELECT
                t.team_id,
                t.team_name,
                COUNT(r.player_id) AS player_count
            FROM teams AS t
            LEFT JOIN roster_entries AS r
                ON t.team_id = r.fantasy_team_id
            GROUP BY 
                t.team_id,
                t.team_name
            ORDER BY t.team_id
        """).fetchall()

        for team_id, team_name, count in roster_counts:
            print(
                f"Team {team_id}: {team_name} "
                f"({count} players)"
                  
            )

        print("\n===== TRADE DATA VALIDATION =====")
        
        # Check for roster entries w/o a matching team.
        orphaned_entries = cursor.execute("""
            SELECT COUNT(*)
            FROM roster_entries AS r
            LEFT JOIN teams AS t
                ON r.fantasy_team_id = t.team_id
            WHERE t.team_id IS NULL
        """).fetchone()[0]

        print(
            f"Roster entries without a valid team: "
            f"{orphaned_entries}"
        )

        # Check whether players appear on multiple fantasy teams
        # within the same season.
        duplicate_players = cursor.execute("""
            SELECT
                season,
                player_id,
                COUNT(DISTINCT fantasy_team_id)
            FROM roster_entries
            GROUP BY season, player_id
            HAVING COUNT(DISTINCT fantasy_team_id) > 1
        """).fetchall()

        print(
            f"Players assigned to multiple teams: "
            f"{len(duplicate_players)}"
        )

        print("\n===== DATA INTEGRITY =====")

        violations = cursor.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print(f"Foreign key violations: {len(violations)}")

    finally:
        connection.close()

if __name__ == "__main__":
    inspect_trade_data()
