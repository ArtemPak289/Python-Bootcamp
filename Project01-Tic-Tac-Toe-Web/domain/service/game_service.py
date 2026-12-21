from __future__ import annotations

import math
from threading import RLock

from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game import Game
from domain.model.game_board import BOARD_SIZE, COMPUTER, EMPTY, PLAYER
from domain.service.game_service_interface import GameServiceInterface

_VALID_CELLS = {EMPTY, PLAYER, COMPUTER}


class GameService(GameServiceInterface):
    """Concrete implementation of GameServiceInterface with Minimax AI."""

    def __init__(self, repository: GameRepositoryInterface) -> None:
        self._repository = repository
        self._lock = RLock()

    def get_validation_error(self, game: Game) -> str | None:
        """Return an error description if the game board is invalid, else None."""
        with self._lock:
            return self._get_validation_error_unlocked(game)

    def _get_validation_error_unlocked(self, game: Game) -> str | None:
        """Validate board state. Caller must hold self._lock."""
        matrix = game.board.matrix

        if not isinstance(matrix, list) or len(matrix) != BOARD_SIZE:
            return f"Board must be a {BOARD_SIZE}x{BOARD_SIZE} matrix."

        for r, row in enumerate(matrix):
            if not isinstance(row, list) or len(row) != BOARD_SIZE:
                return f"Row {r} must contain exactly {BOARD_SIZE} cells."
            for c, cell in enumerate(row):
                if isinstance(cell, bool) or not isinstance(cell, int) or cell not in _VALID_CELLS:
                    return (
                        f"Invalid cell value at ({r}, {c}): expected one of "
                        f"{EMPTY} (empty), {PLAYER} (player), {COMPUTER} (computer)."
                    )

        previous_game = self._repository.get_game(game.id)
        if previous_game is not None:
            if self.is_game_over(previous_game):
                return "Game is already over."
            prev_matrix = previous_game.board.matrix
        else:
            prev_matrix = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]

        new_player_moves = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                prev_val = prev_matrix[r][c]
                curr_val = matrix[r][c]
                if prev_val != EMPTY:
                    if curr_val != prev_val:
                        return f"Previous move at ({r}, {c}) has been altered."
                else:
                    if curr_val == PLAYER:
                        new_player_moves += 1
                    elif curr_val == COMPUTER:
                        return f"Player cannot place computer mark at ({r}, {c})."

        if new_player_moves == 0:
            return "No new player move was made."
        if new_player_moves > 1:
            return "Only one player move is allowed per turn."

        return None

    def validate_board(self, game: Game) -> bool:
        return self.get_validation_error(game) is None

    def is_game_over(self, game: Game) -> bool:
        matrix = game.board.matrix
        return self._check_winner(matrix) is not None or self._is_board_full(matrix)

    def get_winner(self, game: Game) -> int | None:
        return self._check_winner(game.board.matrix)

    def get_next_move(self, game: Game) -> Game:
        with self._lock:
            error = self._get_validation_error_unlocked(game)
            if error is not None:
                raise ValueError(error)

            updated_game = game.copy()
            if self.is_game_over(updated_game):
                self._repository.save_game(updated_game)
                return updated_game

            matrix = updated_game.board.matrix
            best_move = self._find_best_move(matrix)
            if best_move is not None:
                row, col = best_move
                updated_game.board.set_cell(row, col, COMPUTER)

            self._repository.save_game(updated_game)
            return updated_game

    @staticmethod
    def _check_winner(matrix: list[list[int]]) -> int | None:
        # Check rows and columns
        for i in range(BOARD_SIZE):
            if matrix[i][0] != EMPTY and all(matrix[i][j] == matrix[i][0] for j in range(BOARD_SIZE)):
                return matrix[i][0]
            if matrix[0][i] != EMPTY and all(matrix[j][i] == matrix[0][i] for j in range(BOARD_SIZE)):
                return matrix[0][i]

        # Check diagonals
        if matrix[0][0] != EMPTY and all(matrix[i][i] == matrix[0][0] for i in range(BOARD_SIZE)):
            return matrix[0][0]
        if matrix[0][BOARD_SIZE - 1] != EMPTY and all(
            matrix[i][BOARD_SIZE - 1 - i] == matrix[0][BOARD_SIZE - 1] for i in range(BOARD_SIZE)
        ):
            return matrix[0][BOARD_SIZE - 1]

        return None

    @staticmethod
    def _is_board_full(matrix: list[list[int]]) -> bool:
        return all(cell != EMPTY for row in matrix for cell in row)

    def _find_best_move(self, matrix: list[list[int]]) -> tuple[int, int] | None:
        best_score = -math.inf
        best_move: tuple[int, int] | None = None

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if matrix[r][c] == EMPTY:
                    matrix[r][c] = COMPUTER
                    score = self._minimax(matrix, depth=0, is_maximizing=False, alpha=-math.inf, beta=math.inf)
                    matrix[r][c] = EMPTY
                    if score > best_score:
                        best_score = score
                        best_move = (r, c)

        return best_move

    def _minimax(
        self,
        matrix: list[list[int]],
        depth: int,
        is_maximizing: bool,
        alpha: float,
        beta: float,
    ) -> float:
        winner = self._check_winner(matrix)
        if winner == COMPUTER:
            return 10 - depth
        if winner == PLAYER:
            return depth - 10
        if self._is_board_full(matrix):
            return 0

        if is_maximizing:
            best_score = -math.inf
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    if matrix[r][c] == EMPTY:
                        matrix[r][c] = COMPUTER
                        score = self._minimax(matrix, depth + 1, False, alpha, beta)
                        matrix[r][c] = EMPTY
                        best_score = max(best_score, score)
                        alpha = max(alpha, best_score)
                        if beta <= alpha:
                            return best_score
            return best_score

        best_score = math.inf
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if matrix[r][c] == EMPTY:
                    matrix[r][c] = PLAYER
                    score = self._minimax(matrix, depth + 1, True, alpha, beta)
                    matrix[r][c] = EMPTY
                    best_score = min(best_score, score)
                    beta = min(beta, best_score)
                    if beta <= alpha:
                        return best_score
        return best_score
