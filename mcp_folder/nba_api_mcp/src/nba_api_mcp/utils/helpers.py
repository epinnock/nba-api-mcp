"""Helper functions for the NBA API MCP Server."""

from datetime import datetime
from typing import Optional


def get_current_season() -> str:
    """
    Get the current NBA season string (e.g., '2024-25').
    
    NBA seasons span two calendar years, starting in October.
    If we're in Oct-Dec, the season is current_year - (current_year + 1).
    If we're in Jan-Sep, the season is (current_year - 1) - current_year.
    
    Returns:
        str: Season string in format 'YYYY-YY'
    """
    today = datetime.now()
    year = today.year
    month = today.month
    
    if month >= 10:  # October to December - new season has started
        start_year = year
    else:  # January to September - still previous season
        start_year = year - 1
    
    end_year = start_year + 1
    return f"{start_year}-{str(end_year)[-2:]}"


def format_season(season: Optional[str] = None) -> str:
    """
    Format and validate a season string.
    
    Args:
        season: Season string (e.g., '2024-25', '2024', '24-25')
                If None, returns current season.
    
    Returns:
        str: Properly formatted season string 'YYYY-YY'
    
    Raises:
        ValueError: If the season format is invalid
    """
    if season is None:
        return get_current_season()
    
    season = season.strip()
    
    # Handle various formats
    if len(season) == 4 and season.isdigit():
        # Just a year like '2024'
        start_year = int(season)
        end_year = start_year + 1
        return f"{start_year}-{str(end_year)[-2:]}"
    
    if len(season) == 5 and '-' in season:
        # Short format like '24-25'
        parts = season.split('-')
        if len(parts) == 2 and len(parts[0]) == 2 and len(parts[1]) == 2:
            start_year = 2000 + int(parts[0])
            return f"{start_year}-{parts[1]}"
    
    if len(season) == 7 and '-' in season:
        # Standard format like '2024-25'
        parts = season.split('-')
        if len(parts) == 2 and len(parts[0]) == 4 and len(parts[1]) == 2:
            return season
    
    raise ValueError(f"Invalid season format: {season}. Expected format: 'YYYY-YY' (e.g., '2024-25')")


def get_season_year(season: Optional[str] = None) -> int:
    """
    Get the starting year of a season.
    
    Args:
        season: Season string (e.g., '2024-25'). If None, uses current season.
    
    Returns:
        int: The starting year of the season
    """
    formatted = format_season(season)
    return int(formatted.split('-')[0])


def validate_player_id(player_id: int) -> bool:
    """
    Validate that a player ID is in a reasonable range.
    
    Args:
        player_id: NBA player ID
    
    Returns:
        bool: True if valid
    """
    return isinstance(player_id, int) and player_id > 0


def validate_team_id(team_id: int) -> bool:
    """
    Validate that a team ID is in a reasonable range.
    
    NBA team IDs are typically 10-digit numbers starting with 1610612.
    
    Args:
        team_id: NBA team ID
    
    Returns:
        bool: True if valid
    """
    return isinstance(team_id, int) and team_id > 0


def validate_game_id(game_id: str) -> bool:
    """
    Validate that a game ID has the correct format.
    
    NBA game IDs are 10-digit strings starting with '00'.
    
    Args:
        game_id: NBA game ID
    
    Returns:
        bool: True if valid
    """
    return isinstance(game_id, str) and len(game_id) == 10 and game_id.isdigit()


def format_date(date_str: Optional[str] = None) -> str:
    """
    Format a date string for NBA API.
    
    Args:
        date_str: Date string in various formats or None for today
    
    Returns:
        str: Date in YYYY-MM-DD format
    """
    if date_str is None:
        return datetime.now().strftime("%Y-%m-%d")
    
    # Try to parse various formats
    formats = ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"]
    
    for fmt in formats:
        try:
            parsed = datetime.strptime(date_str, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    
    raise ValueError(f"Invalid date format: {date_str}. Expected: YYYY-MM-DD")