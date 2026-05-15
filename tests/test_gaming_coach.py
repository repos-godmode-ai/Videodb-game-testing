"""Tests for tic-tac-toe logic and VideoDB pipeline error handling."""

from __future__ import annotations

import pytest

from gaming_coach.ttt_logic import (
    best_move_for_board,
    best_square_index,
    legal_moves,
    next_player,
    parse_board_line,
    winner,
)
from gaming_coach.videodb_ttt import analyze_board_video


class TestParseBoardLine:
    def test_board_equals_line(self):
        assert parse_board_line("noise BOARD=..OX..... tail") == "..OX....."

    def test_board_question(self):
        assert parse_board_line("BOARD=?????????") == "?????????"

    def test_fallback_nine_chars(self):
        assert parse_board_line("state is ..OX..... for grid") == "..OX....."


class TestRules:
    def test_next_player_x_first(self):
        assert next_player(".........") == "X"
        assert next_player("X........") == "O"
        assert next_player("XO.......") == "X"

    def test_next_player_illegal(self):
        assert next_player("OO.......") is None

    def test_winner_row(self):
        assert winner("XXX......") == "X"
        assert winner("...OOO...") == "O"

    def test_winner_diag(self):
        assert winner("X...X...X") == "X"

    def test_no_winner(self):
        assert winner(".........") is None


class TestMinimax:
    def test_empty_board_legal(self):
        b = "........."
        i = best_square_index(b, "X")
        assert i in legal_moves(b)

    def test_take_winning_move(self):
        # Valid counts (X to move); completing index 2 wins top row.
        r = best_move_for_board("XX.OO....")
        assert r.move_index == 2

    def test_cat_game_over(self):
        # Completed draw (no three in a row)
        r = best_move_for_board("XOXXOOOXX")
        assert r.move_index is None


class TestVideoDBPipelineNoKey:
    def test_requires_api_key(self):
        from videodb.exceptions import AuthenticationError

        with pytest.raises(AuthenticationError):
            analyze_board_video("", url="https://www.youtube.com/watch?v=USEjXNCTvcc")
