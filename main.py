from multiprocessing import Value

import chess
from rich.console import Console

console = Console()

def main():
    board = chess.Board()
    console.print("CHESSTICS - TYPE A MOVE or QUIT")

    while not board.is_game_over():
        turn = "White" if board.turn == chess.WHITE else "Black"
        raw = console.input(f"[bold]{board.fullmove_number}. {turn}[/bold] > ").strip()

        if raw.lower() in {"quit", "exit", "q"}:
            break
        try:
            move = board.parse_san(raw)
        except ValueError:
            console.print("[red]Invalid or illegal move. [/red]")
            continue

        board.push(move)
        if board.is_check():
            console.print("[bold red]Check![/bold red]")

    if board.is_game_over():
        console.print(f"\n[bold green]Game Over: [/bold green] {board.result()}")

if __name__ == "__main__":
    main()
