"""League information tools for the NBA API MCP Server."""

from typing import Any, Dict, Optional

from nba_api.stats.endpoints import (
    leaguestandings,
    leagueleaders,
    leaguedashplayerstats,
    franchisehistory,
    leaguegamefinder,
)

from ..utils.helpers import format_season, get_current_season
from ..utils.formatters import format_response, format_error_response, dataframe_to_dict


def get_league_standings(
    season: Optional[str] = None,
    conference: str = "All"
) -> Dict[str, Any]:
    """
    Get current league standings.
    
    Args:
        season: Season (e.g., '2024-25'). Defaults to current season.
        conference: 'East', 'West', or 'All'
    
    Returns:
        dict: Response with league standings
    """
    try:
        formatted_season = format_season(season)
        
        standings = leaguestandings.LeagueStandings(
            season=formatted_season,
            season_type="Regular Season"
        )
        
        all_standings = dataframe_to_dict(standings.standings.get_data_frame())
        
        # Filter by conference if specified
        if conference.lower() != "all":
            conf_name = "East" if conference.lower() == "east" else "West"
            all_standings = [
                t for t in all_standings 
                if t.get('Conference', '').lower() == conf_name.lower()
            ]
        
        # Sort by conference rank
        all_standings.sort(key=lambda x: (x.get('Conference', ''), x.get('PlayoffRank', 99)))
        
        return format_response(
            data={"standings": all_standings, "team_count": len(all_standings)},
            endpoint="leaguestandings",
            metadata={"season": formatted_season, "conference": conference}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="STANDINGS_ERROR",
            details={"season": season, "conference": conference}
        )


def get_league_leaders(
    stat_category: str = "PTS",
    season: Optional[str] = None,
    season_type: str = "Regular Season",
    per_mode: str = "PerGame"
) -> Dict[str, Any]:
    """
    Get league statistical leaders.
    
    Args:
        stat_category: Statistical category (PTS, REB, AST, STL, BLK, FG_PCT, FT_PCT, FG3_PCT)
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
        per_mode: 'PerGame', 'Totals', or 'Per48'
    
    Returns:
        dict: Response with league leaders
    """
    try:
        formatted_season = format_season(season)
        
        leaders = leagueleaders.LeagueLeaders(
            season=formatted_season,
            season_type_all_star=season_type,
            stat_category_abbreviation=stat_category,
            per_mode48=per_mode
        )
        
        leaders_data = dataframe_to_dict(leaders.league_leaders.get_data_frame())
        
        return format_response(
            data={
                "leaders": leaders_data,
                "player_count": len(leaders_data),
                "stat_category": stat_category
            },
            endpoint="leagueleaders",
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
            error_code="LEAGUE_LEADERS_ERROR",
            details={"stat_category": stat_category, "season": season}
        )


def get_league_schedule(season: Optional[str] = None) -> Dict[str, Any]:
    """
    Get league schedule by finding all games for the season.
    
    Note: This uses LeagueGameFinder as ScheduleLeagueV2 may not be available.
    
    Args:
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with league schedule
    """
    try:
        formatted_season = format_season(season)
        
        # Use LeagueGameFinder to get all games
        finder = leaguegamefinder.LeagueGameFinder(
            season_nullable=formatted_season,
            season_type_nullable="Regular Season"
        )
        
        games = dataframe_to_dict(finder.league_game_finder_results.get_data_frame())
        
        # Group games by date
        games_by_date = {}
        for game in games:
            game_date = game.get('GAME_DATE', 'Unknown')
            if game_date not in games_by_date:
                games_by_date[game_date] = []
            games_by_date[game_date].append({
                "game_id": game.get('GAME_ID'),
                "matchup": game.get('MATCHUP'),
                "team_id": game.get('TEAM_ID'),
                "team_name": game.get('TEAM_NAME'),  
                "team_abbreviation": game.get('TEAM_ABBREVIATION'),
                "pts": game.get('PTS'),
                "wl": game.get('WL'),
            })
        
        # Sort dates
        sorted_dates = sorted(games_by_date.keys(), reverse=True)
        formatted_dates = [
            {"game_date": date, "games": games_by_date[date], "game_count": len(games_by_date[date])}
            for date in sorted_dates
        ]
        
        return format_response(
            data={
                "season": formatted_season,
                "dates": formatted_dates[:100],  # Limit to most recent 100 dates
                "total_dates": len(formatted_dates)
            },
            endpoint="leaguegamefinder",
            metadata={"season": formatted_season}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="LEAGUE_SCHEDULE_ERROR",
            details={"season": season}
        )


