"""Live data tools for the NBA API MCP Server."""

from typing import Any, Dict, Optional

from nba_api.live.nba.endpoints import (
    scoreboard,
    boxscore,
    playbyplay,
)

from ..utils.helpers import format_date
from ..utils.formatters import format_response, format_error_response


def get_scoreboard(game_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Get today's games and scores.
    
    Args:
        game_date: Specific date (format: YYYY-MM-DD). Defaults to today.
    
    Returns:
        dict: Response with live scoreboard data
    """
    try:
        # Note: The live scoreboard always returns today's data
        # The game_date parameter is for metadata only
        board = scoreboard.ScoreBoard()
        
        data = board.get_dict()
        
        # Extract key information
        scoreboard_data = data.get('scoreboard', {})
        games = scoreboard_data.get('games', [])
        
        # Format games for easier consumption
        formatted_games = []
        for game in games:
            formatted_game = {
                "game_id": game.get('gameId'),
                "game_code": game.get('gameCode'),
                "game_status": game.get('gameStatus'),
                "game_status_text": game.get('gameStatusText'),
                "period": game.get('period'),
                "game_clock": game.get('gameClock'),
                "game_time_utc": game.get('gameTimeUTC'),
                "home_team": {
                    "team_id": game.get('homeTeam', {}).get('teamId'),
                    "team_name": game.get('homeTeam', {}).get('teamName'),
                    "team_city": game.get('homeTeam', {}).get('teamCity'),
                    "team_tricode": game.get('homeTeam', {}).get('teamTricode'),
                    "wins": game.get('homeTeam', {}).get('wins'),
                    "losses": game.get('homeTeam', {}).get('losses'),
                    "score": game.get('homeTeam', {}).get('score'),
                },
                "away_team": {
                    "team_id": game.get('awayTeam', {}).get('teamId'),
                    "team_name": game.get('awayTeam', {}).get('teamName'),
                    "team_city": game.get('awayTeam', {}).get('teamCity'),
                    "team_tricode": game.get('awayTeam', {}).get('teamTricode'),
                    "wins": game.get('awayTeam', {}).get('wins'),
                    "losses": game.get('awayTeam', {}).get('losses'),
                    "score": game.get('awayTeam', {}).get('score'),
                },
                "game_leaders": game.get('gameLeaders', {}),
            }
            formatted_games.append(formatted_game)
        
        return format_response(
            data={
                "game_date": scoreboard_data.get('gameDate'),
                "games": formatted_games,
                "game_count": len(formatted_games)
            },
            endpoint="live/scoreboard",
            metadata={"requested_date": game_date or "today"}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="SCOREBOARD_ERROR",
            details={"game_date": game_date}
        )


def get_live_box_score(game_id: str) -> Dict[str, Any]:
    """
    Get live box score for a game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with live box score data
    """
    try:
        box = boxscore.BoxScore(game_id=game_id)
        
        data = box.get_dict()
        game_data = data.get('game', {})
        
        # Extract key sections
        home_team = game_data.get('homeTeam', {})
        away_team = game_data.get('awayTeam', {})
        
        # Format player stats
        def format_player_stats(players: list) -> list:
            formatted = []
            for player in players:
                stats = player.get('statistics', {})
                formatted.append({
                    "player_id": player.get('personId'),
                    "name": player.get('name'),
                    "jersey_num": player.get('jerseyNum'),
                    "position": player.get('position'),
                    "starter": player.get('starter') == '1',
                    "minutes": stats.get('minutes'),
                    "points": stats.get('points'),
                    "rebounds": stats.get('reboundsTotal'),
                    "assists": stats.get('assists'),
                    "steals": stats.get('steals'),
                    "blocks": stats.get('blocks'),
                    "turnovers": stats.get('turnovers'),
                    "field_goals_made": stats.get('fieldGoalsMade'),
                    "field_goals_attempted": stats.get('fieldGoalsAttempted'),
                    "field_goal_pct": stats.get('fieldGoalsPercentage'),
                    "three_pointers_made": stats.get('threePointersMade'),
                    "three_pointers_attempted": stats.get('threePointersAttempted'),
                    "three_point_pct": stats.get('threePointersPercentage'),
                    "free_throws_made": stats.get('freeThrowsMade'),
                    "free_throws_attempted": stats.get('freeThrowsAttempted'),
                    "free_throw_pct": stats.get('freeThrowsPercentage'),
                    "plus_minus": stats.get('plusMinusPoints'),
                })
            return formatted
        
        result = {
            "game_id": game_data.get('gameId'),
            "game_status": game_data.get('gameStatus'),
            "game_status_text": game_data.get('gameStatusText'),
            "period": game_data.get('period'),
            "game_clock": game_data.get('gameClock'),
            "home_team": {
                "team_id": home_team.get('teamId'),
                "team_name": home_team.get('teamName'),
                "team_tricode": home_team.get('teamTricode'),
                "score": home_team.get('score'),
                "statistics": home_team.get('statistics', {}),
                "players": format_player_stats(home_team.get('players', [])),
            },
            "away_team": {
                "team_id": away_team.get('teamId'),
                "team_name": away_team.get('teamName'),
                "team_tricode": away_team.get('teamTricode'),
                "score": away_team.get('score'),
                "statistics": away_team.get('statistics', {}),
                "players": format_player_stats(away_team.get('players', [])),
            },
        }
        
        return format_response(
            data=result,
            endpoint="live/boxscore",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="LIVE_BOX_SCORE_ERROR",
            details={"game_id": game_id}
        )


def get_live_play_by_play(game_id: str) -> Dict[str, Any]:
    """
    Get live play-by-play data for a game.
    
    Args:
        game_id: NBA game ID (10-digit string)
    
    Returns:
        dict: Response with play-by-play data
    """
    try:
        pbp = playbyplay.PlayByPlay(game_id=game_id)
        
        data = pbp.get_dict()
        game_data = data.get('game', {})
        actions = game_data.get('actions', [])
        
        # Format plays
        formatted_plays = []
        for action in actions:
            play = {
                "action_number": action.get('actionNumber'),
                "clock": action.get('clock'),
                "period": action.get('period'),
                "team_id": action.get('teamId'),
                "team_tricode": action.get('teamTricode'),
                "person_id": action.get('personId'),
                "player_name": action.get('playerName') or action.get('playerNameI'),
                "action_type": action.get('actionType'),
                "sub_type": action.get('subType'),
                "description": action.get('description'),
                "score_home": action.get('scoreHome'),
                "score_away": action.get('scoreAway'),
                "is_field_goal": action.get('isFieldGoal'),
                "shot_result": action.get('shotResult'),
                "points_total": action.get('pointsTotal'),
            }
            formatted_plays.append(play)
        
        return format_response(
            data={
                "game_id": game_data.get('gameId'),
                "plays": formatted_plays,
                "play_count": len(formatted_plays)
            },
            endpoint="live/playbyplay",
            metadata={"game_id": game_id}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="LIVE_PLAY_BY_PLAY_ERROR",
            details={"game_id": game_id}
        )


def get_game_odds(game_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Get betting odds for games.
    
    Note: This retrieves odds from the scoreboard data.
    
    Args:
        game_date: Specific date (format: YYYY-MM-DD). Defaults to today.
    
    Returns:
        dict: Response with game odds
    """
    try:
        board = scoreboard.ScoreBoard()
        
        data = board.get_dict()
        scoreboard_data = data.get('scoreboard', {})
        games = scoreboard_data.get('games', [])
        
        # Extract odds from each game
        odds_data = []
        for game in games:
            game_odds = {
                "game_id": game.get('gameId'),
                "game_code": game.get('gameCode'),
                "game_status_text": game.get('gameStatusText'),
                "home_team": game.get('homeTeam', {}).get('teamTricode'),
                "away_team": game.get('awayTeam', {}).get('teamTricode'),
                "odds": game.get('pbOdds', {}),
            }
            odds_data.append(game_odds)
        
        return format_response(
            data={
                "game_date": scoreboard_data.get('gameDate'),
                "odds": odds_data,
                "game_count": len(odds_data)
            },
            endpoint="live/odds",
            metadata={"requested_date": game_date or "today"}
        )
    except Exception as e:
        return format_error_response(
            error=e,
            error_code="GAME_ODDS_ERROR",
            details={"game_date": game_date}
        )