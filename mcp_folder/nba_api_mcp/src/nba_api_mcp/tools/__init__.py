"""Tool modules for the NBA API MCP Server."""

from .player_tools import (
    search_players,
    get_player_info,
    get_player_career_stats,
    get_player_game_log,
    get_player_awards,
    get_player_shot_chart,
    compare_players,
    get_player_vs_player,
)

from .team_tools import (
    search_teams,
    get_team_info,
    get_team_roster,
    get_team_stats,
    get_team_game_log,
    get_team_leaders,
    get_team_lineups,
    get_team_vs_player,
)

from .live_tools import (
    get_scoreboard,
    get_live_box_score,
    get_live_play_by_play,
    get_game_odds,
)

from .league_tools import (
    get_league_standings,
    get_league_leaders,
    get_league_schedule,
    get_playoff_picture,
    get_player_stats_leaders,
    get_franchise_history,
)

from .game_tools import (
    find_games,
    get_game_summary,
    get_traditional_box_score,
    get_advanced_box_score,
    get_play_by_play,
)

from .analytics_tools import (
    get_hustle_stats,
    get_player_tracking_stats,
    get_matchup_stats,
    get_shot_zones,
    get_clutch_stats,
)

__all__ = [
    # Player tools
    "search_players",
    "get_player_info",
    "get_player_career_stats",
    "get_player_game_log",
    "get_player_awards",
    "get_player_shot_chart",
    "compare_players",
    "get_player_vs_player",
    # Team tools
    "search_teams",
    "get_team_info",
    "get_team_roster",
    "get_team_stats",
    "get_team_game_log",
    "get_team_leaders",
    "get_team_lineups",
    "get_team_vs_player",
    # Live tools
    "get_scoreboard",
    "get_live_box_score",
    "get_live_play_by_play",
    "get_game_odds",
    # League tools
    "get_league_standings",
    "get_league_leaders",
    "get_league_schedule",
    "get_playoff_picture",
    "get_player_stats_leaders",
    "get_franchise_history",
    # Game tools
    "find_games",
    "get_game_summary",
    "get_traditional_box_score",
    "get_advanced_box_score",
    "get_play_by_play",
    # Analytics tools
    "get_hustle_stats",
    "get_player_tracking_stats",
    "get_matchup_stats",
    "get_shot_zones",
    "get_clutch_stats",
]