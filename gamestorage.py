import json
from pathlib import Path

import chess

SAVE_FILE = Path("savegame.json")
STATS_FILE = Path("stats.json")


def save_game(board, sonar_left):
    data = {
        "moves": [m.uci() for m in board.move_stack],
        "sonar_left": sonar_left,
    }
    SAVE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_game():
    try:
        data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
        board = chess.Board()
        for uci in data["moves"]:
            move = chess.Move.from_uci(uci)
            if move not in board.legal_moves:
                raise ValueError("Illegal move in save")
            board.push(move)
        return board, data["sonar_left"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as err:
        raise ValueError("could not load save file") from err

def load_stats():
    if not STATS_FILE.exists():
        return {"wins": 0, "losses": 0, "draws": 0}
    try:
        data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        return {
            "wins": data.get("wins", 0),
            "losses": data.get("losses", 0),
            "draws": data.get("draws", 0),
        }
    except (OSError, json.JSONDecodeError, AttributeError) as err:
        raise ValueError("Could not load stats file") from err

def save_result(result):
    stats = load_stats()
    if result == "1-0":
        stats["wins"] += 1
    elif result == "0-1":
        stats["losses"] += 1
    elif result == "1/2-1/2":
        stats["draws"] += 1
    else:
        raise ValueError("unknown result: " + str(result))

    STATS_FILE.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats
