import sqlite3
import time
import pandas as pd
from nba_api.stats.endpoints import leaguegamelog, leagueleaders, leaguedashteamstats

DB_PATH = "nba_data.db"
SEASONS = ["2026-27", "2025-26"]
SEASON_TYPES = ["Regular Season", "Playoffs", "All Star"]

def update_database():
    conn = sqlite3.connect(DB_PATH)

    all_player_logs=[]
    all_team_logs=[]
    all_leaders = []
    all_team_adv = []

    for season in SEASONS:
        for season_type in SEASON_TYPES:
            print(f"getting data for {season} ({season_type})...")
            try:
                player_df = leaguegamelog.LeagueGameLog(
                    season=season,
                    season_type_all_star=season_type,
                    player_or_team_abbreviation="P",
                    direction="DESC",
                    sorter="DATE",
                ).get_data_frames()[0]
                if not player_df.empty:
                    player_df["SEASON"] = season
                    player_df["SEASON_TYPE"] = season_type
                    all_player_logs.append(player_df)
                time.sleep(1)


                team_df = leaguegamelog.LeagueGameLog(
                    season=season,
                    season_type_all_star=season_type,
                    player_or_team_abbreviation="T",
                    direction="DESC",
                    sorter="DATE",
                ).get_data_frames()[0]


                if not team_df.empty:
                    team_df["SEASON"] = season
                    team_df["SEASON_TYPE"] = season_type
                    all_team_logs.append(team_df)
                time.sleep(1)


                #advanced team stats
                adv_df = leaguedashteamstats.LeagueDashTeamStats(
                    season=season,
                    season_type_all_star=season_type,
                    measure_type_detailed_defense="Advanced",
                ).get_data_frames()[0]
                if not adv_df.empty:
                    adv_df["SEASON"] = season
                    adv_df["SEASON_TYPE"] = season_type
                    all_team_adv.append(adv_df)
                time.sleep(1)

                leaders_df = leagueleaders.LeagueLeaders(
                    season=season,
                    season_type_all_star=season_type,
                    stat_category_abbreviation="PTS",
                ).get_data_frames()[0]
                if not leaders_df.empty:
                    leaders_df["SEASON"] = season
                    leaders_df["SEASON_TYPE"] = season_type
                    all_leaders.append(leaders_df)
                time.sleep(1)
            except Exception as e:
                print(f"Skipping {season} ({season_type}): {e}")

    if all_player_logs:
        pd.concat(all_player_logs, ignore_index=True).to_sql("player_game_logs", conn, if_exists="replace", index=False)
    if all_team_logs:
        pd.concat(all_team_logs, ignore_index=True).to_sql("team_game_logs", conn, if_exists="replace", index=False)
    if all_leaders:
        pd.concat(all_leaders, ignore_index=True).to_sql("league_leaders", conn, if_exists="replace", index=False)

    if all_team_adv:
        pd.concat(all_team_adv, ignore_index=True).to_sql("team_advanced_stats", conn, if_exists="replace", index=False)

    conn.close()
    print("Database updated successfully!")

if __name__ == "__main__":
    update_database()