import numpy as np
import pytest

from exceptions import GameLogicException, InvalidRuleException
from logic import GameOfLife
from presets import PATTERN_PRESETS, RULE_PRESETS


class TestInitializationAndValidation:
    """Tests for GameOfLife initialization and property validation."""

    def test_default_initialization(self) -> None:
        game = GameOfLife()
        assert game.size == 100
        assert game.grid.shape == (100, 100)
        assert game.grid.dtype == bool
        assert not game.grid.any()
        assert game.survive == {2, 3}
        assert game.birth == {3}

    def test_custom_initialization(self) -> None:
        game = GameOfLife(size=20, rule="23/36")
        assert game.size == 20
        assert game.grid.shape == (20, 20)
        assert game.survive == {2, 3}
        assert game.birth == {3, 6}

    @pytest.mark.parametrize("invalid_size", [0, -5, True, "10", 3.5])
    def test_invalid_size_raises_exception(self, invalid_size: object) -> None:
        with pytest.raises(GameLogicException):
            GameOfLife(size=invalid_size)  # type: ignore[arg-type]

    def test_invalid_grid_setter_raises_exception(self) -> None:
        game = GameOfLife(size=5)
        with pytest.raises(GameLogicException):
            game.grid = np.zeros((3, 4), dtype=bool)
        with pytest.raises(GameLogicException):
            game.grid = [[True, False], [False, True]]  # type: ignore[assignment]


class TestRules:
    """Tests for rule string parsing and rule property validation."""

    @pytest.mark.parametrize(
        ("rule_str", "expected_survive", "expected_birth"),
        [
            ("23/3", {2, 3}, {3}),
            ("23/36", {2, 3}, {3, 6}),
            ("/2", set(), {2}),
            ("012345678/", {0, 1, 2, 3, 4, 5, 6, 7, 8}, set()),
        ],
    )
    def test_set_valid_rules(
        self,
        rule_str: str,
        expected_survive: set[int],
        expected_birth: set[int],
    ) -> None:
        game = GameOfLife(size=10)
        game.set_rules(rule_str)
        assert game.survive == expected_survive
        assert game.birth == expected_birth

    @pytest.mark.parametrize("invalid_rule", ["233", "23/3/4", "abc/3", "23/9", "-1/3", 233])
    def test_set_invalid_rules_raises_and_preserves_state(self, invalid_rule: object) -> None:
        game = GameOfLife(size=10, rule="23/36")
        with pytest.raises(InvalidRuleException):
            game.set_rules(invalid_rule)  # type: ignore[arg-type]
        # Previous valid rules must remain intact
        assert game.survive == {2, 3}
        assert game.birth == {3, 6}

    @pytest.mark.parametrize("invalid_set", [{9}, {-1}, {"3"}, [2, 3], {True}])
    def test_invalid_survive_or_birth_setter(self, invalid_set: object) -> None:
        game = GameOfLife(size=10)
        with pytest.raises(InvalidRuleException):
            game.survive = invalid_set  # type: ignore[assignment]
        with pytest.raises(InvalidRuleException):
            game.birth = invalid_set  # type: ignore[assignment]


