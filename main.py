import chess
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from ai import PIECE_VALUES, choose_move
from gamestorage import load_game, record_game_result, save_game

PIECE_MAP = {
    "p": chess.PAWN,
    "pawn": chess.PAWN,
    "n": chess.KNIGHT,
    "knight": chess.KNIGHT,
    "b": chess.BISHOP,
    "bishop": chess.BISHOP,
    "r": chess.ROOK,
    "rook": chess.ROOK,
    "q": chess.QUEEN,
    "queen": chess.QUEEN,
    "k": chess.KING,
    "king": chess.KING,
}

console = Console()

AI_STYLES = {
    "berserker": "Aggressive checks and direct pressure",
    "trickster": "Unusual knight routes and tricky play",
    "grandmaster": "Deeper search and careful tactics",
}


def show_welcome():
    console.print(
        Panel.fit(
            "[bold cyan]CHESSTICS[/bold cyan]\n"
            "A blind chess challenge. Play from memory, read each move, "
            "and use sonar wisely.",
            border_style="cyan",
        )
    )

    table = Table(title="Choose your opponent", show_header=True, header_style="bold")
    table.add_column("Name", style="cyan")
    table.add_column("Playing style")
    for name, description in AI_STYLES.items():
        table.add_row(name, description)
    console.print(table)
    console.print(
        "Enter moves in algebraic notation, such as [cyan]e4[/cyan] or "
        "[cyan]Nf3[/cyan]. Type [bold]help[/bold] during play for commands."
    )


def show_help():
    console.print(
        "\n[bold]Commands[/bold]\n"
        " help              Shows this command list \n"
        " history           Review the moves played so far \n"
        " where <piece>     Locate your remaining pieces\n"
        " legal             List your legal moves\n"
        " scan <square>     Reveal that square and adjacent enemy pieces\n"
        " save              Save the current game\n"
        " load              Resume the saved game\n"
        " quit              Leave the game (save first to resume later)\n"
        "\nYou start with 3 sonar charges. Earn a charge after 5 moves "
        "without checking [bold]history[/bold] or [bold]where[/bold]."
    )

def show_history(board):
    if not board.move_stack:
        console.print("[dim]No moves have been played yet. [/dim]")
        return

    replay_board = chess.Board()
    move_pairs = []

    for move in board.move_stack:
        san = replay_board.san(move)

        if replay_board.turn == chess.WHITE:
            move_pairs.append([replay_board.fullmove_number, san])
        else:
            move_pairs[-1].append(san)

        replay_board.push(move)

    formatted_moves = []
    for move_number, white_move, *black_moves in move_pairs:
        entry = f"{move_number}. {white_move}"
        if black_moves:
            entry += f" {black_moves[0]}"
        formatted_moves.append(entry)

    console.print("[bold]Move history[/bold]")
    console.print(" ".join(formatted_moves))

def show_piece_locations(board, piece_name):
    piece_type = PIECE_MAP.get(piece_name.lower())

    if piece_type is None:
        console.print(
            "[red]Unknown Piece. Use pawn, knight, bishop, rook, queen, or king.[/red]"
        )
        return

    squares = [
        chess.square_name(square)
        for square, piece in board.piece_map().items()
        if piece.piece_type == piece_type and piece.color == board.turn
    ]

    if squares:
        console.print(
            f"Your {piece_name.lower()}(s): {', '.join(sorted(squares))}"
        )
    else:
        console.print(f"You have no {piece_name.lower()}s remaining.")

def show_legal_moves(board):
    moves = sorted(board.san(move) for move in board.legal_moves)

    if not moves:
        console.print("[yellow]There are no legal moves.[/yellow]")
        return

    console.print("[bold]Legal moves[/bold]")
    console.print(", ".join(moves))

