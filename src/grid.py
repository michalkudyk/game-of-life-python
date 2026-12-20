import numpy as np
from PyQt5.QtGui import QColor, QMouseEvent, QPainter, QPaintEvent, QPen
from PyQt5.QtWidgets import QWidget

from logic import GameOfLife


class AbstractGridWidget(QWidget):
    """
    Abstract grid widget for displaying and editing a 2D boolean grid.

    Provides a base for all grid-like widgets (e.g. main board, shape builder).
    Handles painting, basic interaction, and cell toggling.

    Args:
        parent (QWidget, optional): Parent widget.
        grid_size (int): Number of rows/columns in the grid.
    """

    def __init__(self, parent: QWidget | None = None, grid_size: int = 30) -> None:
        """
        Initialize the grid widget.

        Args:
            parent (QWidget, optional): Parent widget.
            grid_size (int): Number of rows/columns in the grid.
        """
        super().__init__(parent)
        self.grid_size: int = grid_size
        self.grid: np.ndarray | None = None
        self._dragging: bool = False
        self._drag_value: bool = True

    def paintEvent(self, event: QPaintEvent | None = None) -> None:
        """
        Re-implementation of QWidget.paintEvent.
        Draws the grid, live cells, and grid lines.

        Args:
            event (QPaintEvent, optional): Paint event from Qt.
        """
        if self.grid is None:
            return

        width, height = self.width(), self.height()
        cell_size = min(width, height) // self.grid_size
        if cell_size == 0:
            return
        size = cell_size * self.grid_size
        painter = QPainter(self)

        painter.fillRect(0, 0, width, height, QColor(22, 26, 32))
        pen = QPen(QColor(65, 85, 110))
        cell_color = QColor(110, 225, 120)

        painter.setPen(pen)

        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if self.grid[i, j]:
                    painter.fillRect(j*cell_size, i*cell_size, cell_size, cell_size, cell_color)

        for var in range(self.grid_size + 1):
            pos = var * cell_size
            painter.drawLine(pos, 0, pos, size)
            painter.drawLine(0, pos, size, pos)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """
        Handle mouse click events to toggle cell state and start drag-painting.

        Args:
            event (QMouseEvent): Mouse press event from Qt.
        """
        if self.grid is None:
            return

        cell_size = min(self.width(), self.height()) // self.grid_size
        if cell_size == 0:
            return
        x = event.x() // cell_size
        y = event.y() // cell_size

        if 0 <= x < self.grid_size and 0 <= y < self.grid_size:
            self._drag_value = not bool(self.grid[y, x])
            self._dragging = True
            self.grid[y, x] = self._drag_value
            self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """
        Paint cells continuously while dragging with the mouse button held down.

        Args:
            event (QMouseEvent): Mouse move event from Qt.
        """
        if self._dragging and self.grid is not None:
            cell_size = min(self.width(), self.height()) // self.grid_size
            if cell_size == 0:
                return
            x = event.x() // cell_size
            y = event.y() // cell_size
            if 0 <= x < self.grid_size and 0 <= y < self.grid_size:
                if self.grid[y, x] != self._drag_value:
                    self.grid[y, x] = self._drag_value
                    self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """
        Stop drag-painting when the mouse button is released.

        Args:
            event (QMouseEvent): Mouse release event from Qt.
        """
        self._dragging = False
        super().mouseReleaseEvent(event)


