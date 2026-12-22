#  NBA Data Analyzer

A web app that allows a user to search players or teams and anaylze thier stats and trends with data via nba_api 

## Features

* **Player & Team Search:** Look up any NBA player or team by full name across different seasons (e.g., `2026-27`) and season types (`Regular Season`, `Playoffs`, `All Star Game`)
* **Season Trends (`tab1.py`):** View season long averages alongside recent performances (Last 10 and Last 5 games)
* **Prop Line Analyzer (`tab2.py`):**
  * Select a  stat category and enter a custom prop line to calculate the season long, last 5, or last 10 Over/Under hit rates
  * Visualize the last 10 games with an Altair bar chart featuring a red threshold line for the selected prop.
  * Filter by a specific opponent to view  matchup averages and recent game logs.

* **League Leaders (`tab3.py`):** Displays per game league leaders across major statistical categories like (`PTS`, `REB`, `AST`, `STL`, `BLK`, `FG3M`, etc.)

##  Tech Stack

* **Frontend / UI:** [Streamlit](https://streamlit.io/), [Altair](https://altair-viz.github.io/)
* **Data Handling :** [Pandas](https://pandas.pydata.org/)

* **Data Source:** [nba_api](https://github.com/swar/nba_api)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/jarseneau458/nba_data_analyzer.git
   cd nba_data_analyzer


2. **Install the  packages:**
   ```bash
   pip install streamlit pandas altair nba_api
   ```

### Running the App

Launch the Streamlit server using...:

```bash
streamlit run app.py
```


##  How To Use

1. Use the search sidebar on the left to enter a player's full name (e.g., `Jayson Tatum`) or a team's full name (e.g., `Boston Celtics`).
2. Specify the season(e.g., `2025-26`) and season type( e.g., `regular season`, `playoffs`)
3. Click Analyze to load the data and explore the season trends, Prop Analyzer , and League Leaders tabs.
