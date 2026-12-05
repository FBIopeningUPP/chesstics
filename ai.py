import math
import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

MATE_SCORE = 100_000

def piece_square_bonus(piece, square):
    """pawn advancement and minor piece centralize"""

    if piece.piece_type == chess.PAWN:
        rank = chess.square_rank(square)

        if piece.color == chess.WHITE:
            advancement = rank - 1
        else:
            advancement = 6 - rank

        return advancement * 10

    if piece.piece_type not in (chess.KNIGHT, chess.BISHOP):
        return 0

    file_number = chess.square_file(square)
    rank_number = chess.square_rank(square)

    distance_from_center = (
        abs(3.5 - file_number) + abs(3.5 - rank_number)
    )

    bonus_per_step = 10 if piece.piece_type == chess.KNIGHT else 5
    return int((7 - distance_from_center) * bonus_per_step)

def evaluate(board):
    """Score the position form the perspective of the player to move."""
    if board.is_checkmate():
        return -MATE_SCORE

    if board.is_game_over(claim_draw=True):
        return 0

    white_score = sum(
        (
            PIECE_VALUES[piece.piece_type]
            + piece_square_bonus(piece, square)
        )
        * (1 if piece.color == chess.WHITE else -1)
        for square, piece in board.piece_map().items()
    )

    perspective = 1 if board.turn == chess.WHITE else -1
    return white_score * perspective

def order_moves(board):
    """search caputre and promotion before moves"""
    return sorted(
        board.legal_moves,
        key=lambda move: (
            not board.is_capture(move),
            not bool(move.promotion),
        ),
    )

def _quiescence(board, alpha, beta, search_depth=0):
    """Extend the search through captures and promotions"""
    if board.is_game_over(claim_draw=True) or search_depth >= 8:
        return evaluate(board)

    in_check = board.is_check()

    if not in_check:
        stand_pat = evaluate(board)

        if stand_pat >= beta:
            return beta

        alpha = max(alpha, stand_pat)

    for move in order_moves(board):
        is_forcing_move = board.is_capture(move) or move.promotion

        if not in_check and not is_forcing_move:
            continue

        board.push(move)
        score = -_quiescence(
            board,
            -beta,
            -alpha,
            search_depth + 1,
        )
        board.pop()

        if score >= beta:
            return beta

        alpha = max(alpha, score)

    return alpha

def _negamax(board, depth, alpha, beta, ai_color, personality):
    """Search the position and return(score, best_move)."""
    if board.is_game_over(claim_draw=True):
        return evaluate(board), None

    if depth == 0:
        return _quiescence(board, alpha, beta), None

    best_score = -math.inf
    best_move = None

    for move in order_moves(board):
        ai_is_moving = board.turn == ai_color
        moving_piece = board.piece_at(move.from_square)
        board.push(move)
        move_gives_check = board.is_check()
        child_score, _ = _negamax(
            board,
            depth - 1,
            -beta,
            -alpha,
            ai_color,
            personality,
        )
        score = -child_score

        if personality == "berserker" and ai_is_moving and move_gives_check:
            score += 25

        if (
            personality == "trickster"
            and ai_is_moving
            and moving_piece is not None
            and moving_piece.piece_type == chess.KNIGHT
        ):
            file_number = chess.square_file(move.to_square)
            rank_number = chess.square_rank(move.to_square)

            if file_number in {0, 7} or rank_number in {0, 7}:
                score += 20

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, score)
        if alpha >= beta:
            break

    return best_score, best_move

def choose_move(board, depth=3, personality="grandmaster"):
    """Return the engine's chosen legal move, or None if the game is over."""
    if depth < 1:
        raise ValueError("Search depth must be at least 1.")

    if personality not in {"grandmaster", "berserker", "trickster"}:
        raise ValueError("Unknown AI personality.")

    if board.is_game_over(claim_draw=True):
        return None

    _, best_move = _negamax(
        board,
        depth,
        -math.inf,
        math.inf,
        board.turn,
        personality,
    )
    return best_move
