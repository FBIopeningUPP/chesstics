import json
import chess
import gamestorage
import pytest
from ai import choose_move
from main import scan_square

def test_load_stats_starts_at_zero_when_no_stats_file_exists(tmp_path, monkeypatch):
    monkeypatch.setattr(gamestorage, "STATS_PATH", tmp_path / "stats.json")

    assert gamestorage.load_stats() == {
        "wins": 0,
        "losses": 0,
        "draws": 0,
    }

def test_record_game_result_updates_and_persists_stats(tmp_path, monkeypatch):
    stats_path = tmp_path / "stats.json"
    monkeypatch.setattr(gamestorage, "STATS_PATH", stats_path)

    gamestorage.record_game_result("1-0")
    gamestorage.record_game_result("0-1")
    gamestorage.record_game_result("1/2-1/2")

    assert gamestorage.load_stats() == {
        "wins": 1,
        "losses": 1,
        "draws": 1,
    }

def test_save_and_load_restore_game_state(tmp_path, monkeypatch):
    save_path = tmp_path / "savegame.json"
    monkeypatch.setattr(gamestorage, "SAVE_PATH", save_path)

    original_board = chess.Board()
    for san in ("e4", "e5", "Nf3"):
        original_board.push_san(san)

    gamestorage.save_game(
        original_board,
        scan_charges=2,
        moves_since_memory_check=3,
        personality="trickster",
    )

    loaded_board, charges, streak, personality = gamestorage.load_game()

    assert loaded_board.fen() == original_board.fen()
    assert loaded_board.move_stack == original_board.move_stack
    assert charges == 2
    assert streak == 3
    assert personality == "trickster"

@pytest.mark.parametrize(
    "personality",
    ["berserker", "trickster", "grandmaster"],
)
def test_ai_returns_a_legal_move(personality):
    board = chess.Board()
    move = choose_move(board, depth=1, personality=personality)
    assert move in board.legal_moves

def test_scan_reports_piece_on_square(capsys):
    board = chess.Board()
    assert scan_square(board, "e2") is True
    assert "White pawn" in capsys.readouterr().out

def test_scan_rejects_invalid_square_without_using_charge(capsys):
    board = chess.Board()
    assert scan_square(board, "z9") is False
    assert "Usage: scan" in capsys.readouterr().out

def test_ai_finds_mate_in_one():
    board = chess.Board("7k/8/5KQ1/8/8/8/8/8 w - - 0 1")

    move = choose_move(board, depth=1, personality="grandmaster")

    assert move is not None
    board.push(move)
    assert board.is_checkmate()

@pytest.mark.parametrize(
    "save_data",
    [
        {"version": 2, "moves": [], "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": [], "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "unknown"},
        {"version": 1, "moves": [], "scan_charges": -1,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": [], "scan_charges": 3,
         "moves_since_memory_check": 5, "personality": "berserker"},
        {"version": 1, "moves": "e2e4", "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": [123], "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": ["not-a-move"], "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": ["e2e5"], "scan_charges": 3,
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": [], "scan_charges": "3",
         "moves_since_memory_check": 0, "personality": "berserker"},
        {"version": 1, "moves": [], "scan_charges": 3,
         "moves_since_memory_check": -1, "personality": "berserker"},
    ],
)

def testloadgamerejects(tmp_path, monkeypatch, save_data):
    save_path = tmp_path / "savegame.json"
    monkeypatch.setattr(gamestorage, "SAVE_PATH", save_path)
    save_path.write_text(json.dumps(save_data), encoding="utf-8")

    with pytest.raises(ValueError):
        gamestorage.load_game()

@pytest.mark.parametrize(
    "stats_data",
    [
        {"wins": -1, "losses": 0, "draws": 0},
        {"wins": "1", "losses": 0, "draws": 0},
        {"wins": 1, "losses": 0},
    ]
)

def testloadrejectinvaliddata(tmp_path, monkeypatch, stats_data):
    stats_path = tmp_path / "stats.json"
    monkeypatch.setattr(gamestorage, "STATS_PATH", stats_path)
    stats_path.write_text(json.dumps(stats_data), encoding="utf-8")

    with pytest.raises(ValueError):
        gamestorage.load_stats()

def testrecorddoesnotchangestats(tmp_path, monkeypatch):
    stats_path = tmp_path / "stats.json"
    monkeypatch.setattr(gamestorage, "STATS_PATH", stats_path)
    gamestorage.record_game_result("1-0")

    with pytest.raises(ValueError):
        gamestorage.record_game_result("unknown")

    assert gamestorage.load_stats() == {
        "wins": 1,
        "losses": 0,
        "draws": 0,
    }
