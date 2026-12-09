import chess

from ai import pick_move
from gamestorage import load_game, load_stats, save_game, save_result

def show_intro():
    print("\n--- chesstics ---")
    print("Blindfold chess. you are white, cheesstics is black")
    print("type a move like e4 or nf3, or type 'help' for commands. \n")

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
        print(f"{sq_name.lower}: empty")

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
