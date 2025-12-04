"""Team-related tools for the NBA API MCP Server."""

from typing import Any, Dict, List, Optional

from nba_api.stats.static import teams as static_teams
from nba_api.stats.endpoints import (
    teaminfocommon,
    commonteamroster,
    leaguedashteamstats,
    teamgamelog,
    teamhistoricalleaders,
    teamdashlineups,
    teamvsplayer,
)

from ..utils.helpers import format_season, get_current_season
from ..utils.formatters import format_response, format_error_response, dataframe_to_dict


def search_teams(
    query: Optional[str] = None,
    include_wnba: bool = False
) -> Dict[str, Any]:
    """
    Search for NBA teams.
    
    Args:
        query: Team name/city/abbreviation search term (optional, returns all if not provided)
        include_wnba: Include WNBA teams in search
    
    Returns:
        dict: Response with list of matching teams
    """
    try:
        results = []
        
        if query:
            # Search by various fields
            nba_by_name = static_teams.find_teams_by_full_name(query)
            nba_by_city = static_teams.find_teams_by_city(query)
            nba_by_nickname = static_teams.find_teams_by_nickname(query)
            
            # Combine and deduplicate
            seen_ids = set()
            for team in nba_by_name + nba_by_city + nba_by_nickname:
                if team['id'] not in seen_ids:
                    team['league'] = 'NBA'
                    results.append(team)
                    seen_ids.add(team['id'])
            
            if include_wnba:
                wnba_by_name = static_teams.find_wnba_teams_by_full_name(query)
                wnba_by_city = static_teams.find_wnba_teams_by_city(query)
                wnba_by_nickname = static_teams.find_wnba_teams_by_nickname(query)
                
                for team in wnba_by_name + wnba_by_city + wnba_by_nickname:
                    if team['id'] not in seen_ids:
                        team['league'] = 'WNBA'
                        results.append(team)
                        seen_ids.add(team['id'])
        else:
            # Return all teams
            nba_teams = static_teams.get_teams()
            for team in nba_teams:
                team['league'] = 'NBA'
            results = nba_teams
            
            if include_wnba:
                wnba_teams = static_teams.get_wnba_teams()
                for team in wnba_teams:
                    team['league'] = 'WNBA'
                results.extend(wnba_teams)
        
        return format_response(
            data={"teams": results, "count": len(results)},
            endpoint="search_teams",
            metadata={"query": query, "include_wnba": include_wnba}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="SEARCH_TEAMS_ERROR",
            details={"query": query}
        )


