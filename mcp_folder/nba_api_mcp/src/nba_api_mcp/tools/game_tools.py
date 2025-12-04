"""Game-specific tools for the NBA API MCP Server."""

from typing import Any, Dict, Optional

from nba_api.stats.endpoints import (
    leaguegamefinder,
    boxscoresummaryv2,
    boxscoretraditionalv2,
    boxscoreadvancedv2,
    playbyplayv2,
)

from ..utils.helpers import format_season, get_current_season
from ..utils.formatters import format_response, format_error_response, dataframe_to_dict


def find_games(
    player_id: Optional[int] = None,
    team_id: Optional[int] = None,
    season: Optional[str] = None,
    season_type: str = "Regular Season",
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    vs_team_id: Optional[int] = None,
    outcome: Optional[str] = None
) -> Dict[str, Any]:
    """
    Search for games by various criteria.
    
    Args:
        player_id: Filter by player ID
        team_id: Filter by team ID
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
        date_from: Start date (MM/DD/YYYY format)
        date_to: End date (MM/DD/YYYY format)
        vs_team_id: Opponent team ID
        outcome: 'W' for wins, 'L' for losses
    
    Returns:
        dict: Response with matching games
    """
    try:
        formatted_season = format_season(season) if season else None
        
        # Build parameters
        params = {
            "season_type_nullable": season_type,
        }
        
        if player_id:
            params["player_id_nullable"] = player_id
        if team_id:
            params["team_id_nullable"] = team_id
        if formatted_season:
            params["season_nullable"] = formatted_season
        if date_from:
            params["date_from_nullable"] = date_from
        if date_to:
            params["date_to_nullable"] = date_to
        if vs_team_id:
            params["vs_team_id_nullable"] = vs_team_id
        if outcome:
            params["outcome_nullable"] = outcome
        
        finder = leaguegamefinder.LeagueGameFinder(**params)
        
        games = dataframe_to_dict(finder.league_game_finder_results.get_data_frame())
        
        # Sort by date (most recent first)
        games.sort(key=lambda x: x.get('GAME_DATE', ''), reverse=True)
        
        return format_response(
            data={"games": games, "game_count": len(games)},
            endpoint="leaguegamefinder",
            metadata={
                "player_id": player_id,
                "team_id": team_id,
                "season": formatted_season,
                "season_type": season_type,
                "date_from": date_from,
                "date_to": date_to
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="FIND_GAMES_ERROR",
            details={"player_id": player_id, "team_id": team_id}
        )


def get_game_summary(game_id: str) -> Dict[str, Any]:
    """
    Get summary information for a game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with game summary
    """
    try:
        summary = boxscoresummaryv2.BoxScoreSummaryV2(game_id=game_id)
        
        # Get various summary data
        game_summary = dataframe_to_dict(summary.game_summary.get_data_frame())
        other_stats = dataframe_to_dict(summary.other_stats.get_data_frame())
        officials = dataframe_to_dict(summary.officials.get_data_frame())
        inactive_players = dataframe_to_dict(summary.inactive_players.get_data_frame())
        game_info = dataframe_to_dict(summary.game_info.get_data_frame())
        line_score = dataframe_to_dict(summary.line_score.get_data_frame())
        last_meeting = dataframe_to_dict(summary.last_meeting.get_data_frame())
        
        return format_response(
            data={
                "game_summary": game_summary[0] if game_summary else {},
                "line_score": line_score,
                "other_stats": other_stats,
                "officials": officials,
                "inactive_players": inactive_players,
                "game_info": game_info[0] if game_info else {},
                "last_meeting": last_meeting[0] if last_meeting else {}
            },
            endpoint="boxscoresummaryv2",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="GAME_SUMMARY_ERROR",
            details={"game_id": game_id}
        )


def get_traditional_box_score(game_id: str) -> Dict[str, Any]:
    """
    Get traditional box score statistics for a game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with traditional box score
    """
    try:
        box = boxscoretraditionalv2.BoxScoreTraditionalV2(game_id=game_id)
        
        player_stats = dataframe_to_dict(box.player_stats.get_data_frame())
        team_stats = dataframe_to_dict(box.team_stats.get_data_frame())
        team_starter_bench_stats = dataframe_to_dict(box.team_starter_bench_stats.get_data_frame())
        
        # Separate by team
        teams = {}
        if team_stats:
            for team in team_stats:
                team_id = team.get('TEAM_ID')
                team_abbr = team.get('TEAM_ABBREVIATION', 'UNKNOWN')
                teams[team_abbr] = {
                    "team_stats": team,
                    "players": [p for p in player_stats if p.get('TEAM_ID') == team_id],
                    "starter_bench": [s for s in team_starter_bench_stats if s.get('TEAM_ID') == team_id]
                }
        
        return format_response(
            data={
                "teams": teams,
                "all_players": player_stats,
                "team_totals": team_stats
            },
            endpoint="boxscoretraditionalv2",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TRADITIONAL_BOX_SCORE_ERROR",
            details={"game_id": game_id}
        )


def get_advanced_box_score(game_id: str) -> Dict[str, Any]:
    """
    Get advanced box score statistics for a game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with advanced box score (TS%, ORTG, DRTG, etc.)
    """
    try:
        box = boxscoreadvancedv2.BoxScoreAdvancedV2(game_id=game_id)
        
        player_stats = dataframe_to_dict(box.player_stats.get_data_frame())
        team_stats = dataframe_to_dict(box.team_stats.get_data_frame())
        
        # Separate by team
        teams = {}
        if team_stats:
            for team in team_stats:
                team_id = team.get('TEAM_ID')
                team_abbr = team.get('TEAM_ABBREVIATION', 'UNKNOWN')
                teams[team_abbr] = {
                    "team_stats": team,
                    "players": [p for p in player_stats if p.get('TEAM_ID') == team_id]
                }
        
        return format_response(
            data={
                "teams": teams,
                "all_players": player_stats,
                "team_totals": team_stats
            },
            endpoint="boxscoreadvancedv2",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="ADVANCED_BOX_SCORE_ERROR",
            details={"game_id": game_id}
        )


def get_play_by_play(game_id: str) -> Dict[str, Any]:
    """
    Get detailed play-by-play for a completed game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with play-by-play data
    """
    try:
        pbp = playbyplayv2.PlayByPlayV2(game_id=game_id)
        
        plays = dataframe_to_dict(pbp.play_by_play.get_data_frame())
        
        # Group plays by period
        plays_by_period = {}
        for play in plays:
            period = play.get('PERIOD', 0)
            if period not in plays_by_period:
                plays_by_period[period] = []
            plays_by_period[period].append(play)
        
        # Calculate summary stats
        total_plays = len(plays)
        scoring_plays = sum(1 for p in plays if p.get('SCOREMARGIN') is not None)
        
        return format_response(
            data={
                "plays": plays,
                "plays_by_period": plays_by_period,
                "total_plays": total_plays,
                "period_count": len(plays_by_period)
            },
            endpoint="playbyplayv2",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAY_BY_PLAY_ERROR",
            details={"game_id": game_id}
        )