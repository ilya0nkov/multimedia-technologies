import math
import numpy as np
from PySide6.QtGui import QColor, QImage
from vector3d import Vector3D


class ZBuffer:
    def __init__(self, width, height):
        """Инициализация Z-буфера"""
        self.width = width
        self.height = height
        # Используем 1.0 для первоначальной инициализации z-буфера (дальняя плоскость)
        self.buffer = np.ones((height, width), dtype=np.float64)
        self.color_buffer = np.zeros((height, width, 4), dtype=np.uint8)  # Цветовой буфер (RGBA)

    def clear_buffer(self):
        """Очистка Z-буфера и цветового буфера"""
        self.buffer.fill(1.0)  # Заполняем 1.0 (дальняя плоскость в NDC)
        self.color_buffer.fill(0)

    def resize(self, width, height):
        """Изменение размера буферов"""
        self.width = width
        self.height = height
        self.buffer = np.ones((height, width), dtype=np.float64)
        self.color_buffer = np.zeros((height, width, 4), dtype=np.uint8)

    def set_pixel(self, x, y, z, color):
        """Устанавливает пиксель с учетом Z-буфера"""
        # Проверяем, находится ли пиксель в пределах буфера
        if 0 <= x < self.width and 0 <= y < self.height:
            # Если z-координата меньше, чем хранящаяся в буфере, значит пиксель ближе к камере
            # z должен быть в диапазоне [0, 1], где 0 ближе к камере, а 1 дальше
            if z < self.buffer[y, x]:
                # Обновляем Z-буфер
                self.buffer[y, x] = z

                # Обновляем цветовой буфер с полной непрозрачностью для объемного эффекта
                self.color_buffer[y, x] = [color.red(), color.green(), color.blue(), 255]
                return True
        return False

    def fill_triangle(self, triangle, screen_coords, colors):
        """Закрашивание треугольника с использованием Z-буфера и попиксельного сканирования"""
        # Получаем вершины треугольника и их z-координаты
        v0, v1, v2 = screen_coords
        z0, z1, z2 = v0[2], v1[2], v2[2]  # Z-координаты в NDC

        # Проверка вырожденного треугольника (с нулевой площадью)
        if (v0[0] == v1[0] and v0[1] == v1[1]) or (v0[0] == v2[0] and v0[1] == v2[1]) or (
                v1[0] == v2[0] and v1[1] == v2[1]):
            return  # Пропускаем вырожденные треугольники

        # Проверяем, полностью ли треугольник перед или за плоскостью отсечения
        if (z0 > 1.0 and z1 > 1.0 and z2 > 1.0) or (z0 < -1.0 and z1 < -1.0 and z2 < -1.0):
            return  # За пределами области видимости

        # Находим границы треугольника на экране
        min_x = max(0, int(min(v0[0], v1[0], v2[0])))
        max_x = min(self.width - 1, int(max(v0[0], v1[0], v2[0])))
        min_y = max(0, int(min(v0[1], v1[1], v2[1])))
        max_y = min(self.height - 1, int(max(v0[1], v1[1], v2[1])))

        # Если треугольник находится за пределами экрана, пропускаем его
        if max_x < min_x or max_y < min_y:
            return

        # Извлекаем координаты вершин для удобства
        v0_x, v0_y = v0[0], v0[1]
        v1_x, v1_y = v1[0], v1[1]
        v2_x, v2_y = v2[0], v2[1]

        # Вычисляем площадь треугольника для барицентрических координат
        area = (v1_x - v0_x) * (v2_y - v0_y) - (v2_x - v0_x) * (v1_y - v0_y)

        # Если площадь слишком мала, пропускаем треугольник
        if abs(area) < 1e-6:
            return

        inv_area = 1.0 / area

        # Проходим по всем пикселям в ограничивающем прямоугольнике
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                # Вычисляем барицентрические координаты пикселя
                w0 = ((v1_x - x) * (v2_y - y) - (v2_x - x) * (v1_y - y)) * inv_area
                w1 = ((v2_x - x) * (v0_y - y) - (v0_x - x) * (v2_y - y)) * inv_area
                w2 = 1.0 - w0 - w1

                # Если точка внутри треугольника
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    # Интерполируем z-координату с перспективной коррекцией
                    # Используем линейную интерполяцию для w/z вместо z
                    if z0 != 0 and z1 != 0 and z2 != 0:
                        # Используем 1/z для перспективно-корректной интерполяции
                        inv_z0 = 1.0 / z0
                        inv_z1 = 1.0 / z1
                        inv_z2 = 1.0 / z2

                        # Интерполируем обратные значения z
                        interpolated_inv_z = w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2

                        # Восстанавливаем значение z
                        if abs(interpolated_inv_z) > 1e-6:
                            z = 1.0 / interpolated_inv_z
                        else:
                            z = w0 * z0 + w1 * z1 + w2 * z2
                    else:
                        # Линейная интерполяция для случаев с нулевыми z
                        z = w0 * z0 + w1 * z1 + w2 * z2

                    # Преобразуем координату z из диапазона [-1, 1] в [0, 1] для z-буфера
                    buffer_z = (z + 1.0) / 2.0

                    # Проверка, что z находится в диапазоне [0, 1]
                    buffer_z = max(0.0, min(1.0, buffer_z))

                    # Если пиксель ближе текущего в z-буфере
                    if buffer_z < self.buffer[y, x]:
                        # Интерполируем цвет
                        color0, color1, color2 = colors

                        if color0 == color1 and color1 == color2:
                            # Оптимизация для одноцветных треугольников
                            final_color = color0
                        else:
                            # Интерполируем цвет с учетом перспективы
                            if z0 != 0 and z1 != 0 and z2 != 0:
                                # Перспективно-корректная интерполяция цвета
                                # w_i/z_i нормализованные для данной точки
                                w0_perspective = w0 * inv_z0 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)
                                w1_perspective = w1 * inv_z1 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)
                                w2_perspective = w2 * inv_z2 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)

                                r = int(
                                    w0_perspective * color0.red() + w1_perspective * color1.red() + w2_perspective * color2.red())
                                g = int(
                                    w0_perspective * color0.green() + w1_perspective * color1.green() + w2_perspective * color2.green())
                                b = int(
                                    w0_perspective * color0.blue() + w1_perspective * color1.blue() + w2_perspective * color2.blue())
                            else:
                                # Линейная интерполяция цвета, если есть нулевые z
                                r = int(w0 * color0.red() + w1 * color1.red() + w2 * color2.red())
                                g = int(w0 * color0.green() + w1 * color1.green() + w2 * color2.green())
                                b = int(w0 * color0.blue() + w1 * color1.blue() + w2 * color2.blue())

                            # Ограничиваем значения цветов
                            r = max(0, min(255, r))
                            g = max(0, min(255, g))
                            b = max(0, min(255, b))

                            final_color = QColor(r, g, b, 255)  # Полная непрозрачность

                        # Устанавливаем пиксель в буфер
                        self.buffer[y, x] = buffer_z
                        self.color_buffer[y, x] = [final_color.red(), final_color.green(), final_color.blue(), 255]

    def fill_triangle_phong(self, triangle, screen_coords, base_color, light_position, camera_position,
                            light_color=None):
        """Закрашивание треугольника с моделью освещения Фонга и попиксельным расчетом освещения"""
        # Получаем вершины треугольника и их z-координаты
        v0, v1, v2 = screen_coords
        z0, z1, z2 = v0[2], v1[2], v2[2]  # Z-координаты в NDC

        # Проверка вырожденного треугольника
        if (v0[0] == v1[0] and v0[1] == v1[1]) or (v0[0] == v2[0] and v0[1] == v2[1]) or (
                v1[0] == v2[0] and v1[1] == v2[1]):
            return

        # Проверяем, полностью ли треугольник перед или за плоскостью отсечения
        if (z0 > 1.0 and z1 > 1.0 and z2 > 1.0) or (z0 < -1.0 and z1 < -1.0 and z2 < -1.0):
            return  # За пределами области видимости

        # Находим границы треугольника на экране
        min_x = max(0, int(min(v0[0], v1[0], v2[0])))
        max_x = min(self.width - 1, int(max(v0[0], v1[0], v2[0])))
        min_y = max(0, int(min(v0[1], v1[1], v2[1])))
        max_y = min(self.height - 1, int(max(v0[1], v1[1], v2[1])))

        # Если треугольник находится за пределами экрана, пропускаем его
        if max_x < min_x or max_y < min_y:
            return

        # Вычисляем нормали вершин, если еще не вычислены
        if triangle.vertex_normals[0] is None:
            triangle.calculate_vertex_normals()

        # Извлекаем нормали вершин
        n0, n1, n2 = triangle.vertex_normals

        # Извлекаем координаты вершин для удобства
        v0_x, v0_y = v0[0], v0[1]
        v1_x, v1_y = v1[0], v1[1]
        v2_x, v2_y = v2[0], v2[1]

        # Вычисляем площадь треугольника
        area = (v1_x - v0_x) * (v2_y - v0_y) - (v2_x - v0_x) * (v1_y - v0_y)

        # Если площадь слишком мала, пропускаем треугольник
        if abs(area) < 1e-6:
            return

        inv_area = 1.0 / area

        # Заранее получаем мировые координаты вершин
        world_v0 = triangle.vertices[0]
        world_v1 = triangle.vertices[1]
        world_v2 = triangle.vertices[2]

        # Заранее подготовим вектор к камере от вершин для оптимизации
        view_dir0 = Vector3D(
            camera_position.x - world_v0.x,
            camera_position.y - world_v0.y,
            camera_position.z - world_v0.z
        )
        view_dir1 = Vector3D(
            camera_position.x - world_v1.x,
            camera_position.y - world_v1.y,
            camera_position.z - world_v1.z
        )
        view_dir2 = Vector3D(
            camera_position.x - world_v2.x,
            camera_position.y - world_v2.y,
            camera_position.z - world_v2.z
        )

        # Нормализуем векторы взгляда
        self._normalize_vector(view_dir0)
        self._normalize_vector(view_dir1)
        self._normalize_vector(view_dir2)

        # Заранее подготовим векторы света для вершин
        light_dir0 = Vector3D(
            light_position.x - world_v0.x,
            light_position.y - world_v0.y,
            light_position.z - world_v0.z
        )
        light_dir1 = Vector3D(
            light_position.x - world_v1.x,
            light_position.y - world_v1.y,
            light_position.z - world_v1.z
        )
        light_dir2 = Vector3D(
            light_position.x - world_v2.x,
            light_position.y - world_v2.y,
            light_position.z - world_v2.z
        )

        # Нормализуем векторы света
        self._normalize_vector(light_dir0)
        self._normalize_vector(light_dir1)
        self._normalize_vector(light_dir2)

        # Фоновое освещение (амбиентная составляющая)
        ambient = 0.2

        # Коэффициенты для разных компонентов освещения
        diffuse_factor = 0.7
        specular_factor = 0.4
        specular_power = 30  # Степень для зеркального блеска

        # Проходим по всем пикселям в ограничивающем прямоугольнике
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                # Вычисляем барицентрические координаты пикселя
                w0 = ((v1_x - x) * (v2_y - y) - (v2_x - x) * (v1_y - y)) * inv_area
                w1 = ((v2_x - x) * (v0_y - y) - (v0_x - x) * (v2_y - y)) * inv_area
                w2 = 1.0 - w0 - w1

                # Если точка внутри треугольника
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    # Интерполируем z-координату с перспективной коррекцией
                    if z0 != 0 and z1 != 0 and z2 != 0:
                        # Используем 1/z для перспективно-корректной интерполяции
                        inv_z0 = 1.0 / z0
                        inv_z1 = 1.0 / z1
                        inv_z2 = 1.0 / z2

                        # Интерполируем обратные значения z
                        interpolated_inv_z = w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2

                        # Восстанавливаем значение z
                        if abs(interpolated_inv_z) > 1e-6:
                            z = 1.0 / interpolated_inv_z
                        else:
                            z = w0 * z0 + w1 * z1 + w2 * z2
                    else:
                        # Линейная интерполяция для случаев с нулевыми z
                        z = w0 * z0 + w1 * z1 + w2 * z2

                    # Преобразуем z из диапазона [-1, 1] в [0, 1] для z-буфера
                    buffer_z = (z + 1.0) / 2.0

                    # Проверка, что z находится в диапазоне [0, 1]
                    buffer_z = max(0.0, min(1.0, buffer_z))

                    # Если пиксель ближе текущего в z-буфере
                    if buffer_z < self.buffer[y, x]:
                        # Запоминаем глубину текущего пикселя
                        self.buffer[y, x] = buffer_z

                        # Рассчитываем перспективно-корректные веса для интерполяции атрибутов
                        if z0 != 0 and z1 != 0 and z2 != 0:
                            # Перспективно-корректная интерполяция
                            # w_i/z_i нормализованные для данной точки
                            w0_perspective = w0 * inv_z0 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)
                            w1_perspective = w1 * inv_z1 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)
                            w2_perspective = w2 * inv_z2 / (w0 * inv_z0 + w1 * inv_z1 + w2 * inv_z2)

                            # Интерполируем нормаль с перспективной коррекцией
                            nx = w0_perspective * n0.x + w1_perspective * n1.x + w2_perspective * n2.x
                            ny = w0_perspective * n0.y + w1_perspective * n1.y + w2_perspective * n2.y
                            nz = w0_perspective * n0.z + w1_perspective * n1.z + w2_perspective * n2.z

                            # Интерполируем вектор взгляда
                            view_x = w0_perspective * view_dir0.x + w1_perspective * view_dir1.x + w2_perspective * view_dir2.x
                            view_y = w0_perspective * view_dir0.y + w1_perspective * view_dir1.y + w2_perspective * view_dir2.y
                            view_z = w0_perspective * view_dir0.z + w1_perspective * view_dir1.z + w2_perspective * view_dir2.z

                            # Интерполируем вектор света
                            light_x = w0_perspective * light_dir0.x + w1_perspective * light_dir1.x + w2_perspective * light_dir2.x
                            light_y = w0_perspective * light_dir0.y + w1_perspective * light_dir1.y + w2_perspective * light_dir2.y
                            light_z = w0_perspective * light_dir0.z + w1_perspective * light_dir1.z + w2_perspective * light_dir2.z
                        else:
                            # Используем обычную линейную интерполяцию
                            nx = w0 * n0.x + w1 * n1.x + w2 * n2.x
                            ny = w0 * n0.y + w1 * n1.y + w2 * n2.y
                            nz = w0 * n0.z + w1 * n1.z + w2 * n2.z

                            view_x = w0 * view_dir0.x + w1 * view_dir1.x + w2 * view_dir2.x
                            view_y = w0 * view_dir0.y + w1 * view_dir1.y + w2 * view_dir2.y
                            view_z = w0 * view_dir0.z + w1 * view_dir1.z + w2 * view_dir2.z

                            light_x = w0 * light_dir0.x + w1 * light_dir1.x + w2 * light_dir2.x
                            light_y = w0 * light_dir0.y + w1 * light_dir1.y + w2 * light_dir2.y
                            light_z = w0 * light_dir0.z + w1 * light_dir1.z + w2 * light_dir2.z

                        # Нормализуем интерполированную нормаль
                        n_length = math.sqrt(nx * nx + ny * ny + nz * nz)
                        if n_length > 1e-6:
                            nx /= n_length
                            ny /= n_length
                            nz /= n_length

                        # Нормализуем интерполированный вектор взгляда
                        view_length = math.sqrt(view_x * view_x + view_y * view_y + view_z * view_z)
                        if view_length > 1e-6:
                            view_x /= view_length
                            view_y /= view_length
                            view_z /= view_length

                        # Нормализуем интерполированный вектор света
                        light_length = math.sqrt(light_x * light_x + light_y * light_y + light_z * light_z)
                        if light_length > 1e-6:
                            light_x /= light_length
                            light_y /= light_length
                            light_z /= light_length

                        # Вычисляем скалярное произведение нормали и вектора взгляда
                        # для определения, является ли эта точка "лицевой" или "обратной" стороной
                        view_dot = nx * view_x + ny * view_y + nz * view_z

                        # Если мы смотрим на обратную сторону треугольника, инвертируем нормаль
                        # для правильного расчета освещения с обеих сторон
                        if view_dot < 0:
                            nx = -nx
                            ny = -ny
                            nz = -nz

                        # Вычисляем диффузную составляющую
                        diffuse = max(0, nx * light_x + ny * light_y + nz * light_z)

                        # Вычисляем вектор отражения
                        reflect_coeff = 2.0 * (nx * light_x + ny * light_y + nz * light_z)
                        reflect_x = nx * reflect_coeff - light_x
                        reflect_y = ny * reflect_coeff - light_y
                        reflect_z = nz * reflect_coeff - light_z

                        # Нормализуем вектор отражения
                        reflect_length = math.sqrt(
                            reflect_x * reflect_x + reflect_y * reflect_y + reflect_z * reflect_z)
                        if reflect_length > 1e-6:
                            reflect_x /= reflect_length
                            reflect_y /= reflect_length
                            reflect_z /= reflect_length

                        # Вычисляем зеркальную составляющую
                        specular = max(0,
                                       reflect_x * view_x + reflect_y * view_y + reflect_z * view_z) ** specular_power

                        # Итоговая интенсивность освещения
                        light_intensity = min(1.0, ambient + diffuse * diffuse_factor + specular * specular_factor)

                        # Применяем освещение к базовому цвету
                        if light_color:
                            r = min(255, int(base_color.red() * light_intensity * light_color.red() / 255))
                            g = min(255, int(base_color.green() * light_intensity * light_color.green() / 255))
                            b = min(255, int(base_color.blue() * light_intensity * light_color.blue() / 255))
                        else:
                            r = min(255, int(base_color.red() * light_intensity))
                            g = min(255, int(base_color.green() * light_intensity))
                            b = min(255, int(base_color.blue() * light_intensity))

                        # Устанавливаем пиксель в буфер
                        self.color_buffer[y, x] = [r, g, b, 255]  # Полная непрозрачность

    def _normalize_vector(self, vector):
        """Вспомогательный метод для нормализации вектора"""
        length = math.sqrt(vector.x ** 2 + vector.y ** 2 + vector.z ** 2)
        if length > 1e-6:
            vector.x /= length
            vector.y /= length
            vector.z /= length
        return vector

    def render_to_image(self):
        """Создает QImage из текущего состояния цветового буфера"""
        image = QImage(self.width, self.height, QImage.Format_RGBA8888)

        # Заполняем изображение данными из цветового буфера
        for y in range(self.height):
            for x in range(self.width):
                # Если пиксель не был установлен (имеет бесконечную глубину), он остается прозрачным
                if self.buffer[y, x] < 1.0:  # Проверяем, был ли установлен пиксель (< 1.0 вместо < infinity)
                    c = self.color_buffer[y, x]
                    image.setPixelColor(x, y, QColor(c[0], c[1], c[2], c[3]))
                else:
                    # Полностью прозрачный пиксель для фона
                    image.setPixelColor(x, y, QColor(0, 0, 0, 0))

        return image