import math
import numpy as np
from vector3d import Vector3D


class Triangle:
    def __init__(self, v1, v2, v3, color=None):
        self.vertices = [v1, v2, v3]
        self.color = color
        self.normal = None  # Для хранения нормали к треугольнику
        self.vertex_normals = [None, None, None]  # Для хранения нормалей в вершинах (для метода Фонга)
        self.vertex_intensity = [None, None, None]  # Для хранения интенсивности освещения в вершинах (для метода Гуро)
        self.face_type = None  # Для идентификации типа грани (внутренняя, внешняя и т.д.)

    def transform(self, matrix):
        result = Triangle(Vector3D(), Vector3D(), Vector3D(), self.color)
        for i in range(3):
            v_homo = np.array([self.vertices[i].x, self.vertices[i].y, self.vertices[i].z, 1.0], dtype=np.float64)
            v_transformed = matrix @ v_homo
            if abs(v_transformed[3]) > 1e-6:
                v_transformed = v_transformed / v_transformed[3]
            result.vertices[i] = Vector3D(v_transformed[0], v_transformed[1], v_transformed[2])

        # Копируем нормаль из исходного треугольника, если она была задана
        if self.normal is not None:
            # Для правильной трансформации нормали используем транспонированную обратную матрицу
            # без учёта перемещения (только вращение и масштабирование)
            # Но для упрощения просто копируем нормаль, предполагая, что нормаль задана в мировом пространстве
            result.normal = Vector3D(self.normal.x, self.normal.y, self.normal.z)

        # Копируем другие свойства треугольника
        result.face_type = self.face_type

        return result

    def calculate_normal(self):
        """Вычисляет нормаль к треугольнику (единичный вектор, перпендикулярный поверхности)"""
        # Если нормаль уже установлена, не вычисляем её заново
        if self.normal is not None:
            return self.normal

        v1 = self.vertices[0]
        v2 = self.vertices[1]
        v3 = self.vertices[2]

        # Вычисляем векторы сторон треугольника
        vector1 = Vector3D(v2.x - v1.x, v2.y - v1.y, v2.z - v1.z)
        vector2 = Vector3D(v3.x - v1.x, v3.y - v1.y, v3.z - v1.z)

        # Вычисляем векторное произведение для нормали
        normal = Vector3D(
            vector1.y * vector2.z - vector1.z * vector2.y,
            vector1.z * vector2.x - vector1.x * vector2.z,
            vector1.x * vector2.y - vector1.y * vector2.x
        )

        # Нормализуем вектор для получения единичной нормали
        length = math.sqrt(normal.x ** 2 + normal.y ** 2 + normal.z ** 2)
        if length > 1e-6:  # Избегаем деления на очень маленькие значения
            normal.x /= length
            normal.y /= length
            normal.z /= length
        else:
            # Если треугольник вырожденный (площадь близка к нулю), устанавливаем произвольную нормаль
            # чтобы предотвратить проблемы отображения
            normal.x = 0
            normal.y = 0
            normal.z = 1

        self.normal = normal
        return normal

    def is_visible(self, camera_position):
        """Определяет видимость треугольника относительно камеры с учетом ориентации и свойств"""
        if self.normal is None:
            self.calculate_normal()

        # Получаем вектор от вершины треугольника к камере
        v_to_camera = Vector3D(
            camera_position.x - self.vertices[0].x,
            camera_position.y - self.vertices[0].y,
            camera_position.z - self.vertices[0].z
        )

        # Нормализуем вектор для более точного скалярного произведения
        v_len = math.sqrt(v_to_camera.x ** 2 + v_to_camera.y ** 2 + v_to_camera.z ** 2)
        if v_len > 1e-6:
            v_to_camera.x /= v_len
            v_to_camera.y /= v_len
            v_to_camera.z /= v_len

        # Вычисляем скалярное произведение нормали и вектора к камере
        # Если скалярное произведение положительное, грань обращена к камере
        dot_product = self.normal.x * v_to_camera.x + self.normal.y * v_to_camera.y + self.normal.z * v_to_camera.z

        # Для внешних граней определяем видимость в зависимости от положения камеры
        if self.face_type == "external":
            # При двусторонней отрисовке считаем все грани видимыми
            # Удаляем проверку dot_product - пусть Z-буфер сам решает, какие треугольники видимы
            return True

        # Пороговое значение для стабильной отрисовки
        visibility_threshold = 1e-4

        # По умолчанию треугольник видим, если его нормаль направлена в сторону камеры
        return dot_product > visibility_threshold

    def get_depth(self):
        """Возвращает среднюю глубину треугольника (расстояние от камеры)"""
        # Простой способ - взять среднее значение Z координат всех вершин
        return (self.vertices[0].z + self.vertices[1].z + self.vertices[2].z) / 3.0

    def calculate_shading(self, light_position, shading_method="flat", camera_position=None, light_color=None):
        """Рассчитывает цвет треугольника на основе освещения"""
        if self.normal is None:
            self.calculate_normal()

        # Направление света (от точки на треугольнике к источнику света)
        center = Vector3D(
            (self.vertices[0].x + self.vertices[1].x + self.vertices[2].x) / 3.0,
            (self.vertices[0].y + self.vertices[1].y + self.vertices[2].y) / 3.0,
            (self.vertices[0].z + self.vertices[1].z + self.vertices[2].z) / 3.0
        )

        light_dir = Vector3D(
            light_position.x - center.x,
            light_position.y - center.y,
            light_position.z - center.z
        )

        # Нормализуем вектор направления света
        light_len = math.sqrt(light_dir.x ** 2 + light_dir.y ** 2 + light_dir.z ** 2)
        if light_len > 1e-6:
            light_dir.x /= light_len
            light_dir.y /= light_len
            light_dir.z /= light_len

        # Вычисляем коэффициент диффузного отражения (косинус угла между нормалью и направлением света)
        diffuse = max(0, self.normal.x * light_dir.x + self.normal.y * light_dir.y + self.normal.z * light_dir.z)

        # Для метода Фонга дополнительно вычисляем отраженный свет и взгляд наблюдателя
        if shading_method == "phong" and camera_position is not None:
            # Вектор отражения света (отраженный луч)
            reflect_coeff = 2.0 * (
                        self.normal.x * light_dir.x + self.normal.y * light_dir.y + self.normal.z * light_dir.z)
            reflect = Vector3D(
                self.normal.x * reflect_coeff - light_dir.x,
                self.normal.y * reflect_coeff - light_dir.y,
                self.normal.z * reflect_coeff - light_dir.z
            )

            # Вектор взгляда (от точки на треугольнике к камере)
            view = Vector3D(
                camera_position.x - center.x,
                camera_position.y - center.y,
                camera_position.z - center.z
            )

            # Нормализуем вектор взгляда
            view_len = math.sqrt(view.x ** 2 + view.y ** 2 + view.z ** 2)
            if view_len > 1e-6:
                view.x /= view_len
                view.y /= view_len
                view.z /= view_len

            # Вычисляем коэффициент зеркального отражения (косинус угла между отраженным лучом и взглядом)
            # Увеличиваем степень для более выраженного блика
            specular = max(0, reflect.x * view.x + reflect.y * view.y + reflect.z * view.z) ** 25

            # Итоговое освещение с улучшенными параметрами для объемного эффекта
            ambient = 0.2  # Фоновое освещение
            diffuse_factor = 0.7  # Увеличиваем для лучшего объемного эффекта
            specular_factor = 0.4  # Увеличиваем для более яркого блика

            light_intensity = min(1.0, ambient + diffuse * diffuse_factor + specular * specular_factor)
        else:
            # Для плоского затенения или затенения Гуро используем только диффузную компоненту
            # с улучшенными параметрами для объемного эффекта
            ambient = 0.2  # Увеличиваем фоновую составляющую
            diffuse_factor = 0.8  # Увеличиваем диффузную составляющую
            light_intensity = min(1.0, ambient + diffuse * diffuse_factor)

        # Возвращаем интенсивность освещения
        return light_intensity

    def calculate_vertex_normals(self):
        """Вычисляет нормали к вершинам для метода Фонга"""
        if self.normal is None:
            self.calculate_normal()

        # Простой случай - просто используем нормаль к грани для всех вершин
        # В реальном сценарии нормали вершин должны быть усреднены по соседним граням
        for i in range(3):
            self.vertex_normals[i] = Vector3D(self.normal.x, self.normal.y, self.normal.z)

    def calculate_vertex_intensity(self, light_position, camera_position=None, light_color=None):
        """Рассчитывает интенсивность освещения в вершинах для метода Гуро"""
        if self.normal is None:
            self.calculate_normal()

        # Если нормали вершин не вычислены, делаем это сейчас
        if self.vertex_normals[0] is None:
            self.calculate_vertex_normals()

        # Для каждой вершины вычисляем освещенность
        for i in range(3):
            vertex = self.vertices[i]
            normal = self.vertex_normals[i]

            # Направление от вершины к источнику света
            light_dir = Vector3D(
                light_position.x - vertex.x,
                light_position.y - vertex.y,
                light_position.z - vertex.z
            )

            # Нормализуем вектор
            light_len = math.sqrt(light_dir.x ** 2 + light_dir.y ** 2 + light_dir.z ** 2)
            if light_len > 1e-6:
                light_dir.x /= light_len
                light_dir.y /= light_len
                light_dir.z /= light_len

            # Косинус угла между нормалью и направлением света (диффузное отражение)
            diffuse = max(0, normal.x * light_dir.x + normal.y * light_dir.y + normal.z * light_dir.z)

            # Для метода Фонга добавляем расчет зеркального отражения
            if camera_position is not None:
                # Вектор отражения света
                reflect_coeff = 2.0 * (normal.x * light_dir.x + normal.y * light_dir.y + normal.z * light_dir.z)
                reflect = Vector3D(
                    normal.x * reflect_coeff - light_dir.x,
                    normal.y * reflect_coeff - light_dir.y,
                    normal.z * reflect_coeff - light_dir.z
                )

                # Вектор от вершины к камере
                view = Vector3D(
                    camera_position.x - vertex.x,
                    camera_position.y - vertex.y,
                    camera_position.z - vertex.z
                )

                # Нормализуем вектор взгляда
                view_len = math.sqrt(view.x ** 2 + view.y ** 2 + view.z ** 2)
                if view_len > 1e-6:
                    view.x /= view_len
                    view.y /= view_len
                    view.z /= view_len

                # Вычисляем зеркальное отражение
                specular = max(0, reflect.x * view.x + reflect.y * view.y + reflect.z * view.z) ** 20

                # Итоговая интенсивность с учетом зеркального отражения
                self.vertex_intensity[i] = min(1.0, 0.2 + diffuse * 0.5 + specular * 0.3)
            else:
                # Итоговая интенсивность только с диффузным отражением
                self.vertex_intensity[i] = min(1.0, 0.2 + diffuse * 0.8)

        return self.vertex_intensity

    def interpolate_intensity(self, barycentric_coords):
        """Интерполирует интенсивность освещения внутри треугольника по барицентрическим координатам"""
        if self.vertex_intensity[0] is None:
            return 1.0  # По умолчанию, если интенсивность не рассчитана

        # Интерполяция по барицентрическим координатам
        w0, w1, w2 = barycentric_coords
        return w0 * self.vertex_intensity[0] + w1 * self.vertex_intensity[1] + w2 * self.vertex_intensity[2]

    def get_interpolated_intensity(self, x, y, screen_coords):
        """Получает интерполированную интенсивность в точке (x,y) экрана по формулам из слайдов"""
        # Распаковываем экранные координаты вершин
        (x1, y1), (x2, y2), (x3, y3) = screen_coords

        # Если интенсивность в вершинах не вычислена, возвращаем значение по умолчанию
        if self.vertex_intensity[0] is None:
            return 1.0

        # Извлекаем интенсивности в вершинах
        i1, i2, i3 = self.vertex_intensity

        # Получаем барицентрические координаты для интерполяции
        w0, w1, w2 = self._barycentric_coords((x1, y1), (x2, y2), (x3, y3), (x, y))

        # Если точка не в треугольнике, возвращаем значение по умолчанию
        if w0 < 0 or w1 < 0 or w2 < 0:
            return 1.0

        # Интерполяция по барицентрическим координатам
        return w0 * i1 + w1 * i2 + w2 * i3

    def _barycentric_coords(self, v0, v1, v2, p):
        """Вычисление барицентрических координат точки p относительно треугольника (v0, v1, v2)"""
        # Конвертируем в float для точности вычислений
        v0 = (float(v0[0]), float(v0[1]))
        v1 = (float(v1[0]), float(v1[1]))
        v2 = (float(v2[0]), float(v2[1]))
        p = (float(p[0]), float(p[1]))

        # Вычисляем векторы
        v0v1 = (v1[0] - v0[0], v1[1] - v0[1])
        v0v2 = (v2[0] - v0[0], v2[1] - v0[1])
        v0p = (p[0] - v0[0], p[1] - v0[1])

        # Вычисляем определители для барицентрических координат
        d00 = v0v1[0] * v0v1[0] + v0v1[1] * v0v1[1]
        d01 = v0v1[0] * v0v2[0] + v0v1[1] * v0v2[1]
        d11 = v0v2[0] * v0v2[0] + v0v2[1] * v0v2[1]
        d20 = v0p[0] * v0v1[0] + v0p[1] * v0v1[1]
        d21 = v0p[0] * v0v2[0] + v0p[1] * v0v2[1]

        # Вычисляем барицентрические координаты
        denom = d00 * d11 - d01 * d01
        # Защита от деления на ноль
        if abs(denom) < 1e-6:
            return (-1, -1, -1)  # Вырожденный треугольник

        v = (d11 * d20 - d01 * d21) / denom
        w = (d00 * d21 - d01 * d20) / denom
        u = 1.0 - v - w

        return (u, v, w)
