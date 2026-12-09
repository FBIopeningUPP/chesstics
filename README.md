# chesstics

A blindfold chess game in the terminal. You play without seeing the board, keep track of the position in your head, and use a limited sonar scan to check nearby enemy pieces.

![game](image.png)

## How it works

- You play as White, and chesstics plays as Black.
- Type moves in standard chess notation (like `e4`, `Nf3`, `O-O`).
- Use `scan <square>` (for example, `scan e4`) to check if a square is occupied and see how many enemy pieces are adjacent to it. You start with 3 sonar charges and earn +1 every 5 moves.
- Type `help` during a game to see all commands (`pieces`, `moves`, `history`, `stats`, `save`, `load`, `quit`).

## Download and run (Linux)

1. Download the [Linux x86_64 release](https://github.com/FBIopeningUPP/chesstics/releases/latest) from GitHub Releases.
2. Extract the `.tar.gz` archive.
3. Open a terminal in the extracted folder and run:

```sh
./chesstics
```

Saves and stats are stored in `savegame.json` and `stats.json` in the project folder.

## Run from source

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Build the Linux binary

```sh
pip install -r requirements-dev.txt
./build_linux.sh
```

## AI usage

I used AI tools earlier to help scaffold, debug, and package the project, and then i rewrote the codebase (`ai.py`, `gamestorage.py`, `main.py`) and this README myself so the code is simple, readable, and easy to maintain.
