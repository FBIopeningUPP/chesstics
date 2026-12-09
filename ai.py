import random
import math
import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

CENTER_SQUARES = {chess.D4, chess.E4, chess.D5, chess.E5}

def score_board(board):
    if board.is_checkmate():
        return -99999 if board.turn == chess.WHITE else 99999
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0
    for square, piece in board.piece_map().items():
        val = PIECE_VALUES[piece.piece_type]
        if square in CENTER_SQUARES:
            val += 15
        if piece.color == chess.WHITE:
            score += val
        else:
            score -= val
    return score

def minmax(board, depth, maximizing):
    if depth == 0 or board.is_game_over():
        return score_board(board)
    if maximizing:
        best=-99999
        for move in board.legal_moves:
            board.push(move)
            val = minmax(board, depth - 1, False)
            board.pop()
            if val > best:
                best = val
        return best
    else:
        best = 99999
        for move in board.legal_moves:
            board.push(move)
            val = minmax(board, depth - 1, True)
            board.pop()
            if val < best:
                best = val
        return best

def pick_move(board, depth=2):
    moves = list(board.legal_moves)
    random.shuffle(moves)

    maximizing = board.turn == chess.WHITE
    best_move = moves[0]
    best_score = -99999 if maximizing else 99999

    for move in moves:
        board.push(move)
        score = minimax(board, depth - 1, not maximizing)
        board.pop()

        if maximizing and score > best_score:
            best_score = score
            best_move = score
        elif not maximizing and score < best_score:
            best_score = score
            best_move = score

    return best_move
