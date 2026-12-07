# -*- coding: utf-8 -*-
"""Хранение результатов расчётов: sqlite3 + экспорт в docx/xlsx."""

import sqlite3  # встроенная база данных, отдельно ставить не нужно
from datetime import datetime  # нужен, чтобы записать дату расчёта

from docx import Document  # python-docx — создание документа Word
from openpyxl import Workbook  # openpyxl — создание книги Excel


class ResultsDB:
    """Обёртка над sqlite3 для таблицы результатов."""

    def __init__(self, path="results.db"):
        # Соединение открываю один раз и держу, пока работает программа.
        self._conn = sqlite3.connect(path)
        # Таблица создаётся только если её ещё нет.
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS results ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "  # номер записи
            "body TEXT, params TEXT, material TEXT, "  # тип тела, размеры, материал
            "volume REAL, area REAL, mass REAL, created TEXT)"  # числа и дата
        )
        # НОВОЕ ТРЕБОВАНИЕ: журнал экспортов — хранит дату и время выгрузки.
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS exports ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "format TEXT, filename TEXT, rows INTEGER, created TEXT)"
        )

    def add(self, body):
        """Сохранить результат расчёта тела."""
        # Значения подставляю через ?, чтобы не собирать строку запроса вручную.
        cur = self._conn.execute(
            "INSERT INTO results (body, params, material, volume, area, mass, created) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (body.kind(), body.params_str(), str(body.material),
             body.volume(), body.surface_area(), body.mass,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        # commit фиксирует изменение в файле базы.
        self._conn.commit()
        # lastrowid — номер только что вставленной записи.
        return cur.lastrowid

    def all(self):
        """Все записи в виде списка кортежей."""
        # ORDER BY id выводит записи в порядке добавления.
        return self._conn.execute(
            "SELECT id, body, params, material, volume, area, mass, created "
            "FROM results ORDER BY id"
        ).fetchall()

    def add_export(self, file_format, filename, rows, moment=None):
        """Записываю в базу дату и время экспорта и возвращаю момент времени."""
        if moment is None:
            moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._conn.execute(
            "INSERT INTO exports (format, filename, rows, created) "
            "VALUES (?, ?, ?, ?)",
            (file_format, filename, rows, moment),
        )
        self._conn.commit()
        return moment

    def exports(self):
        """Все записи об экспорте: свежие сверху."""
        return self._conn.execute(
            "SELECT id, format, filename, rows, created "
            "FROM exports ORDER BY id DESC"
        ).fetchall()

    def clear(self):
        """Очистить таблицу."""
        self._conn.execute("DELETE FROM results")
        self._conn.commit()

    def close(self):
        """Закрыть соединение с базой."""
        # Без close файл базы может остаться заблокированным.
        self._conn.close()

    def __len__(self):
        # len(db) возвращает количество записей в таблице.
        return self._conn.execute("SELECT COUNT(*) FROM results").fetchone()[0]

    def __iter__(self):
        # Благодаря этому по объекту базы можно идти циклом for.
        return iter(self.all())


def export_docx(rows, filename="report.docx", moment=None):
    """Выгрузить таблицу результатов в docx."""
    # НОВОЕ ТРЕБОВАНИЕ: в отчёт пишу дату и время выгрузки.
    if moment is None:
        moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Пустой документ Word.
    doc = Document()
    # Заголовок первого уровня.
    doc.add_heading("Результаты расчёта геометрических тел", level=1)
    doc.add_paragraph(f"Выгружено: {moment}")
    # Таблица с восемью колонками, пока только строкой заголовков.
    table = doc.add_table(rows=1, cols=8)
    # Table Grid рисует обычные видимые границы.
    table.style = "Table Grid"
    headers = ("ID", "Тело", "Параметры", "Материал", "V, м^3", "S, м^2", "m, кг", "Дата")
    # enumerate даёт и номер колонки, и её название.
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    # Каждая запись из базы становится новой строкой таблицы.
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            # Числа с плавающей точкой печатаю с четырьмя знаками.
            cells[i].text = f"{value:.4f}" if isinstance(value, float) else str(value)
    # Сохраняю файл на диск.
    doc.save(filename)
    return filename


def export_xlsx(rows, filename="report.xlsx", moment=None):
    """Выгрузить таблицу результатов в xlsx."""
    # НОВОЕ ТРЕБОВАНИЕ: в книгу тоже пишу дату и время выгрузки.
    if moment is None:
        moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Новая книга Excel и её активный лист.
    wb = Workbook()
    ws = wb.active
    # Лист называю по-русски, как и остальные подписи.
    ws.title = "Результаты"
    headers = ("ID", "Тело", "Параметры", "Материал", "V, м^3", "S, м^2", "m, кг", "Дата")
    # append добавляет сразу целую строку.
    ws.append(headers)
    for row in rows:
        ws.append(row)
    # Ширина колонок подбирается вручную, иначе текст не влезает.
    for col, width in zip("ABCDEFGH", (6, 16, 20, 26, 12, 12, 12, 20)):
        ws.column_dimensions[col].width = width
    # строку про выгрузку ставлю ниже таблицы
    ws.append([])
    ws.append(["Выгружено:", moment])
    wb.save(filename)
    return filename
