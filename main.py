# -*- coding: utf-8 -*-
"""ЛР №2, вариант 16. Консольный интерфейс расчёта геометрических тел."""

import sys
import sys  # режим запуска
import math  # math.isfinite — проверка на NaN и бесконечность
from datetime import datetime  # дата и время экспорта

from geometry import (Parallelepiped, Sphere, Tetrahedron,
                      available_materials, get_material,
                      ResultsDB, export_docx, export_xlsx)

# Текст меню печатаю из одной строки, чтобы не повторять его дважды.
MENU = """
--- Расчёт геометрических тел (вариант 16) ---
1 - Параллелепипед
2 - Тетраэдр
3 - Шар
4 - Показать сохранённые результаты
5 - Экспорт в docx
6 - Экспорт в xlsx
7 - Показать журнал экспортов
0 - Выход
"""


def read_positive(prompt):
    """Ввод положительного числа с повтором при ошибке."""
    # Цикл повторяется, пока человек не введёт корректное число.
    while True:
        try:
            # replace(",", ".") разрешает вводить дробь с запятой.
            value = float(input(prompt).replace(",", "."))
            # Ноль, отрицательные числа, NaN и бесконечность не принимаю.
            if not (math.isfinite(value) and value > 0):
                raise ValueError
            return value
        except ValueError:
            # Сообщение без подробностей: причина всегда одна.
            print("Ошибка: нужно положительное число")


def read_material():
    """Выбор материала из справочника."""
    # Сначала показываю, что вообще есть в справочнике.
    names = available_materials()
    print("Доступные материалы:", ", ".join(names))
    while True:
        try:
            # get_material сам приводит название к нижнему регистру.
            return get_material(input("Материал: "))
        except KeyError as e:
            # В KeyError текст лежит в args[0], печатаю его как есть.
            print(e.args[0])


def make_body(choice):
    """Создание тела по пункту меню."""
    # Материал спрашиваю один раз для любого тела.
    material = read_material()
    if choice == "1":
        # У параллелепипеда три стороны.
        a = read_positive("Сторона a, м: ")
        b = read_positive("Сторона b, м: ")
        c = read_positive("Сторона c, м: ")
        return Parallelepiped(a, b, c, material)
    if choice == "2":
        # У тетраэдра одно ребро.
        a = read_positive("Ребро a, м: ")
        return Tetrahedron(a, material)
    if choice == "3":
        # У шара один радиус.
        return Sphere(read_positive("Радиус r, м: "), material)
    # Сюда попадаю, только если пункт меню неизвестен.
    raise ValueError(f"неизвестный тип тела: {choice}")


def show_results(db):
    """Печать сохранённых результатов."""
    # Забираю все строки из базы одним списком.
    rows = db.all()
    # Если таблица пустая, сообщаю об этом и выхожу.
    if not rows:
        print("База данных пуста")
        return
    # Шапка таблицы: < выравнивает по левому краю, > — по правому.
    print(f"{'ID':<4}{'Тело':<16}{'Параметры':<26}{'Материал':<34}"
          f"{'V, м^3':>12}{'S, м^2':>12}{'m, кг':>12}")
    # Распаковываю каждую строку базы в отдельные переменные.
    for id_, body, params, material, vol, area, mass, created in rows:
        print(f"{id_:<4}{body:<16}{params:<26}{material:<34}"
              f"{vol:>12.4f}{area:>12.4f}{mass:>12.4f}")
    # len(db) работает благодаря методу __len__ у ResultsDB.
    print(f"Всего записей: {len(db)}")


def main():
    # без ключа --console открывается окно программы
    if "--console" not in sys.argv:
        from geometry.gui import run_gui
        return run_gui()
    # База создаётся при запуске и закрывается при выходе.
    db = ResultsDB()
    while True:
        print(MENU)
        # strip убирает случайные пробелы вокруг введённого символа.
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            # Перед выходом обязательно закрываю соединение с базой.
            db.close()
            print("Выход")
            break
        if choice in ("1", "2", "3"):
            try:
                # Внутри спрашиваются материал и размеры, ошибки ловлю здесь.
                body = make_body(choice)
            except (ValueError, TypeError) as e:
                print("Ошибка:", e)
                # Возвращаюсь к меню, программа не падает.
                continue
            # __str__ тела печатает объём, площадь и массу.
            print(body)
            # Результат сразу уходит в базу.
            db.add(body)
            print("Результат сохранён в results.db")
        elif choice == "4":
            show_results(db)
        elif choice == "5":
            # export_docx возвращает имя созданного файла.
            # одно и то же время и в файл, и в базу
            moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            name = export_docx(db.all(), moment=moment)
            # НОВОЕ ТРЕБОВАНИЕ: время экспорта тоже пишу в базу.
            db.add_export("docx", name, len(db), moment)
            print(f"Отчёт сохранён: {name}")
            print(f"Время экспорта: {moment}")
        elif choice == "6":
            moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            name = export_xlsx(db.all(), moment=moment)
            db.add_export("xlsx", name, len(db), moment)
            print(f"Таблица сохранена: {name}")
            print(f"Время экспорта: {moment}")
        elif choice == "7":
            # НОВОЕ ТРЕБОВАНИЕ: показать журнал экспортов с датой и временем.
            rows = db.exports()
            if not rows:
                print("Экспортов ещё не было")
            for id_, fmt, file_name, count, created in rows:
                print(f"{id_}. {created} | {fmt} | {file_name} | записей: {count}")
        else:
            print("Нет такого пункта меню")


if __name__ == "__main__":
    main()
