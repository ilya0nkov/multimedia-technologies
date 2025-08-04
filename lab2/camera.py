import numpy as np
from vector3d import Vector3D
from matrix4x4 import Matrix4x4


class Camera:
    def __init__(self):
        # Позиция камеры в начальном состоянии
        self.position = Vector3D(0, -500, 0)
        self.target = Vector3D(0, 0, 0)
        # Направление "вверх" для камеры
        self.up = Vector3D(0, 0, 1)
        self.rotation = Vector3D(0, 0, 0)

        self.fov = 60.0
        self.aspect_ratio = 1.0
        self.near = 0.1
        self.far = 1000.0

        self.view_matrix = Matrix4x4.identity()
        self.projection_matrix = Matrix4x4.identity()

    def update_view_matrix(self):
        # Создаем матрицу вращения для камеры относительно мировых координат
        # Порядок вращений: сначала вокруг оси Z, затем Y, затем X
        rot_z = Matrix4x4.rotation_around_z(self.rotation.z)
        rot_y = Matrix4x4.rotation_around_y(self.rotation.y)
        rot_x = Matrix4x4.rotation_around_x(self.rotation.x)

        # Применяем вращения в правильном порядке: Z -> Y -> X
        rot_matrix = rot_z @ rot_y @ rot_x

        # Вычисляем вектор направления взгляда (от позиции камеры к целевой точке)
        direction = Vector3D(-self.position.x, -self.position.y, -self.position.z)

        # Преобразуем позицию камеры с учетом вращений
        pos_vector = np.array([self.position.x, self.position.y, self.position.z, 1.0])
        rotated_pos = rot_matrix @ pos_vector
        rotated_position = Vector3D(rotated_pos[0], rotated_pos[1], rotated_pos[2])

        # Вычисляем новую целевую точку
        target_vector = np.array([self.target.x, self.target.y, self.target.z, 1.0])
        rotated_target = rot_matrix @ target_vector
        rotated_target_position = Vector3D(rotated_target[0], rotated_target[1], rotated_target[2])

        # Используем Look-At матрицу для создания матрицы вида
        # Используем фиксированный вектор "вверх" в мировых координатах (0, 0, 1)
        up_rotated = np.array([self.up.x, self.up.y, self.up.z, 0.0])
        rotated_up = rot_matrix @ up_rotated
        up_vector = Vector3D(rotated_up[0], rotated_up[1], rotated_up[2])

        self.view_matrix = Matrix4x4.look_at(rotated_position, rotated_target_position, up_vector)

    def update_projection_matrix(self):
        self.projection_matrix = Matrix4x4.perspective(self.fov, self.aspect_ratio, self.near, self.far)
