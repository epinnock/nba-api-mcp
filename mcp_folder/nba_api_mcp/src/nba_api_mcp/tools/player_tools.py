"""Player-related tools for the NBA API MCP Server."""

from typing import Any, Dict, List, Optional

from nba_api.stats.static import players as static_players
from nba_api.stats.endpoints import (
    commonplayerinfo,
    playercareerstats,
    playergamelog,
    playerawards,
    shotchartdetail,
    playercompare,
    playervsplayer,
)

from ..utils.helpers import format_season, get_current_season
from ..utils.formatters import format_response, format_error_response, dataframe_to_dict


def search_players(
    query: str,
    active_only: bool = False,
    include_wnba: bool = False
) -> Dict[str, Any]:
    """
    Search for NBA players by name.
    
    Args:
        query: Player name search term
        active_only: Filter for active players only
        include_wnba: Include WNBA players in search
    
    Returns:
        dict: Response with list of matching players
    """
    try:
        # Search NBA players
        nba_matches = static_players.find_players_by_full_name(query)
        
        # Filter for active if requested
        if active_only:
            nba_matches = [p for p in nba_matches if p.get('is_active', False)]
        
        results = nba_matches
        
        # Include WNBA players if requested
        if include_wnba:
            wnba_matches = static_players.find_wnba_players_by_full_name(query)
            if active_only:
                wnba_matches = [p for p in wnba_matches if p.get('is_active', False)]
            # Mark WNBA players
            for p in wnba_matches:
                p['league'] = 'WNBA'
            for p in nba_matches:
                p['league'] = 'NBA'
            results = nba_matches + wnba_matches
        
        return format_response(
            data={"players": results, "count": len(results)},
            endpoint="search_players",
            metadata={"query": query, "active_only": active_only}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="SEARCH_PLAYERS_ERROR",
            details={"query": query}
        )


