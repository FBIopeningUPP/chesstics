import chess

from ai import pick_move
from gamestorage import load_game, load_stats, save_game, save_result

def show_intro():
    print("\n--- chesstics ---")
    print("Blindfold chess. You are White, chesstics is Black.")
    print("Type a move like e4 or Nf3, or type 'help' for commands.\n")

def show_help():
    print("\nCommands:")
    print(" <move>          play a move")
    print(" scan <sq>       check a square and nearby enemy pieces")
    print(" pieces <name>   show where your piece of that type are")
    print(" moves           list all legal moves")
    print(" history         show the move list")
    print(" stats           show your win/loss/draw record")
    print(" save/load       save or load your game")
    print(" quit            exit the game\n")

def show_history(board):
    if not board.move_stack:
        print("no moves played yet")
        return
    temp = chess.Board()
    for i, move in enumerate(board.move_stack):
        san = temp.san(move)
        temp.push(move)
        if i % 2 == 0:
            print(f"{i // 2 + 1}. {san}", end=" ")
        else:
            print(san)
    if len(board.move_stack) % 2 == 1:
        print()

def show_pieces(board, name):
    piece_map = {
        "pawn": chess.PAWN,
        "knight": chess.KNIGHT,
        "bishop": chess.BISHOP,
        "rook": chess.ROOK,
        "queen": chess.QUEEN,
        "king": chess.KING,
    }
    ptype = piece_map.get(name.lower())
    if not ptype:
        print("unknown piece. try: pawn, knight, bishop, rook, queen, king")
        return
    squares = [chess.square_name(sq) for sq in board.pieces(ptype, chess.WHITE)]
    if squares:
        print(f"Your {name.lower()}s: {', '.join(squares)}")
    else:
        print(f"You have no {name.lower()}s left.")

def show_moves(board):
    moves = [board.san(m) for m in board.legal_moves]
    print("Legal moves:", ", ".join(moves))

def scan_square(board, sq_name, sonar_left):
    if sonar_left <= 0:
        print("no sonar charges left")
        return sonar_left
    try:
        sq = chess.parse_square(sq_name.lower())
    except ValueError:
        print("invalid square example scan e4")
        return sonar_left
    piece = board.piece_at(sq)
    if piece:
        side = "White" if piece.color == chess.WHITE else "Black"
        print(f"{sq_name.lower()}: {side} {chess.piece_name(piece.piece_type)}")
    else:
        print(f"{sq_name.lower()}: empty")

    file_idx = chess.square_file(sq)
    rank_idx = chess.square_rank(sq)
    nearby = 0
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf , nr =  file_idx + df, rank_idx + dr
            if 0 <= nf < 8 and 0 <= nr < 8:
                adj = board.piece_at(chess.square(nf, nr))
                if adj and adj.color == chess.BLACK:
                    nearby += 1
    print(f"Enemy pieces nearby: {nearby}")
    return sonar_left - 1

def find_hanging_piece(board):
    for sq, piece in board.piece_map().items():
        if piece.color == chess.WHITE and piece.piece_type != chess.KING:
            if board.is_attacked_by(chess.BLACK, sq) and not board.is_attacked_by(chess.WHITE, sq):
                return chess.piece_name(piece.piece_type)
    return None

def narrate_move(board, move, actor):
    san = board.san(move)
    verb = "play" if actor.lower() == "you" else "plays"
    if board.is_capture(move):
        print(f"{actor} {verb} {san} (capture!)")
    elif board.gives_check(move):
        print(f"{actor} {verb} {san} (check!)")
    else:
        print(f"{actor} {verb} {san}")

def handle_command(cmd, board, sonar_left):
    parts = cmd.strip().split()
    if not parts:
        return board, sonar_left, False
    action = parts[0].lower()

    if action == "help":
        show_help()
    elif action == "history":
        show_history(board)
    elif action == "moves":
        show_moves(board)
    elif action == "pieces":
        if len(parts) <2:
            print("Usage: piece <name> (e.g. pieces knight)")
        else:
            show_pieces(board, parts[1])
    elif action == "scan":
        if len(parts) < 2:
            print("Usage: scan <square> (e.g. scan e4)")
        else:
            sonar_left = scan_square(board, parts[1], sonar_left)
    elif action == "stats":
        try:
            stats = load_stats()
            print(f"Wins: {stats['wins']}, Losses: {stats['losses']}, Draws: {stats['draws']}")
        except (OSError, ValueError) as err:
            print(err)
    elif action == "save":
        try:
            save_game(board, sonar_left)
            print("game saved")
        except (OSError, ValueError) as err:
            print(f"Could not save game: {err}")
    elif action == "load":
        try:
            board, sonar_left = load_game()
            print("game loaded")
        except ValueError as err:
            print(err)
    elif action == "quit":
        return board, sonar_left , True
    else:
        print("unknown command use help")

    return board, sonar_left, False

def player_turn(board, sonar_left, player_moves):
    while True:
        user_input = input(f"[Sonar: {sonar_left}] Your move: ").strip()
        if not user_input:
            continue
        try:
            move = board.parse_san(user_input)
            narrate_move(board, move, "you")
            board.push(move)
            player_moves += 1
            if player_moves % 5 == 0:
                sonar_left += 1
                print("you earned +1 sonar charge")
            return board, sonar_left, player_moves, False
        except ValueError:
            board, sonar_left, should_quit = handle_command(user_input, board, sonar_left)
            if should_quit:
                return board, sonar_left, player_moves, True

def ai_turn(board):
    move = pick_move(board, depth=2)
    narrate_move(board, move, "chesstics")
    board.push(move)

    hanging = find_hanging_piece(board)
    if hanging:
        print(f"Heads up: your {hanging} is undefended.")

def main():
    show_intro()
    board = chess.Board()
    sonar_left = 3
    player_moves = 0

    while not board.is_game_over():
        if board.turn == chess.WHITE:
            board, sonar_left, player_moves, should_quit = player_turn(board, sonar_left, player_moves)
            if should_quit:
                print("thanks for playing")
                return
        else:
            ai_turn(board)
    result = board.result()
    print(f"\nGame over: {result}")
    try:
        save_result(result)
    except (OSError, ValueError) as err:
        print(f"Could not save stats: {err}")

if __name__ == "__main__":
    main()
