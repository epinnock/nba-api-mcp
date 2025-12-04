"""Advanced analytics tools for the NBA API MCP Server."""

from typing import Any, Dict, Optional

from nba_api.stats.endpoints import (
    leaguehustlestatsplayer,
    leaguehustlestatsteam,
    leaguedashptstats,
    leaguedashptdefend,
    leaguedashplayershotlocations,
    leaguedashteamshotlocations,
    leaguedashplayerclutch,
    leaguedashteamclutch,
)

from ..utils.helpers import format_season, get_current_season
from ..utils.formatters import format_response, format_error_response, dataframe_to_dict


def get_hustle_stats(
    player_or_team: str = "player",
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get hustle statistics (deflections, charges, loose balls, etc.).
    
    Args:
        player_or_team: 'player' or 'team'
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with hustle statistics
    """
    try:
        formatted_season = format_season(season)
        
        if player_or_team.lower() == "team":
            hustle = leaguehustlestatsteam.LeagueHustleStatsTeam(
                season=formatted_season
            )
            hustle_data = dataframe_to_dict(hustle.league_hustle_stats_team.get_data_frame())
            entity_type = "teams"
        else:
            hustle = leaguehustlestatsplayer.LeagueHustleStatsPlayer(
                season=formatted_season
            )
            hustle_data = dataframe_to_dict(hustle.league_hustle_stats_player.get_data_frame())
            entity_type = "players"
        
        return format_response(
            data={
                entity_type: hustle_data,
                "count": len(hustle_data)
            },
            endpoint=f"leaguehustlestats{player_or_team.lower()}",
            metadata={"season": formatted_season, "type": player_or_team}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="HUSTLE_STATS_ERROR",
            details={"player_or_team": player_or_team, "season": season}
        )


def get_player_tracking_stats(
    stat_category: str,
    season: Optional[str] = None,
    season_type: str = "Regular Season",
    per_mode: str = "PerGame"
) -> Dict[str, Any]:
    """
    Get player tracking statistics.
    
    Args:
        stat_category: Category of tracking stats:
            'SpeedDistance' - Speed and distance covered
            'Possessions' - Touches, time of possession
            'CatchShoot' - Catch and shoot stats
            'PullUpShot' - Pull up shooting stats
            'Defense' - Defensive stats
            'Drives' - Drive statistics
            'Passing' - Passing statistics
            'ElbowTouch' - Elbow touch stats
            'PostTouch' - Post touch stats
            'PaintTouch' - Paint touch stats
            'Efficiency' - Overall efficiency
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
        per_mode: 'PerGame' or 'Totals'
    
    Returns:
        dict: Response with tracking statistics
    """
    try:
        formatted_season = format_season(season)
        
        tracking = leaguedashptstats.LeagueDashPtStats(
            season=formatted_season,
            season_type_all_star=season_type,
            per_mode_simple=per_mode,
            pt_measure_type=stat_category
        )
        
        tracking_data = dataframe_to_dict(tracking.league_dash_pt_stats.get_data_frame())
        
        return format_response(
            data={
                "players": tracking_data,
                "player_count": len(tracking_data),
                "stat_category": stat_category
            },
            endpoint="leaguedashptstats",
            metadata={
                "season": formatted_season,
                "season_type": season_type,
                "stat_category": stat_category,
                "per_mode": per_mode
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TRACKING_STATS_ERROR",
            details={"stat_category": stat_category, "season": season}
        )


def get_matchup_stats(
    team_id: Optional[int] = None,
    season: Optional[str] = None,
    season_type: str = "Regular Season",
    defense_category: str = "Overall"
) -> Dict[str, Any]:
    """
    Get defensive matchup statistics.
    
    Args:
        team_id: Team ID (optional, returns all if not provided)
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
        defense_category: 'Overall', 'Less Than 6Ft', '6-10 Ft', 'Greater Than 15Ft', '3 Pointers'
    
    Returns:
        dict: Response with defensive matchup data
    """
    try:
        formatted_season = format_season(season)
        
        defense = leaguedashptdefend.LeagueDashPtDefend(
            season=formatted_season,
            season_type_all_star=season_type,
            defense_category=defense_category
        )
        
        defense_data = dataframe_to_dict(defense.league_dash_pt_defend.get_data_frame())
        
        # Filter by team if specified
        if team_id:
            defense_data = [d for d in defense_data if d.get('TEAM_ID') == team_id]
        
        return format_response(
            data={
                "defenders": defense_data,
                "count": len(defense_data),
                "defense_category": defense_category
            },
            endpoint="leaguedashptdefend",
            metadata={
                "team_id": team_id,
                "season": formatted_season,
                "defense_category": defense_category
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="MATCHUP_STATS_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_shot_zones(
    player_or_team: str = "player",
    player_id: Optional[int] = None,
    team_id: Optional[int] = None,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get shooting statistics by court zone.
    
    Args:
        player_or_team: 'player' or 'team'
        player_id: Player ID (for player mode)
        team_id: Team ID (for team mode)
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with shot zone data
    """
    try:
        formatted_season = format_season(season)
        
        if player_or_team.lower() == "team":
            zones = leaguedashteamshotlocations.LeagueDashTeamShotLocations(
                season=formatted_season,
                season_type_all_star="Regular Season"
            )
            zone_data = zones.get_dict()
            # This endpoint has a complex structure
            result_sets = zone_data.get('resultSets', {})
            shot_area_data = result_sets.get('shotAreaTeamDetails', {}) if result_sets else {}
            entity_type = "teams"
        else:
            zones = leaguedashplayershotlocations.LeagueDashPlayerShotLocations(
                season=formatted_season,
                season_type_all_star="Regular Season"
            )
            zone_data = zones.get_dict()
            result_sets = zone_data.get('resultSets', {})
            shot_area_data = result_sets.get('shotAreaPlayerDetails', {}) if result_sets else {}
            entity_type = "players"
        
        # Parse the complex structure
        parsed_data = []
        if isinstance(result_sets, dict) and 'rowSet' in str(result_sets):
            # Try to get data from result sets
            for key, value in result_sets.items():
                if isinstance(value, dict) and 'rowSet' in value:
                    headers = value.get('headers', [])
                    rows = value.get('rowSet', [])
                    for row in rows:
                        parsed_data.append(dict(zip(headers, row)))
        
        return format_response(
            data={
                entity_type: parsed_data if parsed_data else shot_area_data,
                "raw_data": zone_data
            },
            endpoint=f"leaguedash{player_or_team.lower()}shotlocations",
            metadata={
                "season": formatted_season,
                "type": player_or_team,
                "player_id": player_id,
                "team_id": team_id
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="SHOT_ZONES_ERROR",
            details={"player_or_team": player_or_team, "season": season}
        )


def get_clutch_stats(
    player_or_team: str = "player",
    season: Optional[str] = None,
    clutch_time: str = "Last 5 Minutes",
    point_diff: int = 5,
    per_mode: str = "PerGame"
) -> Dict[str, Any]:
    """
    Get clutch time statistics.
    
    Args:
        player_or_team: 'player' or 'team'
        season: Season (e.g., '2024-25'). Defaults to current season.
        clutch_time: Clutch time definition:
            'Last 5 Minutes' - Last 5 min of 4th/OT
            'Last 4 Minutes' - Last 4 min of 4th/OT
            'Last 3 Minutes' - Last 3 min of 4th/OT
            'Last 2 Minutes' - Last 2 min of 4th/OT
            'Last 1 Minute' - Last 1 min of 4th/OT
            'Last 30 Seconds' - Last 30 sec of 4th/OT
            'Last 10 Seconds' - Last 10 sec of 4th/OT
        point_diff: Maximum point differential to qualify as clutch (default: 5)
        per_mode: 'PerGame', 'Totals', 'Per48', 'Per40', 'Per36'
    
    Returns:
        dict: Response with clutch statistics
    """
    try:
        formatted_season = format_season(season)
        
        if player_or_team.lower() == "team":
            clutch = leaguedashteamclutch.LeagueDashTeamClutch(
                season=formatted_season,
                season_type_all_star="Regular Season",
                clutch_time_nullable=clutch_time,
                ahead_behind_nullable="Ahead or Behind",
                point_diff_nullable=point_diff,
                per_mode_detailed=per_mode
            )
            clutch_data = dataframe_to_dict(clutch.league_dash_team_clutch.get_data_frame())
            entity_type = "teams"
        else:
            clutch = leaguedashplayerclutch.LeagueDashPlayerClutch(
                season=formatted_season,
                season_type_all_star="Regular Season",
                clutch_time_nullable=clutch_time,
                ahead_behind_nullable="Ahead or Behind",
                point_diff_nullable=point_diff,
                per_mode_detailed=per_mode
            )
            clutch_data = dataframe_to_dict(clutch.league_dash_player_clutch.get_data_frame())
            entity_type = "players"
        
        return format_response(
            data={
                entity_type: clutch_data,
                "count": len(clutch_data),
                "clutch_definition": {
                    "time": clutch_time,
                    "point_diff": point_diff
                }
            },
            endpoint=f"leaguedash{player_or_team.lower()}clutch",
            metadata={
                "season": formatted_season,
                "type": player_or_team,
                "clutch_time": clutch_time,
                "point_diff": point_diff,
                "per_mode": per_mode
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="CLUTCH_STATS_ERROR",
            details={"player_or_team": player_or_team, "season": season}
        )