from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from grid import ShapeBuilderWidget
from presets import PATTERN_PRESETS, RULE_PRESETS


class OptionsPanel(QWidget):
    """
    The main options panel for the Game of Life application.

    This widget provides UI controls for:
      - starting, stopping, resetting, and randomizing the simulation,
      - selecting grid size,
      - adjusting randomization probability,
      - setting the simulation speed (generation delay),
      - customizing survival and birth rules via checkboxes,
      - and constructing custom cell patterns using a shape builder.

    Args:
        parent (QWidget, optional): Parent widget.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        """
        Initialize the options panel and all interactive controls.

        Args:
            parent (QWidget, optional): Parent widget.
        """
        super().__init__(parent)
        self.setMaximumWidth(520)

        self.start_stop_button = QPushButton("Start")
        self.step_button = QPushButton("Step")
        self.reset_button = QPushButton("Reset")
        self.random_button = QPushButton("Random")

        combo_style = """
            QComboBox {
                font-size: 16px;
                height: 32px;
                padding: 2px 10px;
                border-radius: 5px;
                background-color: #444655;
                color: #ddd;
            }
        """

        self.grid_size_combo_box = QComboBox()
        self.grid_size_combo_box.setStyleSheet(combo_style)
        for val in range(20, 110, 10):
            self.grid_size_combo_box.addItem(str(val))

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.start_stop_button)
        button_layout.addWidget(self.step_button)
        button_layout.addWidget(self.reset_button)
        button_layout.addWidget(self.random_button)
        button_layout.addWidget(self.grid_size_combo_box)

        self.button_style = (
            "QPushButton {"
            " font-size: 16px;"
            " font-weight: bold;"
            " padding: 6px 0px;"
            "}"
        )
        self.start_stop_button.setStyleSheet(self.button_style)
        self.step_button.setStyleSheet(self.button_style)
        self.reset_button.setStyleSheet(self.button_style)
        self.random_button.setStyleSheet(self.button_style)

        self.stats_label = QLabel("Generation: 0  |  Alive: 0")
        self.stats_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #1e6b34; margin-top: 4px;")

        prob_box = QGroupBox("Randomization")
        prob_layout = QVBoxLayout(prob_box)

        self.probability_label = QLabel("Cell is alive probability (random start): 50%")
        self.probability_slider = QSlider(Qt.Horizontal)
        self.probability_slider.setMinimum(0)
        self.probability_slider.setMaximum(100)
        self.probability_slider.setValue(50)

        prob_layout.addWidget(self.probability_label)
        prob_layout.addWidget(self.probability_slider)

        speed_box = QGroupBox("Generation Time")
        self.delay_label = QLabel("Delay: 100 [ms]")
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setMinimum(10)
        self.speed_slider.setMaximum(1000)
        self.speed_slider.setValue(100)
        speed_layout = QVBoxLayout()
        speed_layout.addWidget(self.delay_label)
        speed_layout.addWidget(self.speed_slider)
        speed_box.setLayout(speed_layout)

        self.rule_preset_combo_box = QComboBox()
        self.rule_preset_combo_box.setStyleSheet(combo_style)
        for name in RULE_PRESETS:
            self.rule_preset_combo_box.addItem(name)

        survive_label = QLabel("Survive if")
        survive_label.setStyleSheet("margin-top: 15px; margin-bottom: 4px; font-weight: bold; font-size: 16px")
        birth_label = QLabel("Born if")
        birth_label.setStyleSheet("margin-top: 15px; margin-bottom: 4px; font-weight: bold; font-size: 16px")

        survive_layout = QHBoxLayout()
        birth_layout = QHBoxLayout()
        self.survive_checkboxes = []
        self.birth_checkboxes = []

        for i in range(9):
            box = QCheckBox(str(i))
            box.setChecked(i in (2, 3))
            box.setStyleSheet(OptionsPanel._survive_style(box.isChecked()))
            box.stateChanged.connect(
                lambda state, cb=box: cb.setStyleSheet(OptionsPanel._survive_style(state == Qt.Checked))
            )
            self.survive_checkboxes.append(box)
            survive_layout.addWidget(box)

        for i in range(9):
            box = QCheckBox(str(i))
            box.setChecked(i == 3)
            box.setStyleSheet(OptionsPanel._birth_style(box.isChecked()))
            box.stateChanged.connect(
                lambda state, cb=box: cb.setStyleSheet(OptionsPanel._birth_style(state == Qt.Checked))
            )
            self.birth_checkboxes.append(box)
            birth_layout.addWidget(box)

        layout = QVBoxLayout()
        layout.addLayout(button_layout)
        layout.addWidget(self.stats_label)
        layout.addSpacing(10)
        layout.addWidget(prob_box)
        layout.addSpacing(10)
        layout.addWidget(speed_box)
        layout.addSpacing(10)
        layout.addWidget(self.rule_preset_combo_box)
        layout.addWidget(survive_label)
        layout.addLayout(survive_layout)
        layout.addSpacing(10)
        layout.addWidget(birth_label)
        layout.addLayout(birth_layout)
        layout.addSpacing(5)

        self.shape_builder = ShapeBuilderWidget(self)
        self.shape_insert_button = QPushButton("Insert")
        self.shape_clear_button = QPushButton("Clear")
        self.pattern_preset_combo_box = QComboBox()
        self.pattern_preset_combo_box.setStyleSheet(combo_style)
        self.pattern_preset_combo_box.addItem("Load pattern...")
        for name in PATTERN_PRESETS:
            self.pattern_preset_combo_box.addItem(name)

        self.shape_insert_button.setStyleSheet(self.button_style)
        self.shape_clear_button.setStyleSheet(self.button_style)

        builder_buttons_layout = QHBoxLayout()
        builder_buttons_layout.addWidget(self.shape_insert_button)
        builder_buttons_layout.addWidget(self.shape_clear_button)
        builder_buttons_layout.addWidget(self.pattern_preset_combo_box)

        builder_label = QLabel("Shape Builder:")
        builder_label.setStyleSheet("margin-top: 15px; margin-bottom: 4px; font-weight: bold; font-size: 16px")

        builder_layout = QVBoxLayout()
        builder_layout.addWidget(builder_label)
        builder_layout.addWidget(self.shape_builder)
        builder_layout.addLayout(builder_buttons_layout)

        layout.addLayout(builder_layout)

        self.setLayout(layout)


    @staticmethod
    def _survive_style(checked: bool) -> str:
        """
        Returns the stylesheet for a 'Survive' rule checkbox,
        depending on whether it is checked.

        Args:
            checked (bool): Whether the checkbox is checked.

        Returns:
            str: Stylesheet for the checkbox.
        """
        if checked:
            return (
                "QCheckBox {"
                " background: #b7f2a7;"
                " color: #222;"
                " border-radius: 6px;"
                " padding: 4px;"
                " font-size: 16px;"
                " font-weight: bold;"
                "}"
                "QCheckBox::indicator { width: 18px; height: 18px; }"
            )
        else:
            return (
                "QCheckBox {"
                " background: none;"
                " color: #bbb;"
                " padding: 4px;"
                " font-size: 16px;"
                " font-weight: bold;"
                "}"
                "QCheckBox::indicator { width: 18px; height: 18px; }"
            )

    @staticmethod
    def _birth_style(checked: bool) -> str:
        """
        Returns the stylesheet for a 'Birth' rule checkbox,
        depending on whether it is checked.

        Args:
            checked (bool): Whether the checkbox is checked.

        Returns:
            str: Stylesheet for the checkbox.
        """
        if checked:
            return (
                "QCheckBox {"
                " background: #fcb6b6;"
                " color: #511;"
                " border-radius: 6px;"
                " padding: 4px;"
                " font-size: 16px;"
                " font-weight: bold;"
                "}"
                "QCheckBox::indicator { width: 18px; height: 18px; }"
            )
        else:
            return (
                "QCheckBox {"
                " background: none;"
                " color: #bbb;"
                " padding: 4px;"
                " font-size: 16px;"
                " font-weight: bold;"
                "}"
                "QCheckBox::indicator { width: 18px; height: 18px; }"
            )
