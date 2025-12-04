"""Response formatting utilities for the NBA API MCP Server."""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Union


def format_response(
    data: Any,
    endpoint: str,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Format a successful API response.
    
    Args:
        data: The response data
        endpoint: The NBA API endpoint name
        metadata: Additional metadata to include
    
    Returns:
        dict: Formatted response with success flag, data, and metadata
    """
    response = {
        "success": True,
        "data": data,
        "metadata": {
            "source": "nba_api",
            "endpoint": endpoint,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    }
    
    if metadata:
        response["metadata"].update(metadata)
    
    return response


def format_error_response(
    error: Union[str, Exception],
    error_code: str = "UNKNOWN_ERROR",
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Format an error response.
    
    Args:
        error: Error message or exception
        error_code: Error code string
        details: Additional error details
    
    Returns:
        dict: Formatted error response
    """
    message = str(error) if isinstance(error, Exception) else error
    
    response = {
        "success": False,
        "error": {
            "message": message,
            "code": error_code,
        }
    }
    
    if details:
        response["error"]["details"] = details
    
    return response


def dataframe_to_dict(df: Any) -> List[Dict[str, Any]]:
    """
    Convert a pandas DataFrame to a list of dictionaries.
    
    Args:
        df: pandas DataFrame
    
    Returns:
        list: List of dictionaries
    """
    try:
        return df.to_dict(orient='records')
    except AttributeError:
        # Not a DataFrame, return as-is
        return df


def format_player_data(player: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format player data for consistent output.
    
    Args:
        player: Raw player data dictionary
    
    Returns:
        dict: Formatted player data
    """
    return {
        "id": player.get("id") or player.get("PLAYER_ID") or player.get("personId"),
        "full_name": player.get("full_name") or player.get("PLAYER_NAME") or player.get("fullName"),
        "first_name": player.get("first_name") or player.get("FIRST_NAME") or player.get("firstName"),
        "last_name": player.get("last_name") or player.get("LAST_NAME") or player.get("lastName"),
        "is_active": player.get("is_active") or player.get("ROSTERSTATUS", 0) == 1,
        "team_id": player.get("TEAM_ID") or player.get("teamId"),
        "team_name": player.get("TEAM_NAME") or player.get("teamName"),
        "jersey_number": player.get("JERSEY") or player.get("jerseyNum"),
        "position": player.get("POSITION") or player.get("position"),
    }


def format_team_data(team: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format team data for consistent output.
    
    Args:
        team: Raw team data dictionary
    
    Returns:
        dict: Formatted team data
    """
    return {
        "id": team.get("id") or team.get("TEAM_ID") or team.get("teamId"),
        "full_name": team.get("full_name") or team.get("TEAM_NAME") or team.get("teamName"),
        "abbreviation": team.get("abbreviation") or team.get("TEAM_ABBREVIATION") or team.get("teamTricode"),
        "nickname": team.get("nickname") or team.get("TEAM_NICKNAME"),
        "city": team.get("city") or team.get("TEAM_CITY") or team.get("teamCity"),
        "state": team.get("state"),
        "year_founded": team.get("year_founded") or team.get("YEARFOUNDED"),
        "conference": team.get("TEAM_CONFERENCE") or team.get("conference"),
        "division": team.get("TEAM_DIVISION") or team.get("division"),
    }


def format_game_data(game: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format game data for consistent output.
    
    Args:
        game: Raw game data dictionary
    
    Returns:
        dict: Formatted game data
    """
    return {
        "game_id": game.get("GAME_ID") or game.get("gameId"),
        "game_date": game.get("GAME_DATE") or game.get("gameDate") or game.get("gameEt"),
        "game_status": game.get("GAME_STATUS_TEXT") or game.get("gameStatusText"),
        "home_team": {
            "id": game.get("HOME_TEAM_ID") or game.get("homeTeam", {}).get("teamId"),
            "name": game.get("HOME_TEAM_NAME") or game.get("homeTeam", {}).get("teamName"),
            "abbreviation": game.get("HOME_TEAM_ABBREVIATION") or game.get("homeTeam", {}).get("teamTricode"),
            "score": game.get("HOME_TEAM_SCORE") or game.get("homeTeam", {}).get("score"),
        },
        "away_team": {
            "id": game.get("VISITOR_TEAM_ID") or game.get("awayTeam", {}).get("teamId"),
            "name": game.get("VISITOR_TEAM_NAME") or game.get("awayTeam", {}).get("teamName"),
            "abbreviation": game.get("VISITOR_TEAM_ABBREVIATION") or game.get("awayTeam", {}).get("teamTricode"),
            "score": game.get("VISITOR_TEAM_SCORE") or game.get("awayTeam", {}).get("score"),
        },
    }


def format_stats_row(row: Dict[str, Any], stat_type: str = "basic") -> Dict[str, Any]:
    """
    Format a statistics row with common transformations.
    
    Args:
        row: Raw statistics row
        stat_type: Type of stats ('basic', 'advanced', 'shooting')
    
    Returns:
        dict: Formatted statistics
    """
    # Clean up None values and format percentages
    formatted = {}
    
    for key, value in row.items():
        # Convert percentage fields
        if key.endswith('_PCT') or key.endswith('PCT'):
            if value is not None:
                formatted[key] = round(float(value) * 100, 1) if isinstance(value, (int, float)) and value <= 1 else value
            else:
                formatted[key] = None
        else:
            formatted[key] = value
    
    return formatted


def truncate_data(data: List[Dict[str, Any]], limit: int = 100) -> List[Dict[str, Any]]:
    """
    Truncate data list to a maximum number of items.
    
    Args:
        data: List of data items
        limit: Maximum number of items to return
    
    Returns:
        list: Truncated list
    """
    if len(data) > limit:
        return data[:limit]
    return data


def json_serialize(obj: Any) -> str:
    """
    Serialize an object to JSON with custom handling.
    
    Args:
        obj: Object to serialize
    
    Returns:
        str: JSON string
    """
    def default_handler(o: Any) -> Any:
        if hasattr(o, 'isoformat'):
            return o.isoformat()
        if hasattr(o, 'to_dict'):
            return o.to_dict()
        if hasattr(o, '__dict__'):
            return o.__dict__
        return str(o)
    
    return json.dumps(obj, default=default_handler, indent=2)