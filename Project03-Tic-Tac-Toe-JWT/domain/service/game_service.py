from __future__ import annotations

import math
from uuid import UUID

from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game import Game
from domain.model.game_board import (
    BOARD_SIZE,
    COMPUTER,
    EMPTY,
    PLAYER_O,
    PLAYER_X,
    GameBoard,
)
from domain.model.game_state import GameState
from domain.model.player_stats import PlayerStats
from domain.service.game_service_interface import GameServiceInterface

_VALID_CELLS = {EMPTY, PLAYER_X, PLAYER_O}


class GameService(GameServiceInterface):
    """Concrete implementation of GameServiceInterface with Minimax AI and 2-player support."""

    def __init__(self, repository: GameRepositoryInterface) -> None:
        self._repository = repository

    def create_game(self, creator_id: UUID, is_vs_computer: bool = True) -> Game:
        if is_vs_computer:
            game = Game(
                state=GameState.PLAYER_TURN,
                player_x_id=creator_id,
                player_o_id=None,
                is_vs_computer=True,
                current_turn_player_id=creator_id,
            )
        else:
            game = Game(
                state=GameState.WAITING_FOR_PLAYERS,
                player_x_id=creator_id,
                player_o_id=None,
                is_vs_computer=False,
                current_turn_player_id=None,
            )
        self._repository.save_game(game)
        return game

    def get_available_games(self) -> list[Game]:
        return self._repository.get_available_games()

    def join_game(self, game_id: UUID, user_id: UUID) -> Game:
        game = self._repository.get_game_for_update(game_id)
        if game is None:
            raise LookupError("Game not found.")
        if game.is_vs_computer:
            raise ValueError("Cannot join a game against the computer.")
        if game.state != GameState.WAITING_FOR_PLAYERS:
            raise ValueError("Game is not waiting for players.")
        if game.player_x_id == user_id:
            raise ValueError("You cannot join your own game.")

        game.player_o_id = user_id
        game.state = GameState.PLAYER_TURN
        game.current_turn_player_id = game.player_x_id
        self._repository.save_game(game)
        return game

    def get_game(self, game_id: UUID) -> Game | None:
        return self._repository.get_game(game_id)

    def get_completed_games_by_user(self, user_id: UUID) -> list[Game]:
        return self._repository.get_completed_games_by_user(user_id)

    def get_top_players(self, limit: int) -> list[PlayerStats]:
        if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0 or limit > 100:
            raise ValueError("Limit N must be an integer between 1 and 100.")
        return self._repository.get_top_players(limit)

    def make_move(self, game_id: UUID, user_id: UUID, board: GameBoard) -> Game:
        previous_game = self._repository.get_game_for_update(game_id)
        if previous_game is None:
            raise LookupError("Game not found.")

        if previous_game.state != GameState.PLAYER_TURN:
            raise ValueError(f"Game is not in playable state (current state: {previous_game.state.value}).")

        player_mark = previous_game.get_player_mark(user_id)
        if player_mark is None:
            raise PermissionError("You are not a participant in this game.")

        if previous_game.current_turn_player_id != user_id:
            raise PermissionError("It is not your turn.")

        error = self._validate_transition(previous_game.board.matrix, board.matrix, player_mark)
        if error is not None:
            raise ValueError(error)

        updated_game = Game(
            game_id=previous_game.id,
            board=board,
            state=previous_game.state,
            player_x_id=previous_game.player_x_id,
            player_o_id=previous_game.player_o_id,
            is_vs_computer=previous_game.is_vs_computer,
            current_turn_player_id=previous_game.current_turn_player_id,
            winner_id=previous_game.winner_id,
            created_at=previous_game.created_at,
        )

        self._resolve_after_move(updated_game, last_mover_id=user_id)

        if updated_game.is_vs_computer and updated_game.state == GameState.PLAYER_TURN:
            best_move = self._find_best_move(updated_game.board.matrix)
            if best_move is not None:
                row, col = best_move
                updated_game.board.set_cell(row, col, COMPUTER)
            self._resolve_after_move(updated_game, last_mover_id=None)

        self._repository.save_game(updated_game)
        return updated_game

    def _resolve_after_move(self, game: Game, last_mover_id: UUID | None) -> None:
        matrix = game.board.matrix
        winner_mark = self._check_winner(matrix)
        if winner_mark is not None:
            game.state = GameState.VICTORY
            game.current_turn_player_id = None
            if winner_mark == PLAYER_X:
                game.winner_id = game.player_x_id
            elif winner_mark == PLAYER_O:
                game.winner_id = None if game.is_vs_computer else game.player_o_id
            return

        if self._is_board_full(matrix):
            game.state = GameState.DRAW
            game.winner_id = None
            game.current_turn_player_id = None
            return

        game.state = GameState.PLAYER_TURN
        game.winner_id = None
        if game.is_vs_computer:
            game.current_turn_player_id = game.player_x_id
        else:
            game.current_turn_player_id = (
                game.player_o_id if last_mover_id == game.player_x_id else game.player_x_id
            )

    @staticmethod
    def _validate_matrix_shape(matrix: list[list[int]]) -> str | None:
        if not isinstance(matrix, list) or len(matrix) != BOARD_SIZE:
            return f"Board must be a {BOARD_SIZE}x{BOARD_SIZE} matrix."

        for r, row in enumerate(matrix):
            if not isinstance(row, list) or len(row) != BOARD_SIZE:
                return f"Row {r} must contain exactly {BOARD_SIZE} cells."
            for c, cell in enumerate(row):
                if isinstance(cell, bool) or not isinstance(cell, int) or cell not in _VALID_CELLS:
                    return (
                        f"Invalid cell value at ({r}, {c}): expected one of "
                        f"{EMPTY} (empty), {PLAYER_X} (X), {PLAYER_O} (O)."
                    )
        return None

    @classmethod
    def _validate_transition(
        cls,
        prev_matrix: list[list[int]],
        curr_matrix: list[list[int]],
        expected_mark: int,
    ) -> str | None:
        shape_error = cls._validate_matrix_shape(curr_matrix)
        if shape_error is not None:
            return shape_error

        new_moves = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                prev_val = prev_matrix[r][c]
                curr_val = curr_matrix[r][c]
                if prev_val != EMPTY:
                    if curr_val != prev_val:
                        return f"Previous move at ({r}, {c}) has been altered."
                else:
                    if curr_val == expected_mark:
                        new_moves += 1
                    elif curr_val != EMPTY:
                        return f"Player cannot place opponent mark at ({r}, {c})."

        if new_moves == 0:
            return "No new move was made."
        if new_moves > 1:
            return "Only one move is allowed per turn."

        return None

    def get_validation_error(self, game: Game) -> str | None:
        """Return an error description if the game board is invalid, else None."""
        previous_game = self._repository.get_game(game.id)
        if previous_game is not None:
            if self.is_game_over(previous_game):
                return "Game is already over."
            prev_matrix = previous_game.board.matrix
        else:
            prev_matrix = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        return self._validate_transition(prev_matrix, game.board.matrix, PLAYER_X)

    def validate_board(self, game: Game) -> bool:
        return self.get_validation_error(game) is None

    def is_game_over(self, game: Game) -> bool:
        if game.state in (GameState.DRAW, GameState.VICTORY):
            return True
        matrix = game.board.matrix
        return self._check_winner(matrix) is not None or self._is_board_full(matrix)

    def get_winner(self, game: Game) -> int | None:
        return self._check_winner(game.board.matrix)

    @staticmethod
    def _check_winner(matrix: list[list[int]]) -> int | None:
        for i in range(BOARD_SIZE):
            if matrix[i][0] != EMPTY and all(matrix[i][j] == matrix[i][0] for j in range(BOARD_SIZE)):
                return matrix[i][0]
            if matrix[0][i] != EMPTY and all(matrix[j][i] == matrix[0][i] for j in range(BOARD_SIZE)):
                return matrix[0][i]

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
        if winner == PLAYER_X:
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
                    matrix[r][c] = PLAYER_X
                    score = self._minimax(matrix, depth + 1, True, alpha, beta)
                    matrix[r][c] = EMPTY
                    best_score = min(best_score, score)
                    beta = min(beta, best_score)
                    if beta <= alpha:
                        return best_score
        return best_score
