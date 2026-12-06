# -*- coding: utf-8 -*-
"""Пакет geometry: тела, материалы, хранение результатов."""

# Импортирую из своих модулей то, что нужно снаружи, чтобы работать по короткому имени.
from geometry.materials import Material, get_material, available_materials
from geometry.shapes import Body, Parallelepiped, Tetrahedron, Sphere
from geometry.storage import ResultsDB, export_docx, export_xlsx

# __all__ перечисляет, что именно отдаёт пакет при импорте через звёздочку.
__all__ = [
    "Material", "get_material", "available_materials",
    "Body", "Parallelepiped", "Tetrahedron", "Sphere",
    "ResultsDB", "export_docx", "export_xlsx",
]
