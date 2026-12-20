import numpy as np
from exceptions import GameLogicException, InvalidRuleException

VALID_NEIGHBOR_DIGITS = frozenset("012345678")


class GameOfLife:
    """
    Conway's Game of Life logic model.

    Supports customizable board size, survival and birth rules,
    toroidal boundary conditions, and methods for updating,
    randomizing, and clearing the board.
    """

    def __init__(self, size: int = 100, rule: str = "23/3") -> None:
        """
        Initialize the game board and rule set.

        Args:
            size (int): The width and height of the grid. Default is 100.
            rule (str): Rule string in '23/3' format (survival/birth). Default is '23/3'.

        Raises:
            GameLogicException: If the grid size is not a positive integer.
            InvalidRuleException: If the rule string is invalid.
        """
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise GameLogicException("Grid size must be a positive integer")
        self._size: int = size
        self._grid: np.ndarray = np.zeros((size, size), dtype=bool)
        self._survive: set[int] = {2, 3}
        self._birth: set[int] = {3}
        self._generation: int = 0
        self.set_rules(rule)

    @property
    def generation(self) -> int:
        """int: Number of elapsed simulation generations."""
        return self._generation

    @property
    def alive_count(self) -> int:
        """int: Current number of alive cells on the board."""
        return int(np.count_nonzero(self._grid))

    @property
    def size(self) -> int:
        """int: Current grid size (number of rows and columns)."""
        return self._size

    @size.setter
    def size(self, value: int) -> None:
        """
        Set a new grid size.

        Args:
            value (int): New grid size.

        Raises:
            GameLogicException: If the grid size is not a positive integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise GameLogicException("Grid size must be a positive integer")
        self._size = value

    @property
    def grid(self) -> np.ndarray:
        """np.ndarray: The board's current state as a 2D boolean NumPy array."""
        return self._grid

    @grid.setter
    def grid(self, value: np.ndarray) -> None:
        """
        Set the board state.

        Args:
            value (np.ndarray): A 2D square NumPy array with boolean values.

        Raises:
            GameLogicException: If value is not a 2D square NumPy array.
        """
        if not isinstance(value, np.ndarray) or value.ndim != 2 or value.shape[0] != value.shape[1]:
            raise GameLogicException("Grid must be a 2D square NumPy array")
        self._grid = value.astype(bool, copy=False)
        self._size = value.shape[0]

    @property
    def survive(self) -> set[int]:
        """set[int]: Set of neighbor counts required for a cell to survive."""
        return self._survive

    @survive.setter
    def survive(self, value: set[int]) -> None:
        """
        Set the survival rule.

        Args:
            value (set[int]): Set of integers (0-8) for survival counts.

        Raises:
            InvalidRuleException: If value is not a valid set of neighbor counts.
        """
        self._validate_rule_set(value)
        self._survive = value

    @property
    def birth(self) -> set[int]:
        """set[int]: Set of neighbor counts that result in a cell being born."""
        return self._birth

    @birth.setter
    def birth(self, value: set[int]) -> None:
        """
        Set the birth rule.

        Args:
            value (set[int]): Set of integers (0-8) for birth counts.

        Raises:
            InvalidRuleException: If value is not a valid set of neighbor counts.
        """
        self._validate_rule_set(value)
        self._birth = value

    @staticmethod
    def _validate_rule_set(value: set[int]) -> None:
        """Validate that a rule set contains only integers in range 0..8."""
        if not isinstance(value, set):
            raise InvalidRuleException("Rule values must be provided as a set of integers (0-8)")
        for count in value:
            if isinstance(count, bool) or not isinstance(count, int) or not (0 <= count <= 8):
                raise InvalidRuleException(f"Invalid neighbor count: {count}. Must be an integer from 0 to 8")

    def set_rules(self, rules: str) -> None:
        """
        Set survival and birth rules from a string, e.g., "23/3".

        Args:
            rules (str): Rule string in 'survive/birth' format (digits 0-8).

        Raises:
            InvalidRuleException: If the rule string is invalid.
        """
        if not isinstance(rules, str) or rules.count("/") != 1:
            raise InvalidRuleException(f"'{rules}' is not a valid rule. Use e.g. '23/3' (default)")

        survive_str, birth_str = rules.split("/")
        if any(c not in VALID_NEIGHBOR_DIGITS for c in survive_str + birth_str):
            raise InvalidRuleException(
                f"'{rules}' contains invalid characters. Only digits 0-8 and a single '/' are allowed"
            )

        self._survive = {int(c) for c in survive_str}
        self._birth = {int(c) for c in birth_str}

    def _count_alive_neighbours_arr(self) -> np.ndarray:
        """
        Return a 2D array where each element is the number of alive neighbors for that cell.

        Uses toroidal wrapping via ``np.roll`` across all 8 Moore neighborhood offsets.

        Returns:
            np.ndarray: Array of alive neighbor counts for each cell.
        """
        alive_neighbours_count = np.zeros_like(self._grid, dtype=int)
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                alive_neighbours_count += np.roll(np.roll(self._grid, dy, axis=1), dx, axis=0)
        return alive_neighbours_count

    def update(self) -> None:
        """
        Advance the game by one step, updating the grid according to the current rules.
        """
        neighbours = self._count_alive_neighbours_arr()
        new_grid = np.zeros_like(self._grid, dtype=bool)

        for digit in self._survive:
            new_grid |= (digit == neighbours) & self._grid

        for digit in self._birth:
            new_grid |= (digit == neighbours) & ~self._grid

        self._grid = new_grid
        self._generation += 1

    def toggle_cell(self, x: int, y: int, state: bool | None = None) -> None:
        """
        Toggle the state of the cell at (x, y), or set to a specific state.

        Args:
            x (int): Row index.
            y (int): Column index.
            state (bool, optional): If specified, set the cell to this state.
        """
        if 0 <= x < self._size and 0 <= y < self._size:
            if state is None:
                self[x, y] = not self[x, y]
            else:
                self[x, y] = bool(state)

    def get_state(self) -> np.ndarray:
        """
        Get a copy of the current grid state.

        Returns:
            np.ndarray: Copy of the board state.
        """
        return self._grid.copy()

    def clear(self) -> None:
        """
        Clear the board (set all cells to dead) and reset the generation counter.
        """
        self._grid.fill(False)
        self._generation = 0

    def random_start(self, p: float = 0.25) -> None:
        """
        Randomize the board with each cell alive with probability p
        and reset the generation counter.

        Args:
            p (float): Probability that a cell is alive (0.0 to 1.0). Default is 0.25.

        Raises:
            GameLogicException: If probability p is outside [0.0, 1.0].
        """
        if isinstance(p, bool) or not isinstance(p, (int, float)) or not (0.0 <= p <= 1.0):
            raise GameLogicException("Probability p must be between 0.0 and 1.0")
        self._grid = np.random.rand(self._size, self._size) < p
        self._generation = 0

    def __setitem__(self, key: tuple[int, int], value: bool) -> None:
        """
        Set the state of a cell using array indexing (e.g., game[x, y] = True).

        Args:
            key (tuple[int, int]): Tuple (x, y) of indices.
            value (bool): New state of the cell.
        """
        self._grid[key] = value

    def __getitem__(self, key: tuple[int, int]) -> bool:
        """
        Get the state of a cell using array indexing (e.g., game[x, y]).

        Args:
            key (tuple[int, int]): Tuple (x, y) of indices.

        Returns:
            bool: Current state of the cell.
        """
        return bool(self._grid[key])
