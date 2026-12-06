# -*- coding: utf-8 -*-
"""Справочник материалов: плотности в кг/м^3."""

# math нужен для проверки math.isfinite в сеттере плотности.
import math

# Плотности материалов из задания, единица измерения — кг/м^3.
DENSITY_TABLE = {
    "сталь": 7850,      # тяжёлый металл
    "алюминий": 2700,   # лёгкий металл
    "титан": 4506,      # прочный и относительно лёгкий
    "медь": 8960,       # самый плотный в списке
    "дуб": 750,         # дерево заметно легче металла
    "гранит": 2600,     # камень
    "лёд": 917,         # легче воды
    "пробка": 240,      # самая маленькая плотность
}


class Material:
    """Материал с контролируемой плотностью (managed attribute)."""

    def __init__(self, name, density):
        # Оба поля пишу через property, поэтому проверка сработает сразу при создании.
        self.name = name
        self.density = density  # проверка идёт в сеттере density

    @property
    def name(self):
        """Название материала: отдаю то, что лежит в защищённом поле _name."""
        return self._name

    @name.setter
    def name(self, value):
        # Название должно быть непустой строкой, иначе непонятно, что за материал.
        if not isinstance(value, str) or not value.strip():
            raise ValueError("название материала не может быть пустым")
        # strip убирает лишние пробелы по краям названия.
        self._name = value.strip()

    @property
    def density(self):
        """Плотность материала в кг/м^3."""
        return self._density

    @density.setter
    def density(self, value):
        # bool в Python считается числом, поэтому его отсекаю отдельно.
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError("плотность должна быть положительным числом")
        # Плотность должна быть конечной и больше нуля: NaN, inf и 0 не подходят.
        if not (math.isfinite(value) and value > 0):
            raise ValueError("плотность должна быть положительным числом")
        # Храню именно float, чтобы дальше не думать о типе.
        self._density = float(value)

    def __str__(self):
        # :g убирает лишние нули: 7850.0 печатается как 7850.
        return f"{self._name} (плотность {self._density:g} кг/м^3)"

    def __repr__(self):
        # !r показывает название в кавычках — удобно при отладке.
        return f"Material({self._name!r}, {self._density})"

    def __eq__(self, other):
        # Сравнивать материал можно только с материалом, иначе возвращаю NotImplemented.
        if not isinstance(other, Material):
            return NotImplemented
        # Названия сравниваю без учёта регистра, плотность — точно.
        return (self._name.lower(), self._density) == (other.name.lower(), other.density)


def get_material(name):
    """Материал по названию из справочника."""
    # Ключ в таблице в нижнем регистре, поэтому название привожу к нему же.
    key = name.strip().lower()
    # Если такого материала нет, сообщаю об этом понятным текстом.
    if key not in DENSITY_TABLE:
        raise KeyError(f"материал '{name}' отсутствует в справочнике")
    # Возвращаю готовый объект Material с плотностью из таблицы.
    return Material(key, DENSITY_TABLE[key])


def available_materials():
    """Список доступных материалов."""
    # list нужен, чтобы наружу ушла копия, а не сама таблица.
    return list(DENSITY_TABLE)