def get_team_info(team_id: int) -> Dict[str, Any]:
    """
    Get detailed team information.
    
    Args:
        team_id: NBA team ID
    
    Returns:
        dict: Response with team information
    """
    try:
        info = teaminfocommon.TeamInfoCommon(team_id=team_id)
        
        team_info = info.team_info_common.get_dict()
        team_season_ranks = info.team_season_ranks.get_dict()
        
        # Convert to list of dicts
        team_info_data = []
        if team_info.get('data'):
            headers = team_info.get('headers', [])
            for row in team_info['data']:
                team_info_data.append(dict(zip(headers, row)))
        
        ranks_data = []
        if team_season_ranks.get('data'):
            headers = team_season_ranks.get('headers', [])
            for row in team_season_ranks['data']:
                ranks_data.append(dict(zip(headers, row)))
        
        return format_response(
            data={
                "team_info": team_info_data[0] if team_info_data else {},
                "season_ranks": ranks_data[0] if ranks_data else {}
            },
            endpoint="teaminfocommon",
            metadata={"team_id": team_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_INFO_ERROR",
            details={"team_id": team_id}
        )


def get_team_roster(
    team_id: int,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get current team roster.
    
    Args:
        team_id: NBA team ID
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with team roster
    """
    try:
        formatted_season = format_season(season)
        
        roster = commonteamroster.CommonTeamRoster(
            team_id=team_id,
            season=formatted_season
        )
        
        players = dataframe_to_dict(roster.common_team_roster.get_data_frame())
        coaches = dataframe_to_dict(roster.coaches.get_data_frame())
        
        return format_response(
            data={
                "players": players,
                "coaches": coaches,
                "player_count": len(players)
            },
            endpoint="commonteamroster",
            metadata={"team_id": team_id, "season": formatted_season}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_ROSTER_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_team_stats(
    team_id: Optional[int] = None,
    season: Optional[str] = None,
    season_type: str = "Regular Season"
) -> Dict[str, Any]:
    """
    Get team statistics.
    
    Args:
        team_id: Specific team ID (optional, returns all teams if not provided)
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
    
    Returns:
        dict: Response with team statistics
    """
    try:
        formatted_season = format_season(season)
        
        stats = leaguedashteamstats.LeagueDashTeamStats(
            season=formatted_season,
            season_type_all_star=season_type
        )
        
        all_teams = dataframe_to_dict(stats.league_dash_team_stats.get_data_frame())
        
        # Filter for specific team if requested
        if team_id:
            all_teams = [t for t in all_teams if t.get('TEAM_ID') == team_id]
        
        return format_response(
            data={"teams": all_teams, "team_count": len(all_teams)},
            endpoint="leaguedashteamstats",
            metadata={
                "team_id": team_id,
                "season": formatted_season,
                "season_type": season_type
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_STATS_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_team_game_log(
    team_id: int,
    season: Optional[str] = None,
    season_type: str = "Regular Season"
) -> Dict[str, Any]:
    """
    Get game-by-game results for a team.
    
    Args:
        team_id: NBA team ID
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
    
    Returns:
        dict: Response with team game log
    """
    try:
        formatted_season = format_season(season)
        
        game_log = teamgamelog.TeamGameLog(
            team_id=team_id,
            season=formatted_season,
            season_type_all_star=season_type
        )
        
        games = dataframe_to_dict(game_log.team_game_log.get_data_frame())
        
        # Calculate record
        wins = sum(1 for g in games if g.get('WL') == 'W')
        losses = sum(1 for g in games if g.get('WL') == 'L')
        
        return format_response(
            data={
                "games": games,
                "game_count": len(games),
                "record": {"wins": wins, "losses": losses}
            },
            endpoint="teamgamelog",
            metadata={
                "team_id": team_id,
                "season": formatted_season,
                "season_type": season_type
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_GAME_LOG_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_team_leaders(
    team_id: int,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get statistical leaders for a team.
    
    Args:
        team_id: NBA team ID
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with team leaders
    """
    try:
        formatted_season = format_season(season)
        
        leaders = teamhistoricalleaders.TeamHistoricalLeaders(
            team_id=team_id,
            season_id=formatted_season
        )
        
        leaders_data = dataframe_to_dict(leaders.team_leaders.get_data_frame())
        
        return format_response(
            data={"leaders": leaders_data},
            endpoint="teamhistoricalleaders",
            metadata={"team_id": team_id, "season": formatted_season}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_LEADERS_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_team_lineups(
    team_id: Optional[int] = None,
    season: Optional[str] = None,
    min_minutes: Optional[int] = None
) -> Dict[str, Any]:
    """
    Get lineup statistics for a team.
    
    Args:
        team_id: Team ID (optional, returns all teams if not provided)
        season: Season (e.g., '2024-25'). Defaults to current season.
        min_minutes: Minimum minutes played for lineup
    
    Returns:
        dict: Response with lineup statistics
    """
    try:
        formatted_season = format_season(season)
        
        lineups = teamdashlineups.TeamDashLineups(
            team_id=team_id if team_id else 0,
            season=formatted_season,
            measure_type_detailed_defense="Base"
        )
        
        lineups_data = dataframe_to_dict(lineups.lineups.get_data_frame())
        
        # Filter by minimum minutes if specified
        if min_minutes:
            lineups_data = [l for l in lineups_data if l.get('MIN', 0) >= min_minutes]
        
        return format_response(
            data={"lineups": lineups_data, "lineup_count": len(lineups_data)},
            endpoint="teamdashlineups",
            metadata={
                "team_id": team_id,
                "season": formatted_season,
                "min_minutes": min_minutes
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_LINEUPS_ERROR",
            details={"team_id": team_id, "season": season}
        )


def get_team_vs_player(
    team_id: int,
    vs_player_id: int,
    season: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get team performance vs a specific player.
    
    Args:
        team_id: Team ID
        vs_player_id: Opponent player ID
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with team vs player stats
    """
    try:
        formatted_season = format_season(season)
        
        vs_stats = teamvsplayer.TeamVsPlayer(
            team_id=team_id,
            vs_player_id=vs_player_id,
            season=formatted_season,
            season_type_all_star="Regular Season"
        )
        
        overall = dataframe_to_dict(vs_stats.overall.get_data_frame())
        vs_player_overall = dataframe_to_dict(vs_stats.vs_player_overall.get_data_frame())
        
        return format_response(
            data={
                "overall": overall,
                "vs_player": vs_player_overall
            },
            endpoint="teamvsplayer",
            metadata={
                "team_id": team_id,
                "vs_player_id": vs_player_id,
                "season": formatted_season
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="TEAM_VS_PLAYER_ERROR",
            details={"team_id": team_id, "vs_player_id": vs_player_id}
        )