#!/usr/bin/env python3
"""
NBA API MCP Server

A Model Context Protocol (MCP) server that provides comprehensive access to NBA statistics,
live game data, and analytics through the nba_api package.
"""

import asyncio
import json
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    INVALID_PARAMS,
    INTERNAL_ERROR,
)

from .tools.player_tools import (
    search_players,
    get_player_info,
    get_player_career_stats,
    get_player_game_log,
    get_player_awards,
    get_player_shot_chart,
    compare_players,
    get_player_vs_player,
)
from .tools.team_tools import (
    search_teams,
    get_team_info,
    get_team_roster,
    get_team_stats,
    get_team_game_log,
    get_team_leaders,
    get_team_lineups,
    get_team_vs_player,
)
from .tools.live_tools import (
    get_scoreboard,
    get_live_box_score,
    get_live_play_by_play,
    get_game_odds,
)
from .tools.league_tools import (
    get_league_standings,
    get_league_leaders,
    get_league_schedule,
    get_playoff_picture,
    get_player_stats_leaders,
    get_franchise_history,
)
from .tools.game_tools import (
    find_games,
    get_game_summary,
    get_traditional_box_score,
    get_advanced_box_score,
    get_play_by_play,
)
from .tools.analytics_tools import (
    get_hustle_stats,
    get_player_tracking_stats,
    get_matchup_stats,
    get_shot_zones,
    get_clutch_stats,
)
from .resources.static import (
    get_all_players_resource,
    get_active_players_resource,
    get_all_teams_resource,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nba-api-mcp")

# Create the MCP server
app = Server("nba-api-mcp")


# Tool definitions with their schemas
TOOLS = {
    # Player Tools
    "search_players": {
        "description": "Search for NBA players by name. Returns player IDs and basic info.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Player name search term (e.g., 'LeBron', 'James', 'LeBron James')"
                },
                "active_only": {
                    "type": "boolean",
                    "description": "Filter for active players only",
                    "default": False
                },
                "include_wnba": {
                    "type": "boolean", 
                    "description": "Include WNBA players in search",
                    "default": False
                }
            },
            "required": ["query"]
        },
        "handler": search_players
    },
    "get_player_info": {
        "description": "Get detailed information about a specific player including bio, draft info, and headline stats.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "NBA player ID (use search_players to find IDs)"
                }
            },
            "required": ["player_id"]
        },
        "handler": get_player_info
    },
    "get_player_career_stats": {
        "description": "Get career statistics for a player including season totals and career totals.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "NBA player ID"
                },
                "per_mode": {
                    "type": "string",
                    "enum": ["PerGame", "Totals", "Per36"],
                    "description": "Statistical mode",
                    "default": "PerGame"
                }
            },
            "required": ["player_id"]
        },
        "handler": get_player_career_stats
    },
    "get_player_game_log": {
        "description": "Get game-by-game statistics for a player in a specific season.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "NBA player ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "description": "Type of season",
                    "default": "Regular Season"
                }
            },
            "required": ["player_id"]
        },
        "handler": get_player_game_log
    },
    "get_player_awards": {
        "description": "Get awards and achievements for a player (MVP, All-Star, All-NBA, etc.).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "NBA player ID"
                }
            },
            "required": ["player_id"]
        },
        "handler": get_player_awards
    },
    "get_player_shot_chart": {
        "description": "Get shot chart data including shot locations and outcomes for a player.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "NBA player ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                }
            },
            "required": ["player_id"]
        },
        "handler": get_player_shot_chart
    },
    "compare_players": {
        "description": "Compare statistics between two players in a specific season.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id_1": {
                    "type": "integer",
                    "description": "First player ID"
                },
                "player_id_2": {
                    "type": "integer",
                    "description": "Second player ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season to compare (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": ["player_id_1", "player_id_2"]
        },
        "handler": compare_players
    },
    "get_player_vs_player": {
        "description": "Get head-to-head matchup statistics between two players.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "Player ID"
                },
                "vs_player_id": {
                    "type": "integer",
                    "description": "Opponent player ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": ["player_id", "vs_player_id"]
        },
        "handler": get_player_vs_player
    },
    
    # Team Tools
    "search_teams": {
        "description": "Search for NBA teams by name, city, or abbreviation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Team name/city/abbreviation (optional, returns all if not provided)"
                },
                "include_wnba": {
                    "type": "boolean",
                    "description": "Include WNBA teams in search",
                    "default": False
                }
            },
            "required": []
        },
        "handler": search_teams
    },
    "get_team_info": {
        "description": "Get detailed team information including history and season ranks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "NBA team ID (use search_teams to find IDs)"
                }
            },
            "required": ["team_id"]
        },
        "handler": get_team_info
    },
    "get_team_roster": {
        "description": "Get current team roster with player information.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "NBA team ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": ["team_id"]
        },
        "handler": get_team_roster
    },
    "get_team_stats": {
        "description": "Get team statistics and rankings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "Team ID (optional, returns all teams if not provided)"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                }
            },
            "required": []
        },
        "handler": get_team_stats
    },
    "get_team_game_log": {
        "description": "Get game-by-game results for a team.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "NBA team ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                }
            },
            "required": ["team_id"]
        },
        "handler": get_team_game_log
    },
    "get_team_leaders": {
        "description": "Get statistical leaders for a team.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "NBA team ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": ["team_id"]
        },
        "handler": get_team_leaders
    },
    "get_team_lineups": {
        "description": "Get lineup statistics and performance for different player combinations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "Team ID (optional, returns all if not provided)"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "min_minutes": {
                    "type": "integer",
                    "description": "Minimum minutes for lineup to be included"
                }
            },
            "required": []
        },
        "handler": get_team_lineups
    },
    "get_team_vs_player": {
        "description": "Get team performance statistics when facing a specific player.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "Team ID"
                },
                "vs_player_id": {
                    "type": "integer",
                    "description": "Opponent player ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": ["team_id", "vs_player_id"]
        },
        "handler": get_team_vs_player
    },
    
    # Live Data Tools
    "get_scoreboard": {
        "description": "Get today's NBA games and live scores.",
        "inputSchema": {
            "type": "object", 
            "properties": {
                "game_date": {
                    "type": "string",
                    "description": "Date (YYYY-MM-DD format). Note: Live scoreboard typically returns today's data."
                }
            },
            "required": []
        },
        "handler": get_scoreboard
    },
    "get_live_box_score": {
        "description": "Get live box score for a specific game including player and team stats.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string, get from scoreboard)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_live_box_score
    },
    "get_live_play_by_play": {
        "description": "Get live play-by-play data for a game in progress.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_live_play_by_play
    },
    "get_game_odds": {
        "description": "Get betting odds for today's games.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_date": {
                    "type": "string",
                    "description": "Date (YYYY-MM-DD format). Defaults to today."
                }
            },
            "required": []
        },
        "handler": get_game_odds
    },
    
    # League Tools
    "get_league_standings": {
        "description": "Get current NBA standings by conference.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "conference": {
                    "type": "string",
                    "enum": ["All", "East", "West"],
                    "description": "Conference filter",
                    "default": "All"
                }
            },
            "required": []
        },
        "handler": get_league_standings
    },
    "get_league_leaders": {
        "description": "Get league statistical leaders in various categories.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stat_category": {
                    "type": "string",
                    "enum": ["PTS", "REB", "AST", "STL", "BLK", "FG_PCT", "FT_PCT", "FG3_PCT"],
                    "description": "Statistical category",
                    "default": "PTS"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                },
                "per_mode": {
                    "type": "string",
                    "enum": ["PerGame", "Totals", "Per48"],
                    "default": "PerGame"
                }
            },
            "required": []
        },
        "handler": get_league_leaders
    },
    "get_league_schedule": {
        "description": "Get the full NBA season schedule.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": []
        },
        "handler": get_league_schedule
    },
    "get_playoff_picture": {
        "description": "Get current playoff standings and picture for both conferences.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": []
        },
        "handler": get_playoff_picture
    },
    "get_player_stats_leaders": {
        "description": "Get league-wide player statistics sortable by any stat category.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                },
                "per_mode": {
                    "type": "string",
                    "enum": ["PerGame", "Totals", "Per48", "Per36"],
                    "default": "PerGame"
                }
            },
            "required": []
        },
        "handler": get_player_stats_leaders
    },
    "get_franchise_history": {
        "description": "Get historical information about all NBA franchises (active and defunct).",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "required": []
        },
        "handler": get_franchise_history
    },
    
    # Game Tools
    "find_games": {
        "description": "Search for games by player, team, date range, or other criteria.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_id": {
                    "type": "integer",
                    "description": "Filter by player ID"
                },
                "team_id": {
                    "type": "integer",
                    "description": "Filter by team ID"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25')"
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                },
                "date_from": {
                    "type": "string",
                    "description": "Start date (MM/DD/YYYY format)"
                },
                "date_to": {
                    "type": "string",
                    "description": "End date (MM/DD/YYYY format)"
                },
                "vs_team_id": {
                    "type": "integer",
                    "description": "Opponent team ID"
                },
                "outcome": {
                    "type": "string",
                    "enum": ["W", "L"],
                    "description": "Filter by win or loss"
                }
            },
            "required": []
        },
        "handler": find_games
    },
    "get_game_summary": {
        "description": "Get summary information for a specific game including officials, inactive players, and line score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_game_summary
    },
    "get_traditional_box_score": {
        "description": "Get traditional box score statistics (points, rebounds, assists, etc.) for a game.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_traditional_box_score
    },
    "get_advanced_box_score": {
        "description": "Get advanced box score statistics (TS%, ORTG, DRTG, etc.) for a game.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_advanced_box_score
    },
    "get_play_by_play": {
        "description": "Get detailed play-by-play for a completed game.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "game_id": {
                    "type": "string",
                    "description": "NBA game ID (10-digit string)"
                }
            },
            "required": ["game_id"]
        },
        "handler": get_play_by_play
    },
    
    # Analytics Tools
    "get_hustle_stats": {
        "description": "Get hustle statistics (deflections, charges, loose balls, contested shots).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_or_team": {
                    "type": "string",
                    "enum": ["player", "team"],
                    "description": "Get player or team hustle stats",
                    "default": "player"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": []
        },
        "handler": get_hustle_stats
    },
    "get_player_tracking_stats": {
        "description": "Get player tracking statistics (speed, distance, touches, drives, etc.).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stat_category": {
                    "type": "string",
                    "enum": ["SpeedDistance", "Possessions", "CatchShoot", "PullUpShot", "Defense", "Drives", "Passing", "ElbowTouch", "PostTouch", "PaintTouch", "Efficiency"],
                    "description": "Category of tracking stats"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                },
                "per_mode": {
                    "type": "string",
                    "enum": ["PerGame", "Totals"],
                    "default": "PerGame"
                }
            },
            "required": ["stat_category"]
        },
        "handler": get_player_tracking_stats
    },
    "get_matchup_stats": {
        "description": "Get defensive matchup statistics showing how players defend various shot types.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "team_id": {
                    "type": "integer",
                    "description": "Team ID (optional, returns all if not provided)"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "season_type": {
                    "type": "string",
                    "enum": ["Regular Season", "Playoffs"],
                    "default": "Regular Season"
                },
                "defense_category": {
                    "type": "string",
                    "enum": ["Overall", "Less Than 6Ft", "6-10 Ft", "Greater Than 15Ft", "3 Pointers"],
                    "default": "Overall"
                }
            },
            "required": []
        },
        "handler": get_matchup_stats
    },
    "get_shot_zones": {
        "description": "Get shooting statistics broken down by court zone/area.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_or_team": {
                    "type": "string",
                    "enum": ["player", "team"],
                    "description": "Get player or team shot zones",
                    "default": "player"
                },
                "player_id": {
                    "type": "integer",
                    "description": "Player ID (for player mode)"
                },
                "team_id": {
                    "type": "integer",
                    "description": "Team ID (for team mode)"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                }
            },
            "required": []
        },
        "handler": get_shot_zones
    },
    "get_clutch_stats": {
        "description": "Get clutch time statistics (performance in close games).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "player_or_team": {
                    "type": "string",
                    "enum": ["player", "team"],
                    "description": "Get player or team clutch stats",
                    "default": "player"
                },
                "season": {
                    "type": "string",
                    "description": "Season (e.g., '2024-25'). Defaults to current season."
                },
                "clutch_time": {
                    "type": "string",
                    "enum": ["Last 5 Minutes", "Last 4 Minutes", "Last 3 Minutes", "Last 2 Minutes", "Last 1 Minute", "Last 30 Seconds", "Last 10 Seconds"],
                    "description": "Definition of clutch time",
                    "default": "Last 5 Minutes"
                },
                "point_diff": {
                    "type": "integer",
                    "description": "Maximum point differential to qualify as clutch",
                    "default": 5
                },
                "per_mode": {
                    "type": "string",
                    "enum": ["PerGame", "Totals", "Per48", "Per40", "Per36"],
                    "default": "PerGame"
                }
            },
            "required": []
        },
        "handler": get_clutch_stats
    },
}

