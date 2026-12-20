import sys

import numpy as np
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QApplication, QHBoxLayout, QMainWindow, QWidget

from grid import GameGridWidget
from logic import GameOfLife
from options import OptionsPanel
from presets import PATTERN_PRESETS, RULE_PRESETS


class MainWindow(QMainWindow):
    """
    Main application window for the Game of Life GUI.

    This window integrates the options panel, main game grid,
    simulation timer, and logic model. Handles all top-level user actions.
    """

    def __init__(self) -> None:
        """
        Initialize the main window, grid, options panel, and all event handlers.
        """
        super().__init__()
        self.setWindowTitle("Conway's Game of Life")
        size = 50
        self.model = GameOfLife(size)
        self.grid_widget = GameGridWidget(self, size, self.model)
        self.options_panel = OptionsPanel(self)

        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.next_gen)
        self.running = False

        self.options_panel.start_stop_button.clicked.connect(self.start_stop)
        self.options_panel.step_button.clicked.connect(self.next_gen)
        self.options_panel.reset_button.clicked.connect(self.reset_grid)
        self.options_panel.random_button.clicked.connect(self.randomize_grid)

        self.options_panel.grid_size_combo_box.setCurrentText(str(size))
        self.options_panel.grid_size_combo_box.currentTextChanged.connect(self.change_grid_size)

        self.options_panel.probability_slider.valueChanged.connect(self.update_probability_label)
        self.options_panel.speed_slider.valueChanged.connect(self.change_speed)

        self.options_panel.rule_preset_combo_box.currentTextChanged.connect(self.apply_rule_preset)
        self.options_panel.pattern_preset_combo_box.currentTextChanged.connect(self.load_pattern_preset)

        for box in self.options_panel.survive_checkboxes:
            box.stateChanged.connect(self.update_survive_rules)

        for box in self.options_panel.birth_checkboxes:
            box.stateChanged.connect(self.update_birth_rules)

        self.inserting_shape = False
        self.options_panel.shape_clear_button.clicked.connect(self.clear)
        self.options_panel.shape_insert_button.clicked.connect(self.start_shape_insertion)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.addWidget(self.options_panel)
        layout.addWidget(self.grid_widget)
        self.setCentralWidget(central)

        self.resize(1600, 1200)

    def update_stats(self) -> None:
        """
        Refresh the generation and live cell counter in the options panel.
        """
        self.options_panel.stats_label.setText(
            f"Generation: {self.model.generation}  |  Alive: {self.model.alive_count}"
        )

    def next_gen(self) -> None:
        """
        Advance the game by one generation (tick).
        """
        self.model.update()
        self.grid_widget.update()
        self.update_stats()

    def start_stop(self) -> None:
        """
        Start or stop the simulation timer (pause/play).
        """
        if self.running:
            self.timer.stop()
            self.options_panel.start_stop_button.setText("Start")
            self.running = False
        else:
            self.timer.start()
            self.options_panel.start_stop_button.setText("Stop")
            self.running = True

    def change_grid_size(self) -> None:
        """
        Change the size of the game grid based on user selection.
        Preserves as much of the previous grid as fits.
        """
        new_size = int(self.options_panel.grid_size_combo_box.currentText())
        old_grid = self.model.grid.copy()
        old_size = self.model.size

        self.model.size = new_size
        self.model.grid = np.zeros((new_size, new_size), dtype=bool)
        overlap = min(new_size, old_size)
        self.model.grid[:overlap, :overlap] = old_grid[:overlap, :overlap]

        self.grid_widget.grid_size = new_size
        self.grid_widget.grid = self.model.grid
        self.grid_widget.update()
        self.update_stats()

    def reset_grid(self) -> None:
        """
        Clear the grid (set all cells to dead).
        """
        self.model.clear()
        self.grid_widget.update()
        self.update_stats()

    def randomize_grid(self) -> None:
        """
        Fill the grid with random cells, alive with probability as chosen by user.
        """
        probability = self.options_panel.probability_slider.value() / 100
        self.model.random_start(probability)
        self.grid_widget.update()
        self.update_stats()

    def update_probability_label(self, value: int) -> None:
        """
        Update the label that displays the randomization probability.

        Args:
            value (int): New probability (0–100).
        """
        self.options_panel.probability_label.setText(f"Cell is alive probability (random start): {value}%")

    def change_speed(self, speed: int) -> None:
        """
        Change the simulation speed (timer delay) based on user selection.

        Args:
            speed (int): Delay in milliseconds.
        """
        self.options_panel.delay_label.setText(f"Delay: {speed} [ms]")
        self.timer.setInterval(speed)

    def update_survive_rules(self) -> None:
        """
        Update the set of 'survive' rules from the corresponding checkboxes.
        """
        survive = [i for i, box in enumerate(self.options_panel.survive_checkboxes) if box.isChecked()]
        self.model.survive = set(survive)

    def update_birth_rules(self) -> None:
        """
        Update the set of 'birth' rules from the corresponding checkboxes.
        """
        born = [i for i, box in enumerate(self.options_panel.birth_checkboxes) if box.isChecked()]
        self.model.birth = set(born)

    def apply_rule_preset(self, preset_name: str) -> None:
        """
        Apply a built-in rule preset and sync the Survive/Born checkboxes.

        Args:
            preset_name (str): Key in RULE_PRESETS.
        """
        rule = RULE_PRESETS.get(preset_name)
        if rule is None:
            return
        self.model.set_rules(rule)
        for i, box in enumerate(self.options_panel.survive_checkboxes):
            checked = i in self.model.survive
            box.blockSignals(True)
            box.setChecked(checked)
            box.setStyleSheet(OptionsPanel._survive_style(checked))
            box.blockSignals(False)
        for i, box in enumerate(self.options_panel.birth_checkboxes):
            checked = i in self.model.birth
            box.blockSignals(True)
            box.setChecked(checked)
            box.setStyleSheet(OptionsPanel._birth_style(checked))
            box.blockSignals(False)

    def load_pattern_preset(self, preset_name: str) -> None:
        """
        Load a built-in pattern preset into the shape builder.

        Args:
            preset_name (str): Key in PATTERN_PRESETS.
        """
        coords = PATTERN_PRESETS.get(preset_name)
        if coords is not None:
            self.options_panel.shape_builder.load_pattern(coords)

    def clear(self) -> None:
        """
        Clear the shape builder pattern (set all cells in builder to dead).
        """
        self.options_panel.shape_builder.clear()

    def start_shape_insertion(self) -> None:
        """
        Activate shape insertion mode and change cursor to cross.
        """
        self.inserting_shape = True
        self.grid_widget.setCursor(Qt.CrossCursor)

    def insert_shape(self, row: int, column: int) -> None:
        """
        Insert the current pattern from the shape builder into the main grid,
        centered around the clicked cell.

        Args:
            row (int): Row index in the main grid.
            column (int): Column index in the main grid.
        """
        pattern = self.options_panel.shape_builder.grid
        builder_height, builder_width = pattern.shape
        grid_height, grid_width = self.model.grid.shape
        mid_correction = self.options_panel.shape_builder.grid_size // 2
        for i in range(builder_height):
            for j in range(builder_width):
                x = (row + i - mid_correction) % grid_height
                y = (column + j - mid_correction) % grid_width
                self.model.grid[x, y] = pattern[i, j]

        self.grid_widget.preview = None
        self.grid_widget.update()
        self.inserting_shape = False
        self.grid_widget.setCursor(Qt.ArrowCursor)
        self.update_stats()


def main() -> None:
    """
    Application entry point. Starts the Game of Life GUI.
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()