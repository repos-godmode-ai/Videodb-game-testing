"""Tic-tac-toe board parsing and optimal move (minimax)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

WINS = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def normalize_cell(ch: str) -> str:
    c = ch.strip().upper()
    if c in ("X", "O", "?"):
        return c
    if c in (".", "_", "-", " "):
        return "."
    return "?"


def parse_board_line(text: str) -> Optional[str]:
    """Extract 9-cell board from model output.

    Preferred format (prompted): BOARD=.........  (. empty, X, O)
    Fallback: first substring of 9 chars from {.,X,O,x,o}
    """
    if not text:
        return None
    m = re.search(r"BOARD\s*=\s*([XO?._\-\s]{9})", text, re.I)
    if m:
        raw = m.group(1).upper().replace(" ", ".").replace("_", ".").replace("-", ".")
        return "".join(normalize_cell(x) for x in raw)

    cleaned = re.sub(r"[^XOxo.\s_-]", "", text)
    cleaned = cleaned.replace(" ", "").replace("_", ".").replace("-", ".")
    m2 = re.search(r"[XO.]{9}", cleaned)
    if m2:
        return "".join(normalize_cell(x) for x in m2.group(0))
    return None


def next_player(board: str) -> Optional[str]:
    """Standard rules: X moves first."""
    if len(board) != 9 or "?" in board:
        return None
    nx = board.count("X")
    no = board.count("O")
    if nx < no or nx > no + 1:
        return None
    return "X" if nx == no else "O"


def winner(board: str) -> Optional[str]:
    b = board
    for i, j, k in WINS:
        if b[i] != "." and b[i] == b[j] == b[k]:
            return b[i]
    return None


def legal_moves(board: str) -> List[int]:
    return [i for i, c in enumerate(board) if c == "."]


def _minimax(board: str, *, player: str, opponent: str, maximizing: bool) -> float:
    w = winner(board)
    if w == player:
        return 1.0
    if w == opponent:
        return -1.0
    if "." not in board:
        return 0.0

    moves = legal_moves(board)
    if maximizing:
        best = -2.0
        for idx in moves:
            nb = board[:idx] + player + board[idx + 1 :]
            best = max(best, _minimax(nb, player=player, opponent=opponent, maximizing=False))
        return best
    best = 2.0
    for idx in moves:
        nb = board[:idx] + opponent + board[idx + 1 :]
        best = min(best, _minimax(nb, player=player, opponent=opponent, maximizing=True))
    return best


def best_square_index(board: str, player: str) -> int:
    """Best empty index for *player* assuming optimal play from both sides."""
    opponent = "O" if player == "X" else "O"
    best_idx = -1
    best_val = -2.0
    for idx in legal_moves(board):
        nb = board[:idx] + player + board[idx + 1 :]
        val = _minimax(nb, player=player, opponent=opponent, maximizing=False)
        if val > best_val:
            best_val, best_idx = val, idx
    return best_idx


@dataclass
class CoachResult:
    board: str
    player: str
    move_index: Optional[int]
    reason: str


def best_move_for_board(board: str) -> CoachResult:
    """If game ongoing, return one optimal square index (0–8)."""
    if len(board) != 9:
        return CoachResult(board, "?", None, "Board must be 9 characters.")
    if "?" in board:
        return CoachResult(board, "?", None, "Board has unknown cells — refilm or re-prompt.")

    w = winner(board)
    if w:
        return CoachResult(board, "?", None, f"Game over: {w} already won.")

    if "." not in board:
        return CoachResult(board, "?", None, "Draw — board is full.")

    p = next_player(board)
    if p is None:
        return CoachResult(board, "?", None, "Illegal X/O counts for standard tic-tac-toe.")

    idx = best_square_index(board, p)
    return CoachResult(board, p, idx, f"Optimal move for {p} (minimax vs optimal opponent).")


def board_to_rows(board: str) -> Tuple[str, str, str]:
    return board[0:3], board[3:6], board[6:9]
