from nba_api.stats.endpoints import TeamDashboardByGeneralSplits, teamgamelog
from nba_api.stats.static.teams import find_teams_by_full_name
import sqlite3
import pandas as pd
from nba_api.stats.static.teams import find_teams_by_full_name
import os
from BaseAnalyzer import BaseAnalyzer


class TeamAnalyzer(BaseAnalyzer):
    def __init__(self, team_name, season, season_type):
        super().__init__()
        self.full_name = team_name
        self.team_id = find_teams_by_full_name(team_name)[0]['id']
        self.season = season
        self.season_type = season_type
        self.team_record_list = ['W', 'L']
        self.stats_tracked = ['PTS', 'AST', 'REB', 'OREB', 'DREB', 'STL', 'BLK','FGM', 'FGA', 'FG3M', 'FG3A',
                              'FTM', 'FTA', 'TOV', 'PF']
        self.advanced_team_stats_list = ['OFF_RATING', 'DEF_RATING']

        conn = sqlite3.connect("nba_data.db")
        query = """
                SELECT * FROM team_game_logs
                WHERE TEAM_ID = ? AND SEASON = ? AND SEASON_TYPE = ?
                ORDER BY GAME_DATE DESC
                """
        self.df = pd.read_sql_query(query, conn, params=(self.team_id, self.season, self.season_type))
        conn.close()

        self.last_10 = self.df.head(10)
        self.last_5 = self.df.head(5)


        self.hidden_columns = ['SEASON_ID', 'Team_ID', 'Game_ID', 'W', 'L', 'W_PCT', 'VIDEO_AVAILABLE', 'MIN']

    def get_team_stats(self):
        team_stats = TeamDashboardByGeneralSplits(team_id=self.team_id, season=self.season,
                                                  season_type_all_star=self.season_type).get_data_frames()[0]
        team_record = team_stats[self.team_record_list]
        team_stats_df = team_stats[self.stats_tracked]

        advanced_team_stats = (TeamDashboardByGeneralSplits(team_id=self.team_id, season=self.season, season_type_all_star=self.season_type,
                                     measure_type_detailed_defense='Advanced').get_data_frames())[0]
        advanced_team_stats_df = advanced_team_stats[self.advanced_team_stats_list]

        total_games = (team_record['W'] + team_record['L'])[0]
        team_stats_df = round((team_stats_df / total_games), 1)

        return {
            "Team Name": self.full_name,
            "Team Record": team_record.to_dict(orient='records'),
            "Stats": team_stats_df.to_dict(orient='records'),
            "Advanced Stats": advanced_team_stats_df.to_dict(orient='records'),
        }


if __name__ == "__main__":
    team_analyzer = TeamAnalyzer("Golden State Warriors", "2025-26", "Regular Season")

    print(team_analyzer.get_team_stats())