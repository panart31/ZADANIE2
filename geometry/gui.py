# -*- coding: utf-8 -*-
"""Окно расчёта геометрических тел. Расчёты остаются в пакете geometry."""

import sys

from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel,
                               QLineEdit, QMainWindow, QMessageBox,
                               QPushButton, QTextEdit, QVBoxLayout, QWidget)

from geometry import (Parallelepiped, Sphere, Tetrahedron,
                      available_materials, get_material,
                      ResultsDB, export_docx, export_xlsx)


STYLE = """
QMainWindow, QWidget { background: #f5f7fb; color: #1b2433;
    font-family: 'Segoe UI'; font-size: 10pt; }
QLabel#title { font-size: 16pt; font-weight: 600; color: #0f766e; }
QLabel#hint { color: #6b7688; }
QComboBox, QLineEdit { background: #ffffff; border: 1px solid #c9d1de;
    border-radius: 6px; padding: 6px 8px; }
QComboBox:focus, QLineEdit:focus { border-color: #0f766e; }
QPushButton { background: #ffffff; border: 1px solid #c9d1de;
    border-radius: 6px; padding: 7px 14px; }
QPushButton:hover { border-color: #0f766e; color: #0f766e; }
QPushButton#accent { background: #0f766e; color: #ffffff; border: none; }
QPushButton#accent:hover { background: #0b5d56; color: #ffffff; }
QTextEdit { background: #ffffff; border: 1px solid #d5dbe6;
    border-radius: 6px; padding: 8px; font-family: Consolas; font-size: 9.5pt; }
"""


class BodyWindow(QMainWindow):
    """Выбираю тело и материал, ввожу размеры, получаю результат."""

    def __init__(self, db=None):
        super().__init__()
        self.db = db or ResultsDB()
        self.setWindowTitle("Расчёт геометрических тел")
        self.resize(820, 560)
        self.setStyleSheet(STYLE)
        self._build_ui()

    def _build_ui(self):
        """Собираю поля ввода и область результата."""
        self.body_box = QComboBox()
        self.body_box.addItems(["Параллелепипед", "Тетраэдр", "Шар"])
        self.body_box.currentIndexChanged.connect(self._update_fields)
        self.material_box = QComboBox()
        self.material_box.addItems(available_materials())
        self.a_edit, self.b_edit, self.c_edit = QLineEdit(), QLineEdit(), QLineEdit()
        self.result = QTextEdit()
        self.result.setReadOnly(True)

        self.calc_button = QPushButton("Рассчитать")
        self.calc_button.clicked.connect(self.calculate)
        self.show_button = QPushButton("Показать базу")
        self.show_button.clicked.connect(self.show_all)
        self.docx_button = QPushButton("Экспорт в docx")
        self.docx_button.clicked.connect(lambda: self.export("docx"))
        self.xlsx_button = QPushButton("Экспорт в xlsx")
        self.xlsx_button.clicked.connect(lambda: self.export("xlsx"))

        title = QLabel("Расчёт геометрических тел")
        title.setObjectName("title")
        hint = QLabel("Выберите тело и материал, затем введите размеры")
        hint.setObjectName("hint")

        form = QVBoxLayout()
        form.setContentsMargins(18, 16, 18, 16)
        form.setSpacing(6)
        form.addWidget(title)
        form.addWidget(hint)
        form.addSpacing(10)
        for caption, widget in (("Тело", self.body_box),
                              ("Материал", self.material_box),
                              ("Сторона a, м", self.a_edit),
                              ("Сторона b, м", self.b_edit),
                              ("Сторона c / радиус, м", self.c_edit)):
            form.addWidget(QLabel(caption))
            form.addWidget(widget)
        self.calc_button.setObjectName("accent")
        form.addSpacing(10)
        buttons = QHBoxLayout()
        for button in (self.calc_button, self.show_button,
                       self.docx_button, self.xlsx_button):
            buttons.addWidget(button)
        form.addLayout(buttons)

        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(form, 1)
        layout.addWidget(self.result, 2)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)
        self._update_fields()

    def _update_fields(self, *_args):
        """У шара и тетраэдра меньше полей."""
        cube = self.body_box.currentIndex() == 0
        self.b_edit.setEnabled(cube)
        self.c_edit.setEnabled(cube)
        # подсказываю, что вводить в поле c
        self.c_edit.setPlaceholderText("для параллелепипеда - сторона c" if cube else "")
        self.a_edit.setPlaceholderText("сторона a" if cube else "ребро или радиус")

    def _read(self, edit, title):
        """Читаю число из поля и объясняю, если ввели не то."""
        text = edit.text().strip().replace(",", ".")
        try:
            value = float(text)
        except ValueError:
            raise ValueError(f"{title}: нужно число, например 2 или 2,5") from None
        if value <= 0:
            raise ValueError(f"{title}: значение должно быть больше нуля")
        return value

    def calculate(self):
        """Считаю тело и сохраняю результат в базу."""
        try:
            material = get_material(self.material_box.currentText())
            index = self.body_box.currentIndex()
            if index == 0:
                body = Parallelepiped(self._read(self.a_edit, "Сторона a"),
                                      self._read(self.b_edit, "Сторона b"),
                                      self._read(self.c_edit, "Сторона c"),
                                      material)
            elif index == 1:
                body = Tetrahedron(self._read(self.a_edit, "Ребро"), material)
            else:
                body = Sphere(self._read(self.a_edit, "Радиус"), material)
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.db.add(body)
        self.result.setPlainText(str(body) + chr(10) + chr(10) + "Сохранено в базу")

    def show_all(self):
        """Показываю все сохранённые расчёты."""
        rows = self.db.all()
        if not rows:
            self.result.setPlainText("База данных пуста")
            return
        parts = []
        for row in rows:
            parts.append(f"{row[0]}. {row[1]} [{row[2]}], {row[3]}, "
                         f"V={row[4]:.4f}, S={row[5]:.4f}, m={row[6]:.2f}")
        self.result.setPlainText(chr(10).join(parts))

    def export(self, kind):
        """Выгружаю базу в выбранный формат."""
        rows = self.db.all()
        name = export_docx(rows) if kind == "docx" else export_xlsx(rows)
        self.result.append(f"Сохранено: {name}")

    def closeEvent(self, event):
        """Закрываю базу при выходе."""
        self.db.close()
        super().closeEvent(event)


def run_gui():
    """Запускаю окно программы."""
    app = QApplication.instance() or QApplication(sys.argv)
    window = BodyWindow()
    window.show()
    return app.exec()