def scan_square(board, square_name):
    try:
        square = chess.parse_square(square_name.lower())
    except ValueError:
        console.print("[yellow]Usage: scan <square>, like scan e4[/yellow]")
        return False

    piece = board.piece_at(square)
    if piece is None:
        console.print(f"[cyan]Sonar:[/cyan] {square_name.upper()} is empty.")
    else:
        color_name = "White" if piece.color == chess.WHITE else "Black"
        console.print(
            f"[cyan]Sonar:[/cyan] {square_name.upper()} contains "
            f"{color_name} {chess.piece_name(piece.piece_type)}."
        )

    adjacent_squares = chess.SquareSet(chess.BB_KING_ATTACKS[square])
    enemy_squares = [
        chess.square_name(enemy_square)
        for enemy_square, enemy_piece in board.piece_map().items()
        if enemy_piece.color != board.turn and enemy_square in adjacent_squares
    ]

    if enemy_squares:
        console.print(
            "[red]Enemy pieces on adjacent squares:[/red] "
            + ", ".join(sorted(enemy_squares))
        )
    else:
        console.print("[dim]No enemy pieces occupy adjacent squares.[/dim]")

    return True

def narrate_move(board, move, actor):
    san = board.san(move)
    moving_piece = board.piece_at(move.from_square)
    mover_name = chess.piece_name(moving_piece.piece_type).title()
    destination = chess.square_name(move.to_square)

    if board.is_castling(move):
        side = (
            "kingside"
            if chess.square_file(move.to_square)
            > chess.square_file(move.from_square)
            else "queenside"
        )
        return f"[bold cyan]{actor}: {mover_name} castles {side}! ({san})[/bold cyan]"

    if move.promotion:
        promoted_piece = chess.piece_name(move.promotion)
        return(
            f"[bold yellow]{actor}: Pawn promotes to {promoted_piece} "
            f"on {destination}! ({san})[/bold yellow]"
        )
    if board.is_capture(move):
        if board.is_en_passant(move):
            captured_name = "pawn"
        else:
            captured_piece = board.piece_at(move.to_square)
            captured_name = chess.piece_name(captured_piece.piece_type)

        return (
            f"[bold red]{actor}: {mover_name} strikes down the {captured_name} "
            f"on {destination}! ({san})[/bold red]"
        )
    return f"[bold magenta]{actor} plays {san}[/bold magenta]"


def find_hanging_piece(board):
    """Return a player's undefended non-king piece that can be won now."""
    for square, piece in board.piece_map().items():
        if piece.color == board.turn or piece.piece_type == chess.KING:
            continue

        for capture in list(board.legal_moves):
            if not board.is_capture(capture) or capture.to_square != square:
                continue

            attacker = board.piece_at(capture.from_square)
            if attacker is None:
                continue
            if PIECE_VALUES[piece.piece_type] <= PIECE_VALUES[attacker.piece_type]:
                continue

            board.push(capture)
            try:
                can_recapture = any(
                    board.is_capture(reply) and reply.to_square == square
                    for reply in board.legal_moves
                )
            finally:
                board.pop()

            if not can_recapture:
                return piece

    return None


def narrate_hanging_piece(personality, piece):
    piece_name = chess.piece_name(piece.piece_type)
    commentary = {
        "berserker": f"Your {piece_name} is exposed. I'm charging straight for it!",
        "trickster": f"Did you mean to leave your {piece_name} there? How curious...",
        "grandmaster": f"Your {piece_name} is hanging. A costly tactical oversight.",
    }
    return f"[bold yellow]{commentary[personality]}[/bold yellow]"