class TestSimulationPatterns:
    """Tests for Conway's Game of Life evolution rules and classic patterns."""

    def test_block_still_life(self) -> None:
        """A 2x2 block should remain unchanged across generations."""
        game = GameOfLife(size=6)
        game[2, 2] = True
        game[2, 3] = True
        game[3, 2] = True
        game[3, 3] = True
        initial = game.get_state()

        game.update()
        assert np.array_equal(game.grid, initial)

    def test_blinker_oscillator_period_2(self) -> None:
        """A horizontal 3-cell blinker should oscillate vertically and back."""
        game = GameOfLife(size=5)
        game[2, 1] = True
        game[2, 2] = True
        game[2, 3] = True
        initial = game.get_state()

        game.update()
        expected_vertical = np.zeros((5, 5), dtype=bool)
        expected_vertical[1, 2] = True
        expected_vertical[2, 2] = True
        expected_vertical[3, 2] = True
        assert np.array_equal(game.grid, expected_vertical)

        game.update()
        assert np.array_equal(game.grid, initial)

    def test_glider_moves_diagonally_after_4_steps(self) -> None:
        """A glider should translate by (+1, +1) after 4 generations."""
        game = GameOfLife(size=10)
        glider_coords = [(1, 2), (2, 3), (3, 1), (3, 2), (3, 3)]
        for r, c in glider_coords:
            game[r, c] = True

        for _ in range(4):
            game.update()

        expected = np.zeros((10, 10), dtype=bool)
        for r, c in glider_coords:
            expected[r + 1, c + 1] = True
        assert np.array_equal(game.grid, expected)

    def test_toroidal_boundary_wrapping(self) -> None:
        """Patterns placed on the grid edge should wrap around cleanly."""
        game = GameOfLife(size=5)
        # Vertical blinker along the top/bottom wrap boundary at column 2
        game[4, 2] = True
        game[0, 2] = True
        game[1, 2] = True

        game.update()

        expected = np.zeros((5, 5), dtype=bool)
        expected[0, 1] = True
        expected[0, 2] = True
        expected[0, 3] = True
        assert np.array_equal(game.grid, expected)

    def test_custom_rule_seeds(self) -> None:
        """Under Seeds ('/2'), all live cells die and dead cells with 2 neighbors are born."""
        game = GameOfLife(size=5, rule="/2")
        game[2, 1] = True
        game[2, 2] = True

        game.update()

        expected = np.zeros((5, 5), dtype=bool)
        expected[1, 1] = True
        expected[1, 2] = True
        expected[3, 1] = True
        expected[3, 2] = True
        assert np.array_equal(game.grid, expected)


class TestBoardOperations:
    """Tests for cell toggling, clearing, state copying, and randomization."""

    def test_toggle_cell_and_explicit_state(self) -> None:
        game = GameOfLife(size=5)
        game.toggle_cell(1, 2)
        assert game[1, 2] is True

        game.toggle_cell(1, 2)
        assert game[1, 2] is False

        game.toggle_cell(1, 2, state=True)
        assert game[1, 2] is True

        # Out-of-bounds indices should be safely ignored
        game.toggle_cell(-1, 0)
        game.toggle_cell(5, 5)

    def test_clear_resets_all_cells(self) -> None:
        game = GameOfLife(size=5)
        game.random_start(p=1.0)
        assert game.grid.all()

        game.clear()
        assert not game.grid.any()

    def test_get_state_returns_independent_copy(self) -> None:
        game = GameOfLife(size=4)
        game[0, 0] = True
        snapshot = game.get_state()
        snapshot[0, 0] = False

        assert game[0, 0] is True

    def test_random_start_boundaries_and_validation(self) -> None:
        game = GameOfLife(size=10)
        game.random_start(p=0.0)
        assert not game.grid.any()

        game.random_start(p=1.0)
        assert game.grid.all()

        with pytest.raises(GameLogicException):
            game.random_start(p=-0.1)
        with pytest.raises(GameLogicException):
            game.random_start(p=1.5)

    def test_generation_and_alive_count(self) -> None:
        game = GameOfLife(size=5)
        assert game.generation == 0
        assert game.alive_count == 0

        game[2, 1] = True
        game[2, 2] = True
        game[2, 3] = True
        assert game.alive_count == 3

        game.update()
        assert game.generation == 1
        assert game.alive_count == 3

        game.clear()
        assert game.generation == 0
        assert game.alive_count == 0

        game.update()
        assert game.generation == 1
        game.random_start(p=1.0)
        assert game.generation == 0
        assert game.alive_count == 25


class TestPresets:
    """Tests ensuring built-in rule and pattern presets are valid."""

    @pytest.mark.parametrize("rule_str", RULE_PRESETS.values())
    def test_all_rule_presets_are_valid(self, rule_str: str) -> None:
        game = GameOfLife(size=10, rule=rule_str)
        assert isinstance(game.survive, set)
        assert isinstance(game.birth, set)

    @pytest.mark.parametrize(("name", "coords"), PATTERN_PRESETS.items())
    def test_all_pattern_presets_fit_in_shape_builder(
        self,
        name: str,
        coords: list[tuple[int, int]],
    ) -> None:
        assert len(coords) > 0, f"Preset {name} must not be empty"
        for row, col in coords:
            assert 0 <= row < 15
            assert 0 <= col < 15
