from PySide6.QtGui import QColor
from vector3d import Vector3D


class Light:
    def __init__(self, position=None):
        # Если позиция не указана, устанавливаем источник света над сценой по умолчанию
        if position is None:
            self.position = Vector3D(0, -200, 200)
        else:
            self.position = position
        self.color = QColor(255, 255, 255)  # Белый цвет по умолчанию
        self.intensity = 1.0  # Интенсивность по умолчанию

    def set_color(self, color):
        """Устанавливает цвет источника света"""
        self.color = color