def main():
    board = chess.Board()
    scan_charges = 3
    moves_since_memory_check = 0

    show_welcome()
    ai_personality = console.input("[bold]Opponent > [/bold]").strip().lower()

    if ai_personality not in {"berserker", "trickster", "grandmaster"}:
        console.print("[yellow]Unknown choice. Using berserker[/yellow]")
        ai_personality = "berserker"

    console.print(
        f"[green]You chose {ai_personality}:[/green] "
        f"{AI_STYLES[ai_personality]}. You have {scan_charges} sonar charges."
    )

    while not board.is_game_over():

        if board.turn == chess.BLACK:
            ai_move = choose_move(
                board,
                depth=3 if ai_personality == "grandmaster" else 2,
                personality=ai_personality,
            )

            if ai_move is None:
                break

            ai_narration = narrate_move(board, ai_move, "Chesstics")
            board.push(ai_move)
            console.print(ai_narration)

            if board.is_check():
                console.print("[bold red]Check! Chesstics puts your king under pressure.[/bold red]")

            moves_since_memory_check += 1
            if moves_since_memory_check == 5:
                scan_charges += 1
                moves_since_memory_check = 0
                console.print(
                    "[bold green] you earned one sonar charge [/bold green]"
                )

            continue

        turn = "White" if board.turn == chess.WHITE else "Black"
        raw = console.input(f"[bold]{board.fullmove_number}. {turn}[/bold] > ").strip()

        if raw.lower() == "help":
            show_help()
            continue

        if raw.lower() == "history":
            show_history(board)
            moves_since_memory_check = 0
            continue

        if raw.lower() == "where" or raw.lower().startswith("where "):
            parts = raw.split(maxsplit=1)
            if len(parts) == 2:
                show_piece_locations(board, parts[1])
            else:
                console.print("[yellow]Usage: where <piece>[/yellow]")
            moves_since_memory_check = 0
            continue

        if raw.lower() == "legal":
            show_legal_moves(board)
            continue

        if raw.lower() == "scan" or raw.lower().startswith("scan "):
            parts = raw.split(maxsplit=1)

            if len(parts) != 2:
                console.print("[yellow]Usage: scan <square>, like scan e4[/yellow]")
            elif scan_charges <= 0:
                console.print("[red]No sonar charges left this game.[/red]")
            elif scan_square(board, parts[1]):
                scan_charges -= 1
                console.print(f"[dim]Sonar charges remaining: {scan_charges}[/dim]")

            continue

        if raw.lower() == "save":
            try:
                save_game(
                    board,
                    scan_charges,
                    moves_since_memory_check,
                    ai_personality,
                )
            except OSError as error:
                console.print(f"[red]Could not save game: {error}[/red]")
            else:
                console.print(
                    "[green]Game saved. Use 'load' next time to resume this position.[/green]"
                )
            continue

        if raw.lower() == "load":
            try:
                (
                    board,
                    scan_charges,
                    moves_since_memory_check,
                    ai_personality,
                ) = load_game()
            except FileNotFoundError:
                console.print(
                    "[yellow]No saved game found here. Play a move and use 'save' first.[/yellow]"
                )
            except (OSError, ValueError) as error:
                console.print(f"[red]Could not load game: {error}[/red]")
            else:
                console.print(
                    f"[green]Resumed against {ai_personality} "
                    f"({scan_charges} sonar charges remaining).[/green]"
                )
            continue


        if raw.lower() in {"quit", "exit", "q"}:
            console.print(
                "[yellow]Game left. Save before quitting if you want to resume later.[/yellow]"
            )
            break
        try:
            move = board.parse_san(raw)
        except ValueError:
            console.print("[red]Invalid or illegal move. [/red]")
            continue

        player_narration = narrate_move(board, move, "You")
        board.push(move)
        console.print(player_narration)
        if board.is_check():
            console.print("[bold red]Your move puts the king in check![/bold red]")

        hanging_piece = find_hanging_piece(board)
        if hanging_piece is not None:
            console.print(narrate_hanging_piece(ai_personality, hanging_piece))

        moves_since_memory_check += 1

        if moves_since_memory_check == 5:
            scan_charges += 1
            moves_since_memory_check = 0
            console.print(
                f"[bold]Sharp Mind! You earned one sonar charge[/bold]"
            )

    if board.is_game_over():
        result = board.result()
        outcome = board.outcome()
        if outcome is not None and outcome.winner == chess.WHITE:
            reason = outcome.termination.name.lower().replace("_", " ")
            console.print(f"\n[bold green]Victory! You won by {reason}.[/bold green]")
        elif outcome is not None and outcome.winner == chess.BLACK:
            reason = outcome.termination.name.lower().replace("_", " ")
            console.print(f"\n[bold red]Chesstics wins by {reason}.[/bold red]")
        else:
            console.print("\n[bold yellow]Draw. Well played.[/bold yellow]")
        console.print(f"[dim]Official result: {result}[/dim]")
        try:
            stats = record_game_result(result)
        except (OSError, ValueError) as error:
            console.print(f"[red]Could not update game stats: {error}[/red]")
        else:
            console.print(
                "[bold]Record:[/bold] "
                f"{stats['wins']} wins, {stats['losses']} losses, "
                f"{stats['draws']} draws"
            )

if __name__ == "__main__":
    main()
