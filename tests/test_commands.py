from pathlib import Path
import json
import os
import subprocess
import sys

import chess
import gamestorage
import main as game

def test_help_command_lists_available_commands():
    main_file = Path(__file__).resolve().parents[1] / "main.py"
    result = subprocess.run(
        [sys.executable, str(main_file)],
        input="berserker\nhelp\nq\n",
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    for command in ("history", "where", "legal", "scan", "save", "load", "quit"):
        assert command in result.stdout

def testsaveandloadcommadnsresumegame(tmp_path):
    main_file = Path(__file__).resolve().parents[1] / "main.py"
    env = os.environ.copy()
    env["XDG_DATA_HOME"] = str(tmp_path / "xdg-data")

    saved = subprocess.run(
        [sys.executable, str(main_file)],
        input="berserker\ne4\nsave\nq\n",
        text=True,
        capture_output=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )
    assert saved.returncode == 0, saved.stderr
    assert "Game saved." in saved.stdout

    resumed = subprocess.run(
        [sys.executable, str(main_file)],
        input="grandmaster\nload\nhistory\nq\n",
        text=True,
        capture_output=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )

    assert resumed.returncode == 0, resumed.stderr
    assert "Resumed against berserker" in resumed.stdout
    assert "1. e4" in resumed.stdout


def test_sonar_charges_and_sharp_mind_reward(tmp_path):
    main_file = Path(__file__).resolve().parents[1] / "main.py"

    result = subprocess.run(
        [sys.executable, str(main_file)],
        input=(
            "berserker\n"
            "scan z9\n"
            "scan e2\n"
            "e4\n"
            "e5\n"
            "Nf3\n"
            "Nc6\n"
            "Bb5\n"
            "scan e4\n"
            "scan e4\n"
            "q\n"
        ),
        text=True,
        capture_output=True,
        cwd=tmp_path,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Usage: scan" in result.stdout
    assert "Sonar charges remaining: 2" in result.stdout
    assert "Sharp Mind! You earned one sonar charge" in result.stdout
    assert "No sonar charges left this game." not in result.stdout


def test_completed_game_updates_career_stats(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(gamestorage, "STATS_PATH", tmp_path / "stats.json")

    ai_moves = iter([chess.Move.from_uci("e7e5"), chess.Move.from_uci("d8h4")])
    monkeypatch.setattr(game, "choose_move", lambda *args, **kwargs: next(ai_moves))

    # Replace input with a persistent iterator for opponent choice and two moves.
    user_inputs = iter(["berserker", "f3", "g4"])
    monkeypatch.setattr(game.console, "input", lambda prompt: next(user_inputs))

    game.main()
    output = capsys.readouterr().out

    assert "Chesstics wins by checkmate" in output
    assert "Record:" in output

    stats = json.loads((tmp_path / "stats.json").read_text(encoding="utf-8"))
    assert stats == {
        "wins": 0,
        "losses": 1,
        "draws": 0,
    }