class GameGridWidget(AbstractGridWidget):
    """
    Main game board widget for Game of Life.

    Handles game grid rendering, previewing shapes to be inserted,
    and interaction with the main window.

    Args:
        parent (QWidget, optional): Parent widget.
        grid_size (int): Number of rows/columns.
        model (GameOfLife): Reference to the logic model.
    """

    def __init__(
        self,
        parent: QWidget | None = None,
        grid_size: int = 60,
        model: GameOfLife | None = None,
    ) -> None:
        """
        Initialize the game grid widget.

        Args:
            parent (QWidget, optional): Parent widget.
            grid_size (int): Number of rows/columns.
            model (GameOfLife): Logic model.
        """
        super().__init__(parent, grid_size)
        self.model = model
        self.main_window = parent
        self.preview: tuple[int, int] | None = None
        self.setMouseTracking(True)

    def paintEvent(self, event: QPaintEvent | None = None) -> None:
        """
        Draws the main grid, including preview of the shape being inserted.

        Args:
            event (QPaintEvent, optional): Paint event from Qt.
        """
        if self.model is None:
            return

        self.grid = self.model.grid
        super().paintEvent(event)

        if self.preview is not None and self.main_window.inserting_shape:
            pattern = self.main_window.options_panel.shape_builder.grid
            builder_height, builder_width = pattern.shape
            grid_height, grid_width = self.model.grid.shape
            mid_correction = self.main_window.options_panel.shape_builder.grid_size // 2
            row, col = self.preview
            preview_color = QColor(110, 225, 120, 90)
            cell_size = min(self.width(), self.height()) // self.grid_size
            if cell_size == 0:
                return
            painter = QPainter(self)

            for i in range(builder_height):
                for j in range(builder_width):
                    x = (row + i - mid_correction) % grid_height
                    y = (col + j - mid_correction) % grid_width
                    if pattern[i, j]:
                        painter.fillRect(y * cell_size, x * cell_size, cell_size, cell_size, preview_color)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """
        Handles cell toggle or shape insertion when mouse is clicked.

        Args:
            event (QMouseEvent): Mouse press event from Qt.
        """
        if self.model is None:
            return

        self.grid = self.model.grid
        if self.main_window.inserting_shape:
            cell_size = min(self.width(), self.height()) // self.grid_size
            if cell_size == 0:
                return
            col = event.x() // cell_size
            row = event.y() // cell_size
            self.main_window.insert_shape(row, col)
        else:
            super().mousePressEvent(event)
            if hasattr(self.main_window, "update_stats"):
                self.main_window.update_stats()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """
        Tracks mouse position for previewing the inserted shape or drag-painting cells.

        Args:
            event (QMouseEvent): Mouse move event from Qt.
        """
        if self.main_window.inserting_shape:
            cell_size = min(self.width(), self.height()) // self.grid_size
            if cell_size == 0:
                return
            col = event.x() // cell_size
            row = event.y() // cell_size
            self.preview = row, col
            self.update()
        else:
            self.preview = None
            super().mouseMoveEvent(event)
            if self._dragging and hasattr(self.main_window, "update_stats"):
                self.main_window.update_stats()


class ShapeBuilderWidget(AbstractGridWidget):
    """
    Widget for building and editing custom cell patterns (shapes).

    Provides an interactive grid for creating patterns to be inserted into the main game board.

    Args:
        parent (QWidget, optional): Parent widget.
        grid_size (int): Number of rows/columns in the builder.
    """
    def __init__(self, parent: QWidget | None = None, grid_size: int = 15) -> None:
        """
        Initialize the shape builder widget.

        Args:
            parent (QWidget, optional): Parent widget.
            grid_size (int): Number of rows/columns.
        """
        super().__init__(parent, grid_size)
        self.grid = np.zeros((self.grid_size, self.grid_size), dtype=bool)
        self.setMinimumSize(500, 500)

    def clear(self) -> None:
        """
        Clear the pattern (set all builder cells to dead).
        """
        self.grid.fill(False)
        self.update()

    def load_pattern(self, coords: list[tuple[int, int]]) -> None:
        """
        Load a pattern into the builder grid from a list of (row, col) coordinates.

        Args:
            coords (list[tuple[int, int]]): List of cell coordinates to set alive.
        """
        self.grid.fill(False)
        for row, col in coords:
            if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
                self.grid[row, col] = True
        self.update()