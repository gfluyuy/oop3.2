import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit,
    QSpinBox, QSlider, QVBoxLayout, QGridLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QAction



class NumberModel(QObject):
    values_changed = pyqtSignal(tuple)

    def __init__(self):
        super().__init__()
        self._min, self._max = 0, 100
        self._values = {'a': 0, 'b': 0, 'c': 0}
        self.load_from_file()
        self._emit_values()

    def _emit_values(self):
        self.values_changed.emit((self._values['a'], self._values['b'], self._values['c']))

    def set_value(self, key, val):
        if not isinstance(val, int) or not (self._min <= val <= self._max):
            return

        old = self._values.copy()
        self._values[key] = val

        a, b, c = self._values['a'], self._values['b'], self._values['c']
        if key == 'a':
            if a > b: b = a
            if b > c: c = b
        elif key == 'b':
            if val < a: b = a
            if val > c: b = c
        elif key == 'c':
            if c < b: b = c
            if b < a: a = b
        self._values.update({'a': a, 'b': b, 'c': c})

        if old != self._values:
            self._emit_values()
            self.save_to_file()

    def get_values(self):
        return self._values['a'], self._values['b'], self._values['c']

    def save_to_file(self):
        with open("data.txt", "w") as f:
            f.write(f"{self._values['a']} {self._values['b']} {self._values['c']}")

    def load_from_file(self):
        if os.path.exists("data.txt"):
            try:
                a, b, c = map(int, open("data.txt").readline().split())
                if all(self._min <= x <= self._max for x in (a, b, c)):
                    self._values.update({'a': a, 'b': b, 'c': c})
            except:
                pass


class NumberView(QMainWindow):
    def __init__(self, model):
        super().__init__()
        self.model = model
        self.updating = False
        self.widgets = {}
        self.update_count = 0
        self.setup_ui()
        self.model.values_changed.connect(self.refresh_view)
        self.refresh_view(self.model.get_values())

    def setup_ui(self):
        self.setWindowTitle("Контроль чисел A, B, C (Табличный вид)")
        self.setGeometry(100, 100, 500, 200)
        self.create_menu()

        container = QWidget()
        main_layout = QVBoxLayout()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Табличный layout
        grid = QGridLayout()
        main_layout.addLayout(grid)

        headers = ["Поле ввода", "Спинбокс", "Слайдер"]
        for col, text in enumerate(headers):
            grid.addWidget(QLabel(text), 0, col + 1)

        for row, key in enumerate(['a', 'b', 'c'], start=1):
            grid.addWidget(QLabel(f"{key.upper()}:"), row, 0)

            edit = QLineEdit()
            spin = QSpinBox()
            spin.setRange(0, 100)
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(0, 100)

            self.widgets[key] = {'edit': edit, 'spin': spin, 'slider': slider}

            grid.addWidget(edit, row, 1)
            grid.addWidget(spin, row, 2)
            grid.addWidget(slider, row, 3)

            # Signals
            spin.valueChanged.connect(lambda val, k=key: self.set_model(k, val))
            slider.valueChanged.connect(lambda val, k=key: self.set_model(k, val))
            edit.editingFinished.connect(lambda k=key: self.edit_finished(k))

        self.info_label = QLabel(
            "Правила:\nA ≤ B ≤ C\nДиапазон: 0-100\nB ограничено A и C"
        )
        self.info_label.setWordWrap(True)
        main_layout.addWidget(self.info_label)

    def create_menu(self):
        menu = self.menuBar()
        file_menu = menu.addMenu("Файл")
        reset_action = QAction("Сбросить", self)
        reset_action.triggered.connect(self.reset_values)
        file_menu.addAction(reset_action)
        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def set_model(self, key, val):
        if self.updating: return
        self.model.set_value(key, val)

    def edit_finished(self, key):
        text = self.widgets[key]['edit'].text()
        if text.isdigit():
            self.model.set_value(key, int(text))
        else:
            QMessageBox.warning(self, "Ошибка", "Введите число 0-100")
        self.refresh_view(self.model.get_values())

    def refresh_view(self, values):
        self.updating = True
        self.update_count += 1
        print(f"Обновление #{self.update_count}: {values}")
        for key, val in zip(['a', 'b', 'c'], values):
            self.widgets[key]['edit'].setText(str(val))
            self.widgets[key]['spin'].setValue(val)
            self.widgets[key]['slider'].setValue(val)
        self.updating = False

    def reset_values(self):
        for key in ['a', 'b', 'c']:
            self.model.set_value(key, 0)


class AppController:
    def __init__(self):
        self.model = NumberModel()
        self.view = NumberView(self.model)

    def show(self):
        self.view.show()


def main():
    app = QApplication(sys.argv)
    controller = AppController()
    controller.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
