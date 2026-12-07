import json
import os
from pathlib import Path

import chess

DATA_DIR = Path(
    os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")
) / "chesstics"
SAVE_PATH = DATA_DIR / "savegame.json"
STATS_PATH = DATA_DIR / "stats.json"


def save_game(board, scan_charges, moves_since_memory_check, personality):
    save_data = {
        "version": 1,
        "moves": [move.uci() for move in board.move_stack],
        "scan_charges": scan_charges,
        "moves_since_memory_check": moves_since_memory_check,
        "personality": personality,
    }

    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    SAVE_PATH.write_text(
        json.dumps(save_data, indent=2),
        encoding="utf-8",
    )


def load_game():
    data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))

    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Save file has an unsupported format.")

    personality = data.get("personality")
    if personality not in {"berserker", "trickster", "grandmaster"}:
        raise ValueError("Save file has an invalid AI personality.")

    scan_charges = data.get("scan_charges")
    streak = data.get("moves_since_memory_check")
    moves = data.get("moves")

    if type(scan_charges) is not int or scan_charges < 0:
        raise ValueError("Save file has invalid sonar charges.")
    if type(streak) is not int or not 0 <= streak < 5:
        raise ValueError("Save file has an invalid memory streak.")
    if not isinstance(moves, list) or not all(isinstance(move, str) for move in moves):
        raise ValueError("Save file has an invalid move list.")

    board = chess.Board()
    for uci in moves:
        try:
            move = chess.Move.from_uci(uci)
        except ValueError as error:
            raise ValueError(f"Save file contains an invalid move: {uci}") from error
        if move not in board.legal_moves:
            raise ValueError(f"Save file contains an illegal move: {uci}")
        board.push(move)

    return board, scan_charges, streak, personality

def load_stats():
    if not STATS_PATH.exists():
        return {"wins": 0, "losses": 0, "draws": 0}

    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    keys = ("wins", "losses", "draws")

    if not isinstance(stats, dict) or any(
        type(stats.get(key)) is not int or stats[key] < 0
        for key in keys
    ):
        raise ValueError("Stats file has an invalid format.")

    return {key: stats[key] for key in keys}

def record_game_result(result):
    stats = load_stats()

    if result == "1-0":
        stats["wins"] += 1
    elif result == "0-1":
        stats["losses"] += 1
    elif result == "1/2-1/2":
        stats["draws"] += 1
    else:
        raise ValueError(f"Unknown game result: {result}")

    STATS_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATS_PATH.write_text(
        json.dumps(stats, indent=2),
        encoding="utf-8",
    )
    return stats
