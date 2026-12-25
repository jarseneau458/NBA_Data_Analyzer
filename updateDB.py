import sqlite3
import time
import pandas as pd
from nba_api.stats.endpoints import leaguegamelog, leagueleaders, leaguedashteamstats

DB_PATH = "nba_data.db"
# Only refresh the active season so completed seasons (e.g., 2025-26) stay untouched
# and don't trigger unnecessary API calls
CURRENT_SEASON = "2026-27"
SEASON_TYPES = ["Regular Season", "Playoffs", "All Star"]



def table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    """Return True if a SQLite table already exists in the database."""
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    ).fetchone()
    return row is not None


def replace_season_rows(
    conn: sqlite3.Connection, table_name: str, df: pd.DataFrame, season: str) -> None:
    """Swaps out only one season's rows inside a shared multi-season table."""
    if df.empty:
        return

    # Delete only the target season's rows (not the whole table) so older seasons remain intact
    if table_exists(conn, table_name):
        conn.execute(f"DELETE FROM {table_name} WHERE SEASON = ?", (season,))

    # Append the freshly fetched season slice (creates the table if this is a new DB).
    df.to_sql(table_name, conn, if_exists="append", index=False)


def update_database():
    conn = sqlite3.connect(DB_PATH)


    all_player_logs = []
    all_team_logs = []
    all_leaders = []
    all_team_adv = []

    for season_type in SEASON_TYPES:
        print(f"getting data for {CURRENT_SEASON} ({season_type})...")


        try:
            player_df = leaguegamelog.LeagueGameLog(
                season=CURRENT_SEASON,
                season_type_all_star=season_type,
                player_or_team_abbreviation="P",
                direction="DESC",
                sorter="DATE",
            ).get_data_frames()[0]

            if not player_df.empty:

                player_df["SEASON"] = CURRENT_SEASON
                player_df["SEASON_TYPE"] = season_type
                all_player_logs.append(player_df)
            time.sleep(1)  # Pace requests to reduce stats.nba.com rate-limiting.
        except Exception as e:
            print(f"Skipping player logs for {CURRENT_SEASON} ({season_type}): {e}")

        try:
            team_df = leaguegamelog.LeagueGameLog(
                season=CURRENT_SEASON,
                season_type_all_star=season_type,
                player_or_team_abbreviation="T",
                direction="DESC",
                sorter="DATE",
            ).get_data_frames()[0]
            if not team_df.empty:
                team_df["SEASON"] = CURRENT_SEASON
                team_df["SEASON_TYPE"] = season_type
                all_team_logs.append(team_df)
            time.sleep(1)
        except Exception as e:
            print(f"Skipping team logs for {CURRENT_SEASON} ({season_type}): {e}")

        try:
            adv_df = leaguedashteamstats.LeagueDashTeamStats(
                season=CURRENT_SEASON,
                season_type_all_star=season_type,
                measure_type_detailed_defense="Advanced",
            ).get_data_frames()[0]
            if not adv_df.empty:
                adv_df["SEASON"] = CURRENT_SEASON
                adv_df["SEASON_TYPE"] = season_type
                all_team_adv.append(adv_df)
            time.sleep(1)
        except Exception as e:
            print(f"Skipping advanced stats for {CURRENT_SEASON} ({season_type}): {e}")

        try:
            leaders_df = leagueleaders.LeagueLeaders(
                season=CURRENT_SEASON,
                season_type_all_star=season_type,
                stat_category_abbreviation="PTS",
            ).get_data_frames()[0]
            if not leaders_df.empty:
                leaders_df["SEASON"] = CURRENT_SEASON
                leaders_df["SEASON_TYPE"] = season_type
                all_leaders.append(leaders_df)
            time.sleep(1)
        except Exception as e:
            print(f"Skipping league leaders for {CURRENT_SEASON} ({season_type}): {e}")


    with conn:
        if all_player_logs:
            replace_season_rows(
                conn,
                "player_game_logs",
                pd.concat(all_player_logs, ignore_index=True),
                CURRENT_SEASON,
            )
        if all_team_logs:
            replace_season_rows(
                conn,
                "team_game_logs",
                pd.concat(all_team_logs, ignore_index=True),
                CURRENT_SEASON,
            )
        if all_leaders:
            replace_season_rows(
                conn,
                "league_leaders",
                pd.concat(all_leaders, ignore_index=True),
                CURRENT_SEASON,
            )
        if all_team_adv:
            replace_season_rows(
                conn,
                "team_advanced_stats",
                pd.concat(all_team_adv, ignore_index=True),
                CURRENT_SEASON,
            )

    conn.close()
    print(f"Updated {CURRENT_SEASON} successfully!")


if __name__ == "__main__":
    update_database()