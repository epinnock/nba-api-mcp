"""Resource modules for the NBA API MCP Server."""

from .static import (
    get_all_players_resource,
    get_active_players_resource,
    get_all_teams_resource,
)

__all__ = [
    "get_all_players_resource",
    "get_active_players_resource",
    "get_all_teams_resource",
]