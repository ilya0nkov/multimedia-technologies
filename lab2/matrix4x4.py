import math
import numpy as np


class Matrix4x4:
    @staticmethod
    def identity():
        return np.identity(4, dtype=np.float64)

    @staticmethod
    def rotation_around_x(angle_degrees):
        """Вращение вокруг оси X (стандартная матрица вращения)"""
        angle = math.radians(angle_degrees)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        result = Matrix4x4.identity()
        # X-ось неподвижна, изменяются Y и Z
        result[1, 1] = cos_a
        result[1, 2] = -sin_a
        result[2, 1] = sin_a
        result[2, 2] = cos_a

        return result

    @staticmethod
    def rotation_around_y(angle_degrees):
        """Вращение вокруг оси Y (стандартная матрица вращения)"""
        angle = math.radians(angle_degrees)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        result = Matrix4x4.identity()
        # Y-ось неподвижна, изменяются X и Z
        result[0, 0] = cos_a
        result[0, 2] = sin_a
        result[2, 0] = -sin_a
        result[2, 2] = cos_a

        return result

    @staticmethod
    def rotation_around_z(angle_degrees):
        """Вращение вокруг оси Z (стандартная матрица вращения)"""
        angle = math.radians(angle_degrees)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        result = Matrix4x4.identity()
        # Z-ось неподвижна, изменяются X и Y
        result[0, 0] = cos_a
        result[0, 1] = -sin_a
        result[1, 0] = sin_a
        result[1, 1] = cos_a

        return result

    @staticmethod
    def translate(x, y, z):
        result = Matrix4x4.identity()
        result[0, 3] = x
        result[1, 3] = y
        result[2, 3] = z

        return result

    @staticmethod
    def scale(sx, sy, sz):
        result = Matrix4x4.identity()
        result[0, 0] = sx
        result[1, 1] = sy
        result[2, 2] = sz

        return result

    @staticmethod
    def perspective(fov_degrees, aspect_ratio, near, far):
        fov = math.radians(fov_degrees)
        f = 1.0 / math.tan(fov / 2)

        result = np.zeros((4, 4), dtype=np.float64)
        result[0, 0] = f / aspect_ratio
        result[1, 1] = f
        result[2, 2] = (far + near) / (near - far)
        result[2, 3] = (2 * far * near) / (near - far)
        result[3, 2] = -1

        return result

    @staticmethod
    def reflection_x():
        result = Matrix4x4.identity()
        result[0, 0] = -1
        return result

    @staticmethod
    def reflection_y():
        result = Matrix4x4.identity()
        result[1, 1] = -1
        return result

    @staticmethod
    def reflection_z():
        result = Matrix4x4.identity()
        result[2, 2] = -1
        return result

    # Старые методы оставляем для обратной совместимости
    @staticmethod
    def rotation_x(angle_degrees):
        """Совместимость с предыдущей версией"""
        return Matrix4x4.rotation_around_x(angle_degrees)

    @staticmethod
    def rotation_y(angle_degrees):
        """Совместимость с предыдущей версией"""
        return Matrix4x4.rotation_around_y(angle_degrees)

    @staticmethod
    def rotation_z(angle_degrees):
        """Совместимость с предыдущей версией"""
        return Matrix4x4.rotation_around_z(angle_degrees)

    @staticmethod
    def look_at(eye, target, up):
        """Создает матрицу вида, смотрящую из точки eye на точку target с направлением вверх up"""
        # Вычисляем направление взгляда
        z_axis = np.array([eye.x - target.x, eye.y - target.y, eye.z - target.z])
        z_axis = z_axis / np.linalg.norm(z_axis)

        # Вычисляем вектор "вправо"
        up_vec = np.array([up.x, up.y, up.z])
        x_axis = np.cross(up_vec, z_axis)
        x_axis = x_axis / np.linalg.norm(x_axis)

        # Вычисляем новый вектор "вверх"
        y_axis = np.cross(z_axis, x_axis)

        # Создаем матрицу вращения
        rotation = np.identity(4, dtype=np.float64)
        rotation[0, 0:3] = x_axis
        rotation[1, 0:3] = y_axis
        rotation[2, 0:3] = z_axis

        # Создаем матрицу перемещения
        translation = Matrix4x4.translate(-eye.x, -eye.y, -eye.z)

        # Возвращаем результат
        return rotation @ translation

    @staticmethod
    def rotation_from_axis_angle(axis, angle_degrees):
        angle = math.radians(angle_degrees)
        cos = math.cos(angle)
        sin = math.sin(angle)
        c = 1 - cos

        axis = axis.normalized()
        x = axis.x
        y = axis.y
        z = axis.z

        return np.array([
            [x * x * c + cos, x * y * c - z * sin, x * z * c + y * sin, 0],
            [y * x * c + z * sin, y * y * c + cos, y * z * c - x * sin, 0],
            [x * z * c - y * sin, y * z * c + x * sin, z * z * c + cos, 0],
            [0, 0, 0, 1]
        ], dtype=np.float64)