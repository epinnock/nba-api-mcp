# NBA API MCP Server

A comprehensive Model Context Protocol (MCP) server that provides access to NBA statistics, live game data, and analytics through the [nba_api](https://github.com/swar/nba_api) package.

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- **36 Tools** organized into 6 categories:
  - **Player Tools** (8) - Search, info, career stats, game logs, awards, shot charts, comparisons
  - **Team Tools** (8) - Search, info, rosters, stats, game logs, leaders, lineups
  - **Live Data Tools** (4) - Scoreboard, live box scores, play-by-play, betting odds
  - **League Tools** (6) - Standings, leaders, schedules, playoff picture, franchise history
  - **Game Tools** (5) - Find games, box scores (traditional & advanced), play-by-play
  - **Analytics Tools** (5) - Hustle stats, player tracking, matchups, shot zones, clutch stats

- **3 Resources** for quick data access:
  - All NBA players list
  - Active NBA players list
  - All NBA teams list

## Installation

### Prerequisites

- Python 3.10 or higher
- pip or uv package manager

### Install from source

```bash
# Clone the repository
git clone https://github.com/your-username/nba-api-mcp.git
cd nba-api-mcp

# Install with pip
pip install -e .

# Or install with uv
uv pip install -e .
```

### Install dependencies only

```bash
pip install mcp nba_api pydantic
```

## Configuration

### For Kilo Code / VS Code

Add to your MCP settings file (`~/.local/share/code-server/User/globalStorage/kilocode.kilo-code/settings/mcp_settings.json`):

```json
{
  "mcpServers": {
    "nba-api": {
      "command": "python",
      "args": ["-m", "nba_api_mcp.server"],
      "cwd": "/path/to/nba-api-mcp/src",
      "disabled": false,
      "alwaysAllow": [],
      "disabledTools": []
    }
  }
}
```

Or if installed as a package:

```json
{
  "mcpServers": {
    "nba-api": {
      "command": "nba-api-mcp",
      "disabled": false,
      "alwaysAllow": [],
      "disabledTools": []
    }
  }
}
```

### For Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "nba-api": {
      "command": "python",
      "args": ["-m", "nba_api_mcp.server"],
      "cwd": "/path/to/nba-api-mcp/src"
    }
  }
}
```

### For Jan

[Jan](https://jan.ai) is an open-source ChatGPT alternative that supports MCP servers.

#### 1. Install Jan

Download and install Jan from [https://jan.ai/download](https://jan.ai/download)

#### 2. Install the MCP Server

```bash
# Clone and install the NBA API MCP server
git clone https://github.com/epinnock/nba-api-mcp.git
cd nba-api-mcp
pip install -e .
```

#### 3. Configure MCP in Jan

1. Open Jan and go to **Settings** (gear icon)
2. Navigate to **Extensions** → **Model Context Protocol**
3. Enable MCP support
4. Click **Add Server** and configure:

```json
{
  "nba-api": {
    "command": "python3",
    "args": ["-m", "nba_api_mcp.server"],
    "env": {}
  }
}
```

Or edit the MCP configuration file directly:

- **macOS/Linux**: `~/.jan/mcp.json`
- **Windows**: `%APPDATA%\jan\mcp.json`

```json
{
  "mcpServers": {
    "nba-api": {
      "command": "python3",
      "args": ["-m", "nba_api_mcp.server"],
      "env": {}
    }
  }
}
```

#### 4. Restart Jan

Restart Jan for the MCP server to be loaded. You should see the NBA API tools available in your conversations.

#### 5. Using with Jan

Once configured, you can ask Jan questions like:

- "What are tonight's NBA games?"
- "Show me LeBron James' career stats"
- "Get the current NBA standings"
- "Compare Steph Curry and Kevin Durant"
- "What's the Lakers roster this season?"

Jan will automatically use the NBA API MCP tools to fetch real-time data.

#### Troubleshooting Jan Setup

If the MCP server doesn't connect:

1. **Check Python Path**: Ensure `python3` is in your PATH, or use the full path:
   ```json
   {
     "command": "/usr/bin/python3",
     "args": ["-m", "nba_api_mcp.server"]
   }
   ```

2. **Check Installation**: Verify the package is installed:
   ```bash
   python3 -c "import nba_api_mcp; print('OK')"
   ```

3. **View Logs**: Check Jan's developer console (Cmd+Option+I / Ctrl+Shift+I) for errors

4. **Manual Test**: Test the server directly:
   ```bash
   python3 -m nba_api_mcp.server
   ```

## Usage Examples

Once configured, you can use the NBA API tools through your MCP client:

### Player Queries

```
"Search for LeBron James"
→ search_players(query="LeBron James")

"Get LeBron's career stats"
→ get_player_career_stats(player_id=2544)

"Show me Steph Curry's shot chart this season"
→ get_player_shot_chart(player_id=201939)

"Compare LeBron and Jordan's stats"
→ compare_players(player_id_1=2544, player_id_2=893)
```

### Team Queries

```
"Show me the Lakers roster"
→ get_team_roster(team_id=1610612747)