def get_playoff_picture(season: Optional[str] = None) -> Dict[str, Any]:
    """
    Get playoff standings and picture using league standings.
    
    Args:
        season: Season (e.g., '2024-25'). Defaults to current season.
    
    Returns:
        dict: Response with playoff picture
    """
    try:
        formatted_season = format_season(season)
        
        # Use league standings to construct playoff picture
        standings = leaguestandings.LeagueStandings(
            season=formatted_season,
            season_type="Regular Season"
        )
        
        all_standings = dataframe_to_dict(standings.standings.get_data_frame())
        
        # Separate by conference
        east_standings = [t for t in all_standings if t.get('Conference', '').lower() == 'east']
        west_standings = [t for t in all_standings if t.get('Conference', '').lower() == 'west']
        
        # Sort by playoff rank
        east_standings.sort(key=lambda x: x.get('PlayoffRank', 99))
        west_standings.sort(key=lambda x: x.get('PlayoffRank', 99))
        
        # Top 10 teams are playoff picture (6 guaranteed + 4 play-in)
        east_playoff = east_standings[:10] if len(east_standings) >= 10 else east_standings
        west_playoff = west_standings[:10] if len(west_standings) >= 10 else west_standings
        
        return format_response(
            data={
                "east_playoff_picture": east_playoff,
                "west_playoff_picture": west_playoff,
                "east_standings": east_standings,
                "west_standings": west_standings
            },
            endpoint="leaguestandings",
            metadata={"season": formatted_season}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAYOFF_PICTURE_ERROR",
            details={"season": season}
        )


def get_player_stats_leaders(
    season: Optional[str] = None,
    season_type: str = "Regular Season",
    per_mode: str = "PerGame"
) -> Dict[str, Any]:
    """
    Get league-wide player statistics.
    
    Args:
        season: Season (e.g., '2024-25'). Defaults to current season.
        season_type: 'Regular Season' or 'Playoffs'
        per_mode: 'PerGame', 'Totals', 'Per48', or 'Per36'
    
    Returns:
        dict: Response with all player statistics
    """
    try:
        formatted_season = format_season(season)
        
        stats = leaguedashplayerstats.LeagueDashPlayerStats(
            season=formatted_season,
            season_type_all_star=season_type,
            per_mode_detailed=per_mode
        )
        
        players_data = dataframe_to_dict(stats.league_dash_player_stats.get_data_frame())
        
        return format_response(
            data={
                "players": players_data,
                "player_count": len(players_data)
            },
            endpoint="leaguedashplayerstats",
            metadata={
                "season": formatted_season,
                "season_type": season_type,
                "per_mode": per_mode
            }
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="PLAYER_STATS_ERROR",
            details={"season": season}
        )


def get_franchise_history() -> Dict[str, Any]:
    """
    Get franchise historical information.
    
    Returns:
        dict: Response with all franchise history
    """
    try:
        history = franchisehistory.FranchiseHistory()
        
        active_franchises = dataframe_to_dict(
            history.franchise_history.get_data_frame()
        )
        defunct_franchises = dataframe_to_dict(
            history.defunct_teams.get_data_frame()
        )
        
        return format_response(
            data={
                "active_franchises": active_franchises,
                "defunct_franchises": defunct_franchises,
                "active_count": len(active_franchises),
                "defunct_count": len(defunct_franchises)
            },
            endpoint="franchisehistory"
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="FRANCHISE_HISTORY_ERROR"
        )