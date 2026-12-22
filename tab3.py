import pandas as pd
import streamlit as st
from league_analyzer import get_league_leaders

def render_league_leaders_tab(season, season_type):
    st.header("League Leaders")
    min_games = st.number_input("Minimum Games Played", value=0, step=10)
    leaders = get_league_leaders(min_games, season, season_type)

    #flips the column and rows so it shows vertically instead of horizonatlly
    leaders_df = pd.DataFrame(leaders)
    if leaders_df.empty:
        st.write("No leaders found for the specified criteria.")
    else:
        st.dataframe(leaders_df)