"Get Celtics team stats"
→ get_team_stats(team_id=1610612738)

"What are the best Lakers lineups?"
→ get_team_lineups(team_id=1610612747, min_minutes=50)
```

### Live Data

```
"What games are on tonight?"
→ get_scoreboard()

"Get the live box score for today's Lakers game"
→ get_live_box_score(game_id="0022400XXX")

"Show play-by-play for the current game"
→ get_live_play_by_play(game_id="0022400XXX")
```

### League Information

```
"Show NBA standings"
→ get_league_standings()

"Who leads the league in scoring?"
→ get_league_leaders(stat_category="PTS")

"Show the Western Conference playoff picture"
→ get_playoff_picture()
```

### Game Analysis

```
"Find all Lakers vs Celtics games this season"
→ find_games(team_id=1610612747, vs_team_id=1610612738, season="2024-25")

"Get the box score for game 0022400123"
→ get_traditional_box_score(game_id="0022400123")

"Show advanced stats for that game"
→ get_advanced_box_score(game_id="0022400123")
```

### Advanced Analytics

```
"Show hustle stats for all players"
→ get_hustle_stats(player_or_team="player")

"Get player tracking stats for drives"
→ get_player_tracking_stats(stat_category="Drives")

"Show clutch time stats for teams"
→ get_clutch_stats(player_or_team="team", clutch_time="Last 5 Minutes")
```

## Tool Reference

### Player Tools

| Tool | Description |
|------|-------------|
| `search_players` | Search for NBA players by name |
| `get_player_info` | Get detailed player information |
| `get_player_career_stats` | Get career statistics |
| `get_player_game_log` | Get game-by-game stats |
| `get_player_awards` | Get awards and achievements |
| `get_player_shot_chart` | Get shot chart data |
| `compare_players` | Compare two players |
| `get_player_vs_player` | Head-to-head matchup stats |

### Team Tools

| Tool | Description |
|------|-------------|
| `search_teams` | Search for NBA teams |
| `get_team_info` | Get team information |
| `get_team_roster` | Get current roster |
| `get_team_stats` | Get team statistics |
| `get_team_game_log` | Get game results |
| `get_team_leaders` | Get team stat leaders |
| `get_team_lineups` | Get lineup statistics |
| `get_team_vs_player` | Team vs player stats |

### Live Data Tools

| Tool | Description |
|------|-------------|
| `get_scoreboard` | Today's games and scores |
| `get_live_box_score` | Live game box score |
| `get_live_play_by_play` | Live play-by-play |
| `get_game_odds` | Betting odds |

### League Tools

| Tool | Description |
|------|-------------|
| `get_league_standings` | Conference standings |
| `get_league_leaders` | Statistical leaders |
| `get_league_schedule` | Season schedule |
| `get_playoff_picture` | Playoff standings |
| `get_player_stats_leaders` | All player stats |
| `get_franchise_history` | Franchise history |

### Game Tools

| Tool | Description |
|------|-------------|
| `find_games` | Search for games |
| `get_game_summary` | Game summary info |
| `get_traditional_box_score` | Traditional stats |
| `get_advanced_box_score` | Advanced stats |
| `get_play_by_play` | Full play-by-play |

### Analytics Tools

| Tool | Description |
|------|-------------|
| `get_hustle_stats` | Hustle statistics |
| `get_player_tracking_stats` | Tracking data |
| `get_matchup_stats` | Defensive matchups |
| `get_shot_zones` | Shot zone statistics |
| `get_clutch_stats` | Clutch time stats |

## Common Player/Team IDs

### Popular Player IDs
- LeBron James: `2544`
- Stephen Curry: `201939`
- Kevin Durant: `201142`
- Giannis Antetokounmpo: `203507`
- Nikola Jokić: `203999`
- Luka Dončić: `1629029`
- Joel Embiid: `203954`
- Jayson Tatum: `1628369`

### Team IDs
- Los Angeles Lakers: `1610612747`
- Boston Celtics: `1610612738`
- Golden State Warriors: `1610612744`
- Miami Heat: `1610612748`
- New York Knicks: `1610612752`
- Chicago Bulls: `1610612741`
- Brooklyn Nets: `1610612751`
- Philadelphia 76ers: `1610612755`

Use `search_players` or `search_teams` to find IDs for any player or team.

## Development

### Running locally

```bash
cd nba-api-mcp
python -m nba_api_mcp.server
```

### Running tests

```bash
pip install -e ".[dev]"
pytest
```

### Code formatting

```bash
black src/
isort src/
```

## API Rate Limiting

The NBA API may rate limit requests. The server handles this gracefully, but for best results:
- Avoid making too many requests in quick succession
- Cache results when possible
- Use the static resources for player/team lookups

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [nba_api](https://github.com/swar/nba_api) - The excellent NBA API client this server is built upon
- [Model Context Protocol](https://modelcontextprotocol.io/) - The MCP specification

## Disclaimer

This project is not affiliated with or endorsed by the NBA. All NBA data is sourced from publicly available APIs. Please respect NBA.com's [Terms of Use](https://www.nba.com/termsofuse).