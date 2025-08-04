import numpy as np


class Renderer:
    def __init__(self, canvas_width, canvas_height):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.center_x = canvas_width // 2
        self.center_y = canvas_height // 2

    def project_vertex(self, vertex, model_matrix, view_matrix, projection_matrix):
        """Проецирует вершину на плоскость экрана"""
        # Преобразуем вершину в однородные координаты
        v_homo = np.array([vertex.x, vertex.y, vertex.z, 1.0], dtype=np.float64)

        # Применяем модельную матрицу для трансформации объекта в мировое пространство
        v_world = model_matrix @ v_homo

        # Применяем матрицу вида для перехода в пространство камеры
        v_view = view_matrix @ v_world

        # Сохраняем z-координату в пространстве вида для корректной работы с глубиной
        view_z = v_view[2]

        # Применяем проекционную матрицу для перехода в нормализованное пространство устройства
        v_clip = projection_matrix @ v_view

        # Выполняем деление перспективы для получения нормализованных координат устройства (NDC)
        if abs(v_clip[3]) > 1e-6:
            v_ndc = v_clip / v_clip[3]
        else:
            v_ndc = v_clip

        # Преобразуем нормализованные координаты в экранные координаты
        screen_x = (v_ndc[0] + 1.0) * 0.5 * self.canvas_width
        screen_y = (1.0 - v_ndc[1]) * 0.5 * self.canvas_height  # Инвертируем Y-координату

        # Используем нормализованную z-координату из NDC для Z-буфера
        # Она находится в диапазоне [-1, 1], где -1 - ближняя плоскость, 1 - дальняя
        screen_z = v_ndc[2]

        return [screen_x, screen_y, screen_z]