import math
import numpy as np
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen, QColor
from vector3d import Vector3D
from triangle import Triangle
from matrix4x4 import Matrix4x4
from letter3d import Letter3D
from camera import Camera
from zbuffer import ZBuffer
from renderer import Renderer
from light import Light


class Canvas3D(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)

        # Устанавливаем черный фон
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), QColor(0, 0, 0))
        self.setPalette(palette)

        # Инициализируем две буквы с размерами по умолчанию
        self.letter1 = Letter3D('О', 100, 100, 20, QColor(0, 255, 0))  # Зеленый цвет
        self.letter1.position.x = -60  # Смещаем первую букву влево

        self.letter2 = Letter3D('И', 100, 100, 20, QColor(255, 255, 0))  # Желтый цвет
        self.letter2.position.x = 60  # Смещаем вторую букву вправо

        # Инициализируем камеру
        self.camera = Camera()
        self.camera.position = Vector3D(0, -500, 0)  # Камера смотрит с оси Y
        self.camera.target = Vector3D(0, 0, 0)  # Камера смотрит на начало координат
        self.camera.up = Vector3D(0, 0, 1)  # Направление "вверх" по оси Z
        self.camera.aspect_ratio = self.width() / max(self.height(), 1)

        # Создаем рендерер
        self.renderer = Renderer(self.width(), self.height())

        # Параметры мировых осей
        self.axes_length = 100  # Длина осей по умолчанию

        # Инициализация осей координат
        self.initialize_axes()

        # Обновляем матрицы преобразования
        self.camera.update_view_matrix()
        self.camera.update_projection_matrix()
        self.letter1.update_transform()
        self.letter2.update_transform()

        # Инициализация Z-буфера
        self.z_buffer = ZBuffer(self.width(), self.height())

        # Инициализация источника света
        self.light = Light()

        # Режим отображения: 'wireframe', 'flat', 'gouraud', 'phong'
        self.render_mode = 'flat'

    def initialize_axes(self):
        """Инициализация осей координат"""
        # Создание вершин для осей координат
        self.axes_vertices = [
            Vector3D(0, 0, 0),  # начало координат
            Vector3D(self.axes_length, 0, 0),  # конец оси X
            Vector3D(0, self.axes_length, 0),  # конец оси Y
            Vector3D(0, 0, self.axes_length)  # конец оси Z
        ]

        # Создание ребер для осей координат
        self.axes_edges = [
            (0, 1),  # ось X
            (0, 2),  # ось Y
            (0, 3)  # ось Z
        ]

        # Цвета для осей
        self.axes_colors = [
            QColor(255, 0, 0),  # красный для X
            QColor(0, 255, 0),  # зеленый для Y
            QColor(0, 0, 255)  # синий для Z
        ]

    def set_axes_length(self, length):
        """Установка длины осей координат"""
        self.axes_length = length
        self.initialize_axes()
        self.update()

    def set_render_mode(self, mode):
        """Установка режима отображения"""
        self.render_mode = mode
        self.update()

    def set_light_position(self, x, y, z):
        """Установка позиции источника света"""
        self.light.position = Vector3D(x, y, z)
        self.update()

    def resizeEvent(self, event):
        # При изменении размера обновляем соотношение сторон и рендерер
        self.camera.aspect_ratio = self.width() / max(self.height(), 1)
        self.camera.update_projection_matrix()
        self.renderer = Renderer(self.width(), self.height())

        # Обновляем размер Z-буфера
        self.z_buffer.resize(self.width(), self.height())

        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Получаем матрицы преобразований
        view_matrix = self.camera.view_matrix
        projection_matrix = self.camera.projection_matrix

        # Очищаем Z-буфер перед отрисовкой
        self.z_buffer.clear_buffer()

        # Если режим отображения - каркасный, рисуем как раньше
        if self.render_mode == 'wireframe':
            # Отрисовка мировых осей координат (всегда)
            self.draw_world_axes(painter, view_matrix, projection_matrix)

            # Рисуем первую букву
            self.draw_letter_wireframe(painter, self.letter1, view_matrix, projection_matrix, QColor(0, 255, 0))

            # Рисуем вторую букву
            self.draw_letter_wireframe(painter, self.letter2, view_matrix, projection_matrix, QColor(255, 255, 0))

            # Отображаем источник света
            self.draw_light(painter, self.light, view_matrix, projection_matrix)
        else:
            # Используем Z-буфер для отрисовки c затенением
            self.draw_with_z_buffer(painter, view_matrix, projection_matrix)

            # Всегда рисуем оси и источник света поверх остального
            self.draw_world_axes(painter, view_matrix, projection_matrix)
            self.draw_light(painter, self.light, view_matrix, projection_matrix)

        # Завершаем работу с QPainter
        painter.end()

    def draw_with_z_buffer(self, painter, view_matrix, projection_matrix):
        """Отрисовка сцены с использованием Z-буфера и попиксельного рендеринга"""
        # Очищаем Z-буфер перед отрисовкой
        self.z_buffer.clear_buffer()

        # Создаем списки для всех треугольников сцены
        triangles = []

        # Обрабатываем треугольники первой буквы
        for triangle in self.letter1.triangles:
            # Трансформируем треугольник в мировое пространство
            transformed_triangle = triangle.transform(self.letter1.transform_matrix)
            # Вычисляем нормаль для определения видимости
            transformed_triangle.calculate_normal()
            # Добавляем треугольник в список независимо от видимости
            # Z-буфер сам определит, какие треугольники нужно отрисовать
            triangles.append((transformed_triangle, self.letter1.color))

        # Обрабатываем треугольники второй буквы
        for triangle in self.letter2.triangles:
            # Трансформируем треугольник в мировое пространство
            transformed_triangle = triangle.transform(self.letter2.transform_matrix)
            # Вычисляем нормаль для определения видимости
            transformed_triangle.calculate_normal()
            # Добавляем треугольник в список независимо от видимости
            triangles.append((transformed_triangle, self.letter2.color))

        # Сортировка треугольников по глубине (от дальних к ближним)
        # Это оптимизирует работу Z-буфера, так как ближние треугольники рисуются позже
        triangles.sort(key=lambda x: x[0].get_depth(), reverse=True)

        # Обработка всех треугольников
        for triangle, base_color in triangles:
            # Проецируем вершины треугольника на экран
            screen_coords = []
            for vertex in triangle.vertices:
                screen_coord = self.renderer.project_vertex(vertex, np.identity(4), view_matrix, projection_matrix)
                screen_coords.append(screen_coord)

            # Проверяем минимальные требования видимости:
            # 1. Треугольник не должен быть полностью за пределами экрана
            # 2. Треугольник не должен быть слишком маленьким

            # Проверка 1: Треугольник полностью за ближней или дальней плоскостью отсечения
            if all(z > 1.0 for _, _, z in screen_coords) or all(z < -1.0 for _, _, z in screen_coords):
                continue

            # Проверка 2: Треугольник имеет нулевую площадь (почти вырожденный)
            # Вычисляем площадь треугольника на экране
            p0_x, p0_y = screen_coords[0][0], screen_coords[0][1]
            p1_x, p1_y = screen_coords[1][0], screen_coords[1][1]
            p2_x, p2_y = screen_coords[2][0], screen_coords[2][1]
            area = 0.5 * abs((p1_x - p0_x) * (p2_y - p0_y) - (p2_x - p0_x) * (p1_y - p0_y))
            if area < 1.0:  # Если площадь меньше 1 пикселя, не рисуем
                continue

            # Используем различные модели затенения в зависимости от выбранного режима
            if self.render_mode == 'flat':
                # Рассчитываем освещение с учетом двустороннего рендеринга
                # При двустороннем рендеринге рассчитываем освещение с учетом положения камеры
                # относительно нормали треугольника

                # Определяем, смотрит ли треугольник в сторону камеры
                v_to_camera = Vector3D(
                    self.camera.position.x - triangle.vertices[0].x,
                    self.camera.position.y - triangle.vertices[0].y,
                    self.camera.position.z - triangle.vertices[0].z
                )

                # Нормализуем вектор от треугольника к камере
                cam_len = math.sqrt(v_to_camera.x ** 2 + v_to_camera.y ** 2 + v_to_camera.z ** 2)
                if cam_len > 1e-6:
                    v_to_camera.x /= cam_len
                    v_to_camera.y /= cam_len
                    v_to_camera.z /= cam_len

                # Определяем ориентацию треугольника относительно камеры
                dot_product = triangle.normal.x * v_to_camera.x + triangle.normal.y * v_to_camera.y + triangle.normal.z * v_to_camera.z

                # Для обратной стороны треугольника инвертируем нормаль для расчета освещения
                if dot_product < 0:
                    # Создаем временную нормаль с обратным направлением
                    inverted_normal = Vector3D(-triangle.normal.x, -triangle.normal.y, -triangle.normal.z)
                    # Создаем временный треугольник для расчета освещения
                    temp_triangle = Triangle(triangle.vertices[0], triangle.vertices[1], triangle.vertices[2])
                    temp_triangle.normal = inverted_normal
                    # Рассчитываем освещение с инвертированной нормалью
                    light_intensity = temp_triangle.calculate_shading(self.light.position, "flat", self.camera.position,
                                                                      self.light.color)
                else:
                    # Для треугольников, обращенных к камере, рассчитываем освещение обычным образом
                    light_intensity = triangle.calculate_shading(self.light.position, "flat", self.camera.position,
                                                                 self.light.color)

                # Применяем интенсивность освещения к базовому цвету
                r = min(255, int(base_color.red() * light_intensity))
                g = min(255, int(base_color.green() * light_intensity))
                b = min(255, int(base_color.blue() * light_intensity))
                color = QColor(r, g, b, 255)  # Полная непрозрачность

                # Создаем одинаковый цвет для всех вершин треугольника
                colors = [color, color, color]

                # Закрашиваем треугольник
                self.z_buffer.fill_triangle(triangle, screen_coords, colors)

            elif self.render_mode == 'gouraud':
                # Метод Гуро - интерполяция интенсивности освещения между вершинами
                # Для метода Гуро также учитываем двусторонний рендеринг

                # Определяем, смотрит ли треугольник в сторону камеры
                v_to_camera = Vector3D(
                    self.camera.position.x - triangle.vertices[0].x,
                    self.camera.position.y - triangle.vertices[0].y,
                    self.camera.position.z - triangle.vertices[0].z
                )

                # Нормализуем вектор от треугольника к камере
                cam_len = math.sqrt(v_to_camera.x ** 2 + v_to_camera.y ** 2 + v_to_camera.z ** 2)
                if cam_len > 1e-6:
                    v_to_camera.x /= cam_len
                    v_to_camera.y /= cam_len
                    v_to_camera.z /= cam_len

                # Определяем ориентацию треугольника относительно камеры
                dot_product = triangle.normal.x * v_to_camera.x + triangle.normal.y * v_to_camera.y + triangle.normal.z * v_to_camera.z

                # Для обратной стороны треугольника инвертируем нормали вершин
                if dot_product < 0:
                    # Создаем временный треугольник с инвертированными нормалями вершин
                    temp_triangle = Triangle(triangle.vertices[0], triangle.vertices[1], triangle.vertices[2])
                    temp_triangle.calculate_vertex_normals()

                    # Инвертируем нормали вершин
                    for i in range(3):
                        if temp_triangle.vertex_normals[i]:
                            temp_triangle.vertex_normals[i].x = -temp_triangle.vertex_normals[i].x
                            temp_triangle.vertex_normals[i].y = -temp_triangle.vertex_normals[i].y
                            temp_triangle.vertex_normals[i].z = -temp_triangle.vertex_normals[i].z

                    # Рассчитываем интенсивность в вершинах с инвертированными нормалями
                    temp_triangle.calculate_vertex_intensity(self.light.position, self.camera.position,
                                                             self.light.color)
                    vertex_intensities = temp_triangle.vertex_intensity
                else:
                    # Для треугольников, обращенных к камере, рассчитываем интенсивность обычным образом
                    triangle.calculate_vertex_intensity(self.light.position, self.camera.position, self.light.color)
                    vertex_intensities = triangle.vertex_intensity

                # Вычисляем цвета для каждой вершины
                colors = []
                light_color = self.light.color
                for i in range(3):
                    intensity = vertex_intensities[i]
                    r = min(255, int(base_color.red() * intensity * light_color.red() / 255))
                    g = min(255, int(base_color.green() * intensity * light_color.green() / 255))
                    b = min(255, int(base_color.blue() * intensity * light_color.blue() / 255))
                    colors.append(QColor(r, g, b, 255))  # Полная непрозрачность

                # Закрашиваем треугольник с интерполяцией цветов вершин
                self.z_buffer.fill_triangle(triangle, screen_coords, colors)

            elif self.render_mode == 'phong':
                # Метод Фонга - интерполяция нормалей и расчет освещения в каждой точке
                # Для метода Фонга также учитываем двусторонний рендеринг

                # Определяем, смотрит ли треугольник в сторону камеры
                v_to_camera = Vector3D(
                    self.camera.position.x - triangle.vertices[0].x,
                    self.camera.position.y - triangle.vertices[0].y,
                    self.camera.position.z - triangle.vertices[0].z
                )

                # Нормализуем вектор от треугольника к камере
                cam_len = math.sqrt(v_to_camera.x ** 2 + v_to_camera.y ** 2 + v_to_camera.z ** 2)
                if cam_len > 1e-6:
                    v_to_camera.x /= cam_len
                    v_to_camera.y /= cam_len
                    v_to_camera.z /= cam_len

                # Определяем ориентацию треугольника относительно камеры
                dot_product = triangle.normal.x * v_to_camera.x + triangle.normal.y * v_to_camera.y + triangle.normal.z * v_to_camera.z

                # Для обратной стороны треугольника инвертируем нормали вершин
                if dot_product < 0:
                    # Создаем временный треугольник с инвертированными нормалями
                    temp_triangle = Triangle(triangle.vertices[0], triangle.vertices[1], triangle.vertices[2])
                    temp_triangle.calculate_vertex_normals()

                    # Инвертируем нормали вершин
                    for i in range(3):
                        if temp_triangle.vertex_normals[i]:
                            temp_triangle.vertex_normals[i].x = -temp_triangle.vertex_normals[i].x
                            temp_triangle.vertex_normals[i].y = -temp_triangle.vertex_normals[i].y
                            temp_triangle.vertex_normals[i].z = -temp_triangle.vertex_normals[i].z

                    # Создаем непрозрачный базовый цвет
                    opaque_base_color = QColor(base_color.red(), base_color.green(), base_color.blue(), 255)

                    # Закрашиваем треугольник с моделью освещения Фонга и инвертированными нормалями
                    self.z_buffer.fill_triangle_phong(
                        temp_triangle,
                        screen_coords,
                        opaque_base_color,
                        self.light.position,
                        self.camera.position,
                        self.light.color
                    )
                else:
                    # Для треугольников, обращенных к камере, используем стандартную отрисовку
                    triangle.calculate_vertex_normals()

                    # Создаем непрозрачный базовый цвет
                    opaque_base_color = QColor(base_color.red(), base_color.green(), base_color.blue(), 255)

                    # Закрашиваем треугольник с моделью освещения Фонга
                    self.z_buffer.fill_triangle_phong(
                        triangle,
                        screen_coords,
                        opaque_base_color,
                        self.light.position,
                        self.camera.position,
                        self.light.color
                    )

        # Создаем изображение из Z-буфера и отображаем его
        image = self.z_buffer.render_to_image()
        painter.drawImage(0, 0, image)

    def draw_letter_wireframe(self, painter, letter, view_matrix, projection_matrix, color):
        """Отрисовка буквы в каркасном режиме"""
        # Настройка пера для рисования буквы
        painter.setPen(QPen(color, 2))

        # Получаем модельную матрицу для буквы
        model_matrix = letter.transform_matrix

        # Проецируем вершины буквы
        screen_vertices = []
        for vertex in letter.vertices:
            screen_vertex = self.renderer.project_vertex(vertex, model_matrix, view_matrix, projection_matrix)
            screen_vertices.append(screen_vertex)

        # Рисуем ребра буквы
        for edge in letter.edges:
            start = screen_vertices[edge[0]]
            end = screen_vertices[edge[1]]
            painter.drawLine(start[0], start[1], end[0], end[1])

        # Отрисовка центра локальных координат (точки вращения)
        # Создаем точку в начале координат объекта
        origin_point = Vector3D(0, 0, 0)
        screen_origin = self.renderer.project_vertex(origin_point, model_matrix, view_matrix, projection_matrix)

        # Рисуем точку как маленький круг
        painter.setBrush(QColor(255, 255, 255))  # Белый цвет для точки
        painter.setPen(QPen(Qt.white, 1))
        painter.drawEllipse(screen_origin[0] - 3, screen_origin[1] - 3, 6, 6)

    def draw_world_axes(self, painter, view_matrix, projection_matrix):
        """Отрисовка мировых осей координат"""
        # Используем единичную матрицу для модельных преобразований
        model_matrix = Matrix4x4.identity()

        # Проецируем вершины осей
        screen_vertices = []
        for vertex in self.axes_vertices:
            screen_vertex = self.renderer.project_vertex(vertex, model_matrix, view_matrix, projection_matrix)
            screen_vertices.append(screen_vertex)

        # Рисуем оси с соответствующими цветами
        for i, edge in enumerate(self.axes_edges):
            start = screen_vertices[edge[0]]
            end = screen_vertices[edge[1]]

            # Устанавливаем цвет для данной оси
            painter.setPen(QPen(self.axes_colors[i], 2))
            painter.drawLine(start[0], start[1], end[0], end[1])

            # Подписываем оси буквами
            axis_labels = ["X", "Y", "Z"]
            painter.drawText(end[0] + 5, end[1] + 5, axis_labels[i])

    def draw_light(self, painter, light, view_matrix, projection_matrix):
        """Отрисовка источника света"""
        # Проецируем позицию источника света, используя только матрицы вида и проекции
        # без применения дополнительных трансформаций
        light_position = Vector3D(light.position.x, light.position.y, light.position.z)
        screen_position = self.renderer.project_vertex(light_position, np.identity(4), view_matrix, projection_matrix)

        # Рисуем источник света как яркий круг
        painter.setBrush(QColor(255, 255, 200))  # Светло-желтый цвет для источника света
        painter.setPen(QPen(QColor(255, 255, 0), 1))
        painter.drawEllipse(screen_position[0] - 5, screen_position[1] - 5, 10, 10)

        # Добавляем подпись
        painter.drawText(screen_position[0] + 10, screen_position[1], "Свет")