# Resource definitions
RESOURCES = {
    "nba://players/all": {
        "name": "All NBA Players",
        "description": "Complete list of all NBA players (current and historical)",
        "mimeType": "application/json",
        "handler": get_all_players_resource
    },
    "nba://players/active": {
        "name": "Active NBA Players", 
        "description": "List of all currently active NBA players",
        "mimeType": "application/json",
        "handler": get_active_players_resource
    },
    "nba://teams/all": {
        "name": "All NBA Teams",
        "description": "Complete list of all NBA teams",
        "mimeType": "application/json",
        "handler": get_all_teams_resource
    },
}


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    return [
        Tool(
            name=name,
            description=tool["description"],
            inputSchema=tool["inputSchema"]
        )
        for name, tool in TOOLS.items()
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    if name not in TOOLS:
        raise ValueError(f"Unknown tool: {name}")
    
    tool = TOOLS[name]
    handler = tool["handler"]
    
    try:
        # Call the handler with the arguments
        result = handler(**arguments)
        
        # Convert result to JSON string
        result_str = json.dumps(result, indent=2, default=str)
        
        return [TextContent(type="text", text=result_str)]
    except TypeError as e:
        # Handle missing or invalid arguments
        error_result = {
            "success": False,
            "error": {
                "message": f"Invalid arguments: {str(e)}",
                "code": "INVALID_PARAMS"
            }
        }
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
    except Exception as e:
        # Handle other errors
        error_result = {
            "success": False,
            "error": {
                "message": str(e),
                "code": "INTERNAL_ERROR"
            }
        }
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List all available resources."""
    return [
        Resource(
            uri=uri,
            name=resource["name"],
            description=resource["description"],
            mimeType=resource["mimeType"]
        )
        for uri, resource in RESOURCES.items()
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri not in RESOURCES:
        raise ValueError(f"Unknown resource: {uri}")
    
    resource = RESOURCES[uri]
    handler = resource["handler"]
    
    return handler()


async def main():
    """Main entry point for the MCP server."""
    logger.info("Starting NBA API MCP Server...")
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


def run():
    """Run the server."""
    asyncio.run(main())


if __name__ == "__main__":
    run()