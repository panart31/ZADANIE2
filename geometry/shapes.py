# -*- coding: utf-8 -*-
"""Геометрические тела: иерархия классов на базе абстрактного класса."""

import math  # нужен для math.isfinite и math.sqrt в формулах
from abc import ABC, abstractmethod  # ABC — базовый класс, abstractmethod — обязательные методы

from geometry.materials import Material


class Body(ABC):
    """Абстрактное тело: объём, площадь поверхности, масса."""

    def __init__(self, material):
        # Запись идёт через property material, поэтому тип проверяется сразу.
        self.material = material

    @staticmethod
    def _check(value):
        """Проверка линейного размера: конечное положительное число."""
        # bool — подкласс int, поэтому True и False отсекаю отдельно.
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError("размер должен быть числом")
        # Размер обязан быть конечным и строго больше нуля.
        if not (math.isfinite(value) and value > 0):
            raise ValueError("размер должен быть положительным")
        # Возвращаю float, чтобы дальше все формулы считались одинаково.
        return float(value)

    @property
    def material(self):
        """Материал, из которого сделано тело."""
        return self._material

    @material.setter
    def material(self, value):
        # Тело может быть сделано только из объекта Material.
        if not isinstance(value, Material):
            raise TypeError("материал должен быть экземпляром Material")
        self._material = value

    @property
    def mass(self):
        """Масса тела = плотность * объём."""
        # Плотность беру у материала, объём — у конкретного тела.
        return self._material.density * self.volume()

    @abstractmethod
    def volume(self):
        """Объём тела, м^3."""

    @abstractmethod
    def surface_area(self):
        """Площадь поверхности, м^2."""

    @abstractmethod
    def params_str(self):
        """Строка с размерами тела."""

    @classmethod
    def kind(cls):
        """Имя класса тела."""
        # cls — это сам класс, поэтому у наследника вернётся его имя.
        return cls.__name__

    def __str__(self):
        # Печатаю тип тела, размеры, материал и три главных числа.
        return (f"{self.kind()} [{self.params_str()}], {self._material}: "
                f"V={self.volume():.4f} м^3, S={self.surface_area():.4f} м^2, "
                f"m={self.mass:.2f} кг")

    def __eq__(self, other):
        # Сравниваю только с телами, иначе пусть Python решает сам.
        if not isinstance(other, Body):
            return NotImplemented
        # Совпадать должны тип, размеры и материал.
        return (self.kind(), self.params_str(), self._material) == (
            other.kind(), other.params_str(), other.material)


class Parallelepiped(Body):
    """Прямоугольный параллелепипед со сторонами a, b, c."""

    def __init__(self, a, b, c, material):
        # Сначала отдаю материал базовому классу, потом задаю стороны.
        super().__init__(material)
        # Каждое присваивание проходит через сеттер и проверку размера.
        self.a = a
        self.b = b
        self.c = c

    # managed-атрибуты: одна и та же проверка нужна всем трём сторонам
    @property
    def a(self):
        """Первая сторона, м."""
        return self._a

    @a.setter
    def a(self, value):
        # Общая проверка размера живёт в Body._check.
        self._a = self._check(value)

    @property
    def b(self):
        """Вторая сторона, м."""
        return self._b

    @b.setter
    def b(self, value):
        self._b = self._check(value)

    @property
    def c(self):
        """Третья сторона, м."""
        return self._c

    @c.setter
    def c(self, value):
        self._c = self._check(value)

    def volume(self):
        """Объём: V = a · b · c."""
        return self._a * self._b * self._c

    def surface_area(self):
        """Площадь поверхности: S = 2(ab + bc + ac)."""
        return 2 * (self._a * self._b + self._b * self._c + self._a * self._c)

    def params_str(self):
        # :g печатает 2.0 как 2, без лишнего нуля.
        return f"a={self._a:g}, b={self._b:g}, c={self._c:g}"

    def __repr__(self):
        # Показываю, каким аргументам соответствует объект.
        return (f"Parallelepiped({self._a:g}, {self._b:g}, {self._c:g}, "
                f"{self._material!r})")


class Tetrahedron(Body):
    """Правильный тетраэдр с ребром a."""

    def __init__(self, a, material):
        super().__init__(material)
        # Ребро тоже проверяется через сеттер.
        self.a = a

    @property
    def a(self):
        """Ребро тетраэдра, м."""
        return self._a

    @a.setter
    def a(self, value):
        self._a = self._check(value)

    def volume(self):
        """Объём: V = a³ / (6√2)."""
        return self._a ** 3 / (6 * math.sqrt(2))

    def surface_area(self):
        """Площадь поверхности: S = √3 · a²."""
        return math.sqrt(3) * self._a ** 2

    def params_str(self):
        return f"a={self._a:g}"

    def __repr__(self):
        return f"Tetrahedron({self._a:g}, {self._material!r})"


class SolidOfRevolution(Body):
    """Промежуточный класс для тел вращения."""

    def __init__(self, r, material):
        super().__init__(material)
        # Радиус проверяется так же, как любая другая длина.
        self.r = r

    @property
    def r(self):
        """Радиус тела вращения, м."""
        return self._r

    @r.setter
    def r(self, value):
        self._r = self._check(value)

    def volume(self):
        """Объём шара: V = 4/3 · π · r³."""
        return 4 / 3 * math.pi * self._r ** 3

    def surface_area(self):
        """Площадь поверхности шара: S = 4 · π · r²."""
        return 4 * math.pi * self._r ** 2

    def params_str(self):
        return f"r={self._r:g}"

    def __repr__(self):
        return f"SolidOfRevolution({self._r:g}, {self._material!r})"


class Sphere(SolidOfRevolution):
    """Шар радиуса r."""

    def __init__(self, r, material):
        # Формулы объёма и площади уже есть у родителя, поэтому передаю только радиус.
        super().__init__(r, material)

    def __repr__(self):
        return f"Sphere({self._r:g}, {self._material!r})"
