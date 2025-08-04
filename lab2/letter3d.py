import sys
import math
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QSlider, QPushButton, QSpinBox,
                               QGroupBox, QDoubleSpinBox, QComboBox, QCheckBox, QTabWidget,
                               QColorDialog)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen, QColor, QImage
from vector3d import Vector3D
from triangle import Triangle
from matrix4x4 import Matrix4x4


class Letter3D:
    def __init__(self, letter_type, width=100, height=100, depth=20, color=None):
        self.letter_type = letter_type  # 'Б' или 'З'
        self.width = width
        self.height = height
        self.depth = depth
        self.position = Vector3D(0, 0, 0)
        self.rotation = Vector3D(0, 0, 0)
        self.scale_factors = Vector3D(1, 1, 1)
        self.transform_matrix = Matrix4x4.identity()
        self.vertices = []
        self.edges = []
        self.triangles = []  # Добавляем список треугольников для закрашивания
        self.x_flipped = False
        self.y_flipped = False
        self.z_flipped = False
        self.color = color if color else QColor(200, 200, 200)  # Цвет буквы
        self.segments = 16  # Увеличиваем количество сегментов для лучших скруглений
        self.update_geometry()

    def set_color(self, color):
        """Установка цвета буквы"""
        self.color = color
        self.update_geometry()

    def update_geometry(self):
        """Обновляет геометрию буквы на основе текущих параметров"""
        # Базовые размеры для букв
        w = self.width  # ширина
        h = self.height  # высота
        d = self.depth  # глубина (толщина буквы)
        t = min(w, h) * 0.15  # толщина основных линий пропорционально минимальному размеру

        # Сбрасываем текущие вершины, рёбра и треугольники
        self.vertices = []
        self.edges = []
        self.triangles = []

        if self.letter_type == 'О':
            self._create_letter_o(w, h, d, t)
        elif self.letter_type == 'И':
            self._create_letter_i(w, h, d, t)

    def _create_letter_o(self, w, h, d, t):
        """Создает геометрию буквы 'О'"""
        t_half = t / 2

        # 1. Верхняя полуокружность с улучшенным закрашиванием
        radius_top = h / 2
        extension_factor_top = 1.3  # Коэффициент удлинения верхней части
        center_top_x = 0  # Центр в середине
        center_top_z = 0

        # Диапазон углов для верхней полуокружности
        start_angle_top = 0
        end_angle_top = 180

        self._add_smooth_arc_segment(
            Vector3D(center_top_x, -d / 2, center_top_z),
            Vector3D(center_top_x, d / 2, center_top_z),
            radius_top, t, start_angle_top, end_angle_top,
            self.color
        )

        t_half = t / 2

        # 1. Верхняя полуокружность с улучшенным закрашиванием
        radius_top = h / 2
        extension_factor_top = 1.3  # Коэффициент удлинения верхней части
        center_top_x = 0  # Центр в середине
        center_top_z = 0

        # Диапазон углов для верхней полуокружности
        start_angle_top = 180
        end_angle_top = 360

        self._add_smooth_arc_segment(
            Vector3D(center_top_x, -d / 2, center_top_z),
            Vector3D(center_top_x, d / 2, center_top_z),
            radius_top, t, start_angle_top, end_angle_top,
            self.color
        )

    def _create_letter_i(self, w, h, d, t):
        """Создает геометрию буквы 'И'"""
        t_half = t / 2

        # 1. Левая вертикальная стойка
        self._add_box_with_triangles(
            Vector3D(-w / 2 + t_half, -d / 2, -h / 2),
            Vector3D(-w / 2 - t_half, d / 2, h / 2),
            self.color
        )

        # 2. Правая вертикальная стойка
        self._add_box_with_triangles(
            Vector3D(w / 2 - t_half, -d / 2, -h / 2),
            Vector3D(w / 2 + t_half, d / 2, h / 2),
            self.color
        )

        # 3. Диагональная перемычка
        self._add_angled_beam(
            start_pos=Vector3D(-w / 2, 0, -h / 2 + t),
            end_pos=Vector3D(w / 2, 0, h / 2 - t),
            thickness=t,
            color=self.color
        )

    def _add_angled_beam(self, start_pos, end_pos, thickness, color):
        """Добавляет наклонную балку с треугольниками и рёбрами"""
        # Рассчитываем направление и длину балки
        direction = end_pos - start_pos
        length = direction.length()
        if length < 1e-6:
            return

        # Нормализуем вектор направления
        dir_normalized = direction.normalized()

        # Создаём локальную систему координат
        local_z = dir_normalized
        local_x = Vector3D(1, 0, 0) if abs(local_z.y) > 1e-6 else Vector3D(0, 1, 0)
        local_y = local_z.cross(local_x).normalized()
        local_x = local_y.cross(local_z).normalized()

        # Параметры балки
        half_thickness = thickness / 2
        offsets = [
            (-half_thickness, -half_thickness, 0),
            (half_thickness, -half_thickness, 0),
            (half_thickness, half_thickness, 0),
            (-half_thickness, half_thickness, 0),
            (-half_thickness, -half_thickness, length),
            (half_thickness, -half_thickness, length),
            (half_thickness, half_thickness, length),
            (-half_thickness, half_thickness, length)
        ]

        # Создаём вершины
        vertices = []
        for dx, dy, dz in offsets:
            x = start_pos.x + dx * local_x.x + dy * local_y.x + dz * local_z.x
            y = start_pos.y + dx * local_x.y + dy * local_y.y + dz * local_z.y
            z = start_pos.z + dx * local_x.z + dy * local_y.z + dz * local_z.z
            vertices.append(Vector3D(x, y, z))

        # Добавляем вершины в общий список
        v_start_idx = len(self.vertices)
        for v in vertices:
            self.vertices.append(v)

        # Добавляем треугольники (6 граней куба)
        faces = [
            [0, 1, 2], [0, 2, 3],  # Передняя грань
            [4, 5, 6], [4, 6, 7],  # Задняя грань
            [0, 4, 5], [0, 5, 1],  # Нижняя грань
            [1, 5, 6], [1, 6, 2],  # Правая грань
            [2, 6, 7], [2, 7, 3],  # Верхняя грань
            [3, 7, 4], [3, 4, 0]  # Левая грань
        ]

        for face in faces:
            triangle = Triangle(
                vertices[face[0]],
                vertices[face[1]],
                vertices[face[2]],
                color
            )
            triangle.face_type = "external"
            self.triangles.append(triangle)

        # Добавляем рёбра для каркаса
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),  # Переднее кольцо
            (4, 5), (5, 6), (6, 7), (7, 4),  # Заднее кольцо
            (0, 4), (1, 5), (2, 6), (3, 7)  # Соединительные рёбра
        ]
        for e in edges:
            self.edges.append((v_start_idx + e[0], v_start_idx + e[1]))

    def _get_rotation_between(self, v1, v2):
        """Добавляем этот метод ВНУТРЬ класса Letter3D"""
        v1 = v1.normalized()
        v2 = v2.normalized()

        dot = v1.dot(v2)
        if abs(dot + 1.0) < 1e-6:
            return Matrix4x4.rotation_around_x(180)

        angle = math.acos(dot)
        axis = v1.cross(v2).normalized()

        return Matrix4x4.rotation_from_axis_angle(axis, math.degrees(angle))

    def _add_box_with_triangles(self, min_point, max_point, color):
        """Добавляет параллелепипед с правильным заполнением треугольниками"""
        # Сохраняем текущий индекс вершины для создания граней
        v_offset = len(self.vertices)

        # Передняя грань (y = min_y)
        self.vertices.append(Vector3D(min_point.x, min_point.y, min_point.z))  # 0: левый нижний
        self.vertices.append(Vector3D(max_point.x, min_point.y, min_point.z))  # 1: правый нижний
        self.vertices.append(Vector3D(max_point.x, min_point.y, max_point.z))  # 2: правый верхний
        self.vertices.append(Vector3D(min_point.x, min_point.y, max_point.z))  # 3: левый верхний

        # Задняя грань (y = max_y)
        self.vertices.append(Vector3D(min_point.x, max_point.y, min_point.z))  # 4: левый нижний
        self.vertices.append(Vector3D(max_point.x, max_point.y, min_point.z))  # 5: правый нижний
        self.vertices.append(Vector3D(max_point.x, max_point.y, max_point.z))  # 6: правый верхний
        self.vertices.append(Vector3D(min_point.x, max_point.y, max_point.z))  # 7: левый верхний

        # Добавляем рёбра для каркасного отображения
        # Передняя грань
        self.edges.append((v_offset + 0, v_offset + 1))
        self.edges.append((v_offset + 1, v_offset + 2))
        self.edges.append((v_offset + 2, v_offset + 3))
        self.edges.append((v_offset + 3, v_offset + 0))

        # Задняя грань
        self.edges.append((v_offset + 4, v_offset + 5))
        self.edges.append((v_offset + 5, v_offset + 6))
        self.edges.append((v_offset + 6, v_offset + 7))
        self.edges.append((v_offset + 7, v_offset + 4))

        # Соединения между гранями
        self.edges.append((v_offset + 0, v_offset + 4))
        self.edges.append((v_offset + 1, v_offset + 5))
        self.edges.append((v_offset + 2, v_offset + 6))
        self.edges.append((v_offset + 3, v_offset + 7))

        # Добавляем треугольники для закрашивания
        # Создаем треугольники с правильным порядком вершин для определения внешних граней

        # Передняя грань (2 треугольника) - внешняя
        triangle1 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 1],
            self.vertices[v_offset + 2],
            color
        )
        triangle1.face_type = "external"
        self.triangles.append(triangle1)

        triangle2 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 2],
            self.vertices[v_offset + 3],
            color
        )
        triangle2.face_type = "external"
        self.triangles.append(triangle2)

        # Задняя грань (2 треугольника) - внешняя
        triangle3 = Triangle(
            self.vertices[v_offset + 4],
            self.vertices[v_offset + 6],
            self.vertices[v_offset + 5],
            color
        )
        triangle3.face_type = "external"
        self.triangles.append(triangle3)

        triangle4 = Triangle(
            self.vertices[v_offset + 4],
            self.vertices[v_offset + 7],
            self.vertices[v_offset + 6],
            color
        )
        triangle4.face_type = "external"
        self.triangles.append(triangle4)

        # Верхняя грань (2 треугольника) - внешняя
        triangle5 = Triangle(
            self.vertices[v_offset + 3],
            self.vertices[v_offset + 2],
            self.vertices[v_offset + 6],
            color
        )
        triangle5.face_type = "external"
        self.triangles.append(triangle5)

        triangle6 = Triangle(
            self.vertices[v_offset + 3],
            self.vertices[v_offset + 6],
            self.vertices[v_offset + 7],
            color
        )
        triangle6.face_type = "external"
        self.triangles.append(triangle6)

        # Нижняя грань (2 треугольника) - внешняя
        triangle7 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 5],
            self.vertices[v_offset + 1],
            color
        )
        triangle7.face_type = "external"
        self.triangles.append(triangle7)

        triangle8 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 4],
            self.vertices[v_offset + 5],
            color
        )
        triangle8.face_type = "external"
        self.triangles.append(triangle8)

        # Левая грань (2 треугольника) - внешняя
        triangle9 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 3],
            self.vertices[v_offset + 7],
            color
        )
        triangle9.face_type = "external"
        self.triangles.append(triangle9)

        triangle10 = Triangle(
            self.vertices[v_offset + 0],
            self.vertices[v_offset + 7],
            self.vertices[v_offset + 4],
            color
        )
        triangle10.face_type = "external"
        self.triangles.append(triangle10)

        # Правая грань (2 треугольника) - внешняя
        triangle11 = Triangle(
            self.vertices[v_offset + 1],
            self.vertices[v_offset + 5],
            self.vertices[v_offset + 6],
            color
        )
        triangle11.face_type = "external"
        self.triangles.append(triangle11)

        triangle12 = Triangle(
            self.vertices[v_offset + 1],
            self.vertices[v_offset + 6],
            self.vertices[v_offset + 2],
            color
        )
        triangle12.face_type = "external"
        self.triangles.append(triangle12)

    def _add_smooth_arc_segment(self, front_center, back_center, radius, thickness, start_angle, end_angle, color):
        """Добавляет сегмент арки с улучшенным заполнением треугольников для плавного закрашивания"""
        # Создаем внутренний и внешний радиусы
        inner_radius = radius - thickness / 2
        outer_radius = radius + thickness / 2

        # Массивы для хранения индексов вершин
        vertices_front_inner = []
        vertices_front_outer = []
        vertices_back_inner = []
        vertices_back_outer = []

        # Вычисляем вершины дуги
        for i in range(self.segments + 1):
            # Интерполируем угол от начального до конечного
            angle = start_angle + (end_angle - start_angle) * (i / self.segments)
            angle_rad = math.radians(angle)

            # Вычисляем позицию на окружности
            cos_a = math.cos(angle_rad)
            sin_a = math.sin(angle_rad)

            # Передняя внутренняя точка
            x_inner = front_center.x + inner_radius * cos_a
            y_inner = front_center.y
            z_inner = front_center.z + inner_radius * sin_a
            vertices_front_inner.append(len(self.vertices))
            self.vertices.append(Vector3D(x_inner, y_inner, z_inner))

            # Передняя внешняя точка
            x_outer = front_center.x + outer_radius * cos_a
            y_outer = front_center.y
            z_outer = front_center.z + outer_radius * sin_a
            vertices_front_outer.append(len(self.vertices))
            self.vertices.append(Vector3D(x_outer, y_outer, z_outer))

            # Задняя внутренняя точка
            vertices_back_inner.append(len(self.vertices))
            self.vertices.append(Vector3D(x_inner, back_center.y, z_inner))

            # Задняя внешняя точка
            vertices_back_outer.append(len(self.vertices))
            self.vertices.append(Vector3D(x_outer, back_center.y, z_outer))

        # Создаем треугольники и рёбра
        for i in range(self.segments):
            # Передняя грань (два треугольника) - внешняя
            front_triangle1 = Triangle(
                self.vertices[vertices_front_inner[i]],
                self.vertices[vertices_front_outer[i]],
                self.vertices[vertices_front_outer[i + 1]],
                color
            )
            front_triangle1.face_type = "external"
            self.triangles.append(front_triangle1)

            front_triangle2 = Triangle(
                self.vertices[vertices_front_inner[i]],
                self.vertices[vertices_front_outer[i + 1]],
                self.vertices[vertices_front_inner[i + 1]],
                color
            )
            front_triangle2.face_type = "external"
            self.triangles.append(front_triangle2)

            # Задняя грань (два треугольника) - внешняя
            back_triangle1 = Triangle(
                self.vertices[vertices_back_inner[i]],
                self.vertices[vertices_back_outer[i + 1]],
                self.vertices[vertices_back_outer[i]],
                color
            )
            back_triangle1.face_type = "external"
            self.triangles.append(back_triangle1)

            back_triangle2 = Triangle(
                self.vertices[vertices_back_inner[i]],
                self.vertices[vertices_back_inner[i + 1]],
                self.vertices[vertices_back_outer[i + 1]],
                color
            )
            back_triangle2.face_type = "external"
            self.triangles.append(back_triangle2)

            # Внешняя грань (два треугольника) - внешняя
            outer_triangle1 = Triangle(
                self.vertices[vertices_front_outer[i]],
                self.vertices[vertices_back_outer[i]],
                self.vertices[vertices_back_outer[i + 1]],
                color
            )
            outer_triangle1.face_type = "external"
            self.triangles.append(outer_triangle1)

            outer_triangle2 = Triangle(
                self.vertices[vertices_front_outer[i]],
                self.vertices[vertices_back_outer[i + 1]],
                self.vertices[vertices_front_outer[i + 1]],
                color
            )
            outer_triangle2.face_type = "external"
            self.triangles.append(outer_triangle2)

            # Внутренняя грань (два треугольника) - внешняя
            inner_triangle1 = Triangle(
                self.vertices[vertices_front_inner[i]],
                self.vertices[vertices_back_inner[i + 1]],
                self.vertices[vertices_back_inner[i]],
                color
            )
            inner_triangle1.face_type = "external"
            self.triangles.append(inner_triangle1)

            inner_triangle2 = Triangle(
                self.vertices[vertices_front_inner[i]],
                self.vertices[vertices_front_inner[i + 1]],
                self.vertices[vertices_back_inner[i + 1]],
                color
            )
            inner_triangle2.face_type = "external"
            self.triangles.append(inner_triangle2)

            # Добавляем рёбра для каркасного режима
            self.edges.append((vertices_front_inner[i], vertices_front_inner[i + 1]))
            self.edges.append((vertices_front_outer[i], vertices_front_outer[i + 1]))
            self.edges.append((vertices_back_inner[i], vertices_back_inner[i + 1]))
            self.edges.append((vertices_back_outer[i], vertices_back_outer[i + 1]))

            # Соединяющие рёбра между передней и задней гранями (боковые грани)
            # Добавляем их для всех сегментов, чтобы обеспечить полное заполнение
            self.edges.append((vertices_front_inner[i], vertices_back_inner[i]))
            self.edges.append((vertices_front_outer[i], vertices_back_outer[i]))

            # Радиальные рёбра для лучшей визуализации
            if i % 2 == 0:  # Добавляем больше радиальных рёбер для плавности
                self.edges.append((vertices_front_inner[i], vertices_front_outer[i]))
                self.edges.append((vertices_back_inner[i], vertices_back_outer[i]))

        # Добавляем последние соединяющие рёбра для замыкания формы
        last_idx = self.segments
        self.edges.append((vertices_front_inner[last_idx], vertices_back_inner[last_idx]))
        self.edges.append((vertices_front_outer[last_idx], vertices_back_outer[last_idx]))

        # Добавляем закрывающие треугольники на концах дуги (крышки)

        # Вычисляем нормали для крышек
        start_angle_rad = math.radians(start_angle)
        end_angle_rad = math.radians(end_angle)

        # Нормаль для начальной крышки - направлена в сторону, противоположную началу дуги
        start_normal_x = -math.cos(start_angle_rad)
        start_normal_z = -math.sin(start_angle_rad)

        # Нормаль для конечной крышки - направлена в сторону конца дуги
        end_normal_x = math.cos(end_angle_rad)
        end_normal_z = math.sin(end_angle_rad)

        # Начальная крышка (соединяет внутренний и внешний радиусы на начале дуги)
        start_front_triangle = Triangle(
            self.vertices[vertices_front_inner[0]],
            self.vertices[vertices_front_outer[0]],
            self.vertices[vertices_back_inner[0]],
            color
        )
        start_front_triangle.face_type = "external"
        start_front_triangle.normal = Vector3D(start_normal_x, 0, start_normal_z)  # Устанавливаем нормаль вручную
        self.triangles.append(start_front_triangle)

        start_back_triangle = Triangle(
            self.vertices[vertices_back_inner[0]],
            self.vertices[vertices_front_outer[0]],
            self.vertices[vertices_back_outer[0]],
            color
        )
        start_back_triangle.face_type = "external"
        start_back_triangle.normal = Vector3D(start_normal_x, 0, start_normal_z)  # Устанавливаем нормаль вручную
        self.triangles.append(start_back_triangle)

        # Добавляем рёбра для каркасного отображения начальной крышки
        self.edges.append((vertices_front_inner[0], vertices_front_outer[0]))
        self.edges.append((vertices_back_inner[0], vertices_back_outer[0]))

        # Конечная крышка (соединяет внутренний и внешний радиусы на конце дуги)
        end_idx = self.segments

        end_front_triangle = Triangle(
            self.vertices[vertices_front_inner[end_idx]],
            self.vertices[vertices_back_inner[end_idx]],
            self.vertices[vertices_front_outer[end_idx]],
            color
        )
        end_front_triangle.face_type = "external"
        end_front_triangle.normal = Vector3D(end_normal_x, 0, end_normal_z)  # Устанавливаем нормаль вручную
        self.triangles.append(end_front_triangle)

        end_back_triangle = Triangle(
            self.vertices[vertices_back_inner[end_idx]],
            self.vertices[vertices_back_outer[end_idx]],
            self.vertices[vertices_front_outer[end_idx]],
            color
        )
        end_back_triangle.face_type = "external"
        end_back_triangle.normal = Vector3D(end_normal_x, 0, end_normal_z)  # Устанавливаем нормаль вручную
        self.triangles.append(end_back_triangle)

        # Добавляем рёбра для каркасного отображения конечной крышки
        self.edges.append((vertices_front_inner[end_idx], vertices_front_outer[end_idx]))
        self.edges.append((vertices_back_inner[end_idx], vertices_back_outer[end_idx]))

    def set_dimensions(self, width, height, depth):
        self.width = width
        self.height = height
        self.depth = depth
        self.update_geometry()

    def update_transform(self):
        # Создаем матрицы трансформации
        self.transform_matrix = Matrix4x4.identity()

        # Порядок применения трансформаций для вращения относительно мировых координат:
        # 1. Применяем перемещение
        translation_matrix = Matrix4x4.translate(self.position.x, self.position.y, self.position.z)

        # 2. Применяем вращения относительно мировых осей
        rotation_x = Matrix4x4.rotation_around_x(self.rotation.x)
        rotation_y = Matrix4x4.rotation_around_y(self.rotation.y)
        rotation_z = Matrix4x4.rotation_around_z(self.rotation.z)

        # 3. Применяем отражения
        reflection_matrix = Matrix4x4.identity()
        if self.x_flipped:
            reflection_matrix = reflection_matrix @ Matrix4x4.reflection_x()
        if self.y_flipped:
            reflection_matrix = reflection_matrix @ Matrix4x4.reflection_y()
        if self.z_flipped:
            reflection_matrix = reflection_matrix @ Matrix4x4.reflection_z()

        # 4. Применяем масштабирование
        scale_matrix = Matrix4x4.scale(self.scale_factors.x, self.scale_factors.y, self.scale_factors.z)

        # Объединяем все трансформации в правильном порядке
        # Для вращения относительно мировых координат сначала применяем масштабирование и отражение к объекту,
        # затем вращаем относительно мировых осей, и в конце перемещаем
        self.transform_matrix = translation_matrix @ rotation_z @ rotation_y @ rotation_x @ reflection_matrix @ scale_matrix

    def flip_x(self):
        self.x_flipped = not self.x_flipped
        self.update_transform()

    def flip_y(self):
        self.y_flipped = not self.y_flipped
        self.update_transform()

    def flip_z(self):
        self.z_flipped = not self.z_flipped
        self.update_transform()