def get_player_info(player_id: int) -> Dict[str, Any]:
    """
    Get detailed information about a specific player.
    
    Args:
        player_id: NBA player ID
    
    Returns:
        dict: Response with player information
    """
    try:
        info = commonplayerinfo.CommonPlayerInfo(player_id=player_id)
        
        # Get the common player info
        common_info = info.common_player_info.get_dict()
        player_headline_stats = info.player_headline_stats.get_dict()
        
        # Convert to list of dicts
        common_info_data = []
        if common_info.get('data'):
            headers = common_info.get('headers', [])
            for row in common_info['data']:
                common_info_data.append(dict(zip(headers, row)))
        
        headline_data = []
        if player_headline_stats.get('data'):
            headers = player_headline_stats.get('headers', [])
            for row in player_headline_stats['data']:
                headline_data.append(dict(zip(headers, row)))
        
        return format_response(
            data={
                "player_info": common_info_data[0] if common_info_data else {},
                "headline_stats": headline_data[0] if headline_data else {}
            },
            endpoint="commonplayerinfo",
            metadata={"player_id": player_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAYER_INFO_ERROR",
            details={"player_id": player_id}
        )


def get_player_career_stats(
    player_id: int,
    per_mode: str = "PerGame"
) -> Dict[str, Any]:
    """
    Get career statistics for a player.
    
    Args:
        player_id: NBA player ID
        per_mode: Per game, totals, or per 36 min ('PerGame', 'Totals', 'Per36')
    
    Returns:
        dict: Response with career statistics
    """
    try:
        career = playercareerstats.PlayerCareerStats(
            player_id=player_id,
            per_mode36=per_mode
        )
        
        # Get various stat categories
        data = {
            "season_totals_regular_season": dataframe_to_dict(
                career.season_totals_regular_season.get_data_frame()
            ),
            "career_totals_regular_season": dataframe_to_dict(
                career.career_totals_regular_season.get_data_frame()
            ),
            "season_totals_post_season": dataframe_to_dict(
                career.season_totals_post_season.get_data_frame()
            ),
            "career_totals_post_season": dataframe_to_dict(
                career.career_totals_post_season.get_data_frame()
            ),
        }
        
        return format_response(
            data=data,
            endpoint="playercareerstats",
            metadata={"player_id": player_id, "per_mode": per_mode}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="CAREER_STATS_ERROR",
            details={"player_id": player_id, "per_mode": per_mode}
        )


def get_player_game_log(
    player_id: int,
    season: Optional[str] = None,
    season_type: str = "Regular Season"
) -> Dict[str, Any]:
    """
    Get game-by-game statistics for a player.
    
    Args:
        player_id: NBA player ID
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
    
    Returns:
        dict: Response with game log
    """
    try:
        formatted_season = format_season(season)
        
        game_log = playergamelog.PlayerGameLog(
            player_id=player_id,
            season=formatted_season,
            season_type_all_star=season_type
        )
        
        games = dataframe_to_dict(game_log.player_game_log.get_data_frame())
        
        return format_response(
            data={"games": games, "game_count": len(games)},
            endpoint="playergamelog",
            metadata={
                "player_id": player_id,
                "season": formatted_season,
                "season_type": season_type
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="GAME_LOG_ERROR",
            details={"player_id": player_id, "season": season}
        )


def get_player_awards(player_id: int) -> Dict[str, Any]:
    """
    Get awards and achievements for a player.
    
    Args:
        player_id: NBA player ID
    
    Returns:
        dict: Response with player awards
    """
    try:
        awards = playerawards.PlayerAwards(player_id=player_id)
        
        awards_data = dataframe_to_dict(awards.player_awards.get_data_frame())
        
        return format_response(
            data={"awards": awards_data, "award_count": len(awards_data)},
            endpoint="playerawards",
            metadata={"player_id": player_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAYER_AWARDS_ERROR",
            details={"player_id": player_id}
        )


def get_player_shot_chart(
    player_id: int,
    season: Optional[str] = None,
    season_type: str = "Regular Season"
) -> Dict[str, Any]:
    """
    Get shot chart data for a player.
    
    Args:
        player_id: NBA player ID
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
    
    Returns:
        dict: Response with shot chart data
    """
    try:
        formatted_season = format_season(season)
        
        shot_chart = shotchartdetail.ShotChartDetail(
            player_id=player_id,
            team_id=0,  # 0 for all teams
            season_nullable=formatted_season,
            season_type_all_star=season_type,
            context_measure_simple="FGA"
        )
        
        shots = dataframe_to_dict(shot_chart.shot_chart_detail.get_data_frame())
        league_averages = dataframe_to_dict(shot_chart.league_averages.get_data_frame())
        
        # Calculate some summary stats
        total_shots = len(shots)
        made_shots = sum(1 for s in shots if s.get('SHOT_MADE_FLAG') == 1)
        fg_pct = round(made_shots / total_shots * 100, 1) if total_shots > 0 else 0
        
        return format_response(
            data={
                "shots": shots,
                "league_averages": league_averages,
                "summary": {
                    "total_shots": total_shots,
                    "made_shots": made_shots,
                    "missed_shots": total_shots - made_shots,
                    "fg_pct": fg_pct
                }
            },
            endpoint="shotchartdetail",
            metadata={
                "player_id": player_id,
                "season": formatted_season,
                "season_type": season_type
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="SHOT_CHART_ERROR",
            details={"player_id": player_id, "season": season}
        )


def compare_players(
    player_id_1: int,
    player_id_2: int,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Compare statistics between two players.
    
    Args:
        player_id_1: First player ID
        player_id_2: Second player ID
        season: Season to compare (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with comparison data
    """
    try:
        formatted_season = format_season(season)
        
        comparison = playercompare.PlayerCompare(
            player_id_list=f"{player_id_1},{player_id_2}",
            vs_player_id_list=f"{player_id_1},{player_id_2}",
            season=formatted_season,
            season_type="Regular Season"
        )
        
        individual = dataframe_to_dict(comparison.individual.get_data_frame())
        overall = dataframe_to_dict(comparison.overall_compare.get_data_frame())
        
        return format_response(
            data={
                "individual_stats": individual,
                "overall_comparison": overall
            },
            endpoint="playercompare",
            metadata={
                "player_id_1": player_id_1,
                "player_id_2": player_id_2,
                "season": formatted_season
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="COMPARE_PLAYERS_ERROR",
            details={"player_id_1": player_id_1, "player_id_2": player_id_2}
        )


def get_player_vs_player(
    player_id: int,
    vs_player_id: int,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get head-to-head matchup statistics between two players.
    
    Args:
        player_id: Player ID
        vs_player_id: Opponent player ID
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with head-to-head data
    """
    try:
        formatted_season = format_season(season)
        
        vs_stats = playervsplayer.PlayerVsPlayer(
            player_id=player_id,
            vs_player_id=vs_player_id,
            season=formatted_season,
            season_type_playoffs="Regular Season"
        )
        
        overall = dataframe_to_dict(vs_stats.overall.get_data_frame())
        on_off_court = dataframe_to_dict(vs_stats.on_off_court.get_data_frame())
        shot_distance_overall = dataframe_to_dict(vs_stats.shot_distance_overall.get_data_frame())
        
        return format_response(
            data={
                "overall": overall,
                "on_off_court": on_off_court,
                "shot_distance": shot_distance_overall
            },
            endpoint="playervsplayer",
            metadata={
                "player_id": player_id,
                "vs_player_id": vs_player_id,
                "season": formatted_season
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAYER_VS_PLAYER_ERROR",
            details={"player_id": player_id, "vs_player_id": vs_player_id}
        )