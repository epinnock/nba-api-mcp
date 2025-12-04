"""Static resources for the NBA API MCP Server."""

import json
from typing import Any, Dict, List

from nba_api.stats.static import players as static_players
from nba_api.stats.static import teams as static_teams


def get_all_players_resource() -> str:
    """
    Get all NBA players as a JSON resource.
    
    Returns:
        str: JSON string of all players
    """
    players = static_players.get_players()
    return json.dumps({
        "players": players,
        "count": len(players),
        "description": "Complete list of all NBA players (current and historical)"
    }, indent=2)


def get_active_players_resource() -> str:
    """
    Get all active NBA players as a JSON resource.
    
    Returns:
        str: JSON string of active players
    """
    players = static_players.get_active_players()
    return json.dumps({
        "players": players,
        "count": len(players),
        "description": "List of all currently active NBA players"
    }, indent=2)


def get_all_teams_resource() -> str:
    """
    Get all NBA teams as a JSON resource.
    
    Returns:
        str: JSON string of all teams
    """
    teams = static_teams.get_teams()
    return json.dumps({
        "teams": teams,
        "count": len(teams),
        "description": "Complete list of all NBA teams"
    }, indent=2)


def get_player_by_id_resource(player_id: int) -> str:
    """
    Get a specific player's basic info as a resource.
    
    Args:
        player_id: NBA player ID
    
    Returns:
        str: JSON string of player info
    """
    player = static_players.find_player_by_id(player_id)
    if player:
        return json.dumps({
            "player": player,
            "found": True
        }, indent=2)
    return json.dumps({
        "player": None,
        "found": False,
        "error": f"Player with ID {player_id} not found"
    }, indent=2)


def get_team_by_id_resource(team_id: int) -> str:
    """
    Get a specific team's basic info as a resource.
    
    Args:
        team_id: NBA team ID
    
    Returns:
        str: JSON string of team info
    """
    team = static_teams.find_team_name_by_id(team_id)
    if team:
        return json.dumps({
            "team": team,
            "found": True
        }, indent=2)
    return json.dumps({
        "team": None,
        "found": False,
        "error": f"Team with ID {team_id} not found"
    }, indent=2)


def get_team_by_abbreviation_resource(abbreviation: str) -> str:
    """
    Get a specific team's info by abbreviation.
    
    Args:
        abbreviation: Team abbreviation (e.g., 'LAL', 'BOS')
    
    Returns:
        str: JSON string of team info
    """
    team = static_teams.find_team_by_abbreviation(abbreviation.upper())
    if team:
        return json.dumps({
            "team": team,
            "found": True
        }, indent=2)
    return json.dumps({
        "team": None,
        "found": False,
        "error": f"Team with abbreviation '{abbreviation}' not found"
    }, indent=2)