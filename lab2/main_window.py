from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QSlider, QPushButton, QSpinBox,
                               QGroupBox, QComboBox, QTabWidget,
                               QColorDialog)
from PySide6.QtCore import Qt
from letter3d import Letter3D
from canvas3d import Canvas3D


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Буквы О и И - Лабораторная работа №2")
        self.resize(1280, 720)

        # Сначала создаем холст
        self.canvas = Canvas3D()

        # Затем создаем остальные элементы
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # Левый блок
        left_tabs = QTabWidget()
        left_tabs.setTabPosition(QTabWidget.North)

        camera_panel = self.create_camera_panel()
        render_panel = self.create_render_panel()  # Теперь self.canvas доступен

        left_tabs.addTab(camera_panel, "Камера")
        left_tabs.addTab(render_panel, "Отображение")

        # Правая часть
        right_tabs = QTabWidget()
        right_tabs.setTabPosition(QTabWidget.North)
        right_tabs.addTab(self.create_letter_panel(1), "Буква О")
        right_tabs.addTab(self.create_letter_panel(2), "Буква И")

        # Компоновка
        main_layout.addWidget(left_tabs, 1)
        main_layout.addWidget(self.canvas, 3)
        main_layout.addWidget(right_tabs, 1)

        # Настройки размеров
        left_tabs.setMinimumWidth(320)
        right_tabs.setMinimumWidth(320)
        self.canvas.setMinimumWidth(600)

        # Стилизация
        self.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #444; margin-top: 5px; }
            QGroupBox { border: 1px solid gray; margin-top: 10px; }
            QGroupBox::title { subcontrol-origin: margin; padding: 0 5px; }
        """)




    def create_letter_panel(self, letter_index):
        """Создает панель управления для указанной буквы"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Определяем, с какой буквой работаем
        letter_attr = f"letter{letter_index}"
        letter_obj = getattr(self.canvas, letter_attr)
        letter_type = letter_obj.letter_type

        # Группа для параметров буквы
        letter_group = QGroupBox(f"Параметры буквы {letter_type}")
        letter_layout = QVBoxLayout(letter_group)

        # Добавляем выбор цвета буквы через ColorDialog
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Цвет:"))

        # Создаем кнопку для выбора цвета
        color_btn = QPushButton("Выбрать цвет")
        # Устанавливаем текущий цвет как фон кнопки
        color_btn.setStyleSheet(
            f"background-color: rgb({letter_obj.color.red()}, {letter_obj.color.green()}, {letter_obj.color.blue()}); color: white;")
        # Сохраняем ссылку на кнопку, чтобы обновлять ее цвет
        setattr(self, f"color_btn_{letter_index}", color_btn)
        # Подключаем обработчик нажатия
        color_btn.clicked.connect(lambda: self.show_color_picker(letter_index))
        color_layout.addWidget(color_btn)

        letter_layout.addLayout(color_layout)

        # Размеры буквы
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Ширина:"))
        width_spin = QSpinBox()
        width_spin.setRange(10, 300)
        width_spin.setValue(letter_obj.width)
        width_spin.valueChanged.connect(lambda value: self.update_letter_size(letter_index, "width", value))
        size_layout.addWidget(width_spin)
        letter_layout.addLayout(size_layout)

        height_layout = QHBoxLayout()
        height_layout.addWidget(QLabel("Высота:"))
        height_spin = QSpinBox()
        height_spin.setRange(10, 300)
        height_spin.setValue(letter_obj.height)
        height_spin.valueChanged.connect(lambda value: self.update_letter_size(letter_index, "height", value))
        height_layout.addWidget(height_spin)
        letter_layout.addLayout(height_layout)

        depth_layout = QHBoxLayout()
        depth_layout.addWidget(QLabel("Глубина:"))
        depth_spin = QSpinBox()
        depth_spin.setRange(5, 100)
        depth_spin.setValue(letter_obj.depth)
        depth_spin.valueChanged.connect(lambda value: self.update_letter_size(letter_index, "depth", value))
        depth_layout.addWidget(depth_spin)
        letter_layout.addLayout(depth_layout)

        # Кнопка автомасштабирования
        auto_scale_btn = QPushButton("Авто-масштабирование")
        auto_scale_btn.clicked.connect(lambda: self.auto_scale(letter_index))
        letter_layout.addWidget(auto_scale_btn)

        layout.addWidget(letter_group)

        # Группа для вращения
        rotation_group = QGroupBox("Вращение")
        rotation_layout = QVBoxLayout(rotation_group)

        # X-вращение
        rotation_layout.addWidget(QLabel("Вокруг оси X:"))
        x_rot_slider = QSlider(Qt.Horizontal)
        x_rot_slider.setRange(0, 360)
        x_rot_slider.setValue(int(letter_obj.rotation.x))
        x_rot_slider.valueChanged.connect(lambda value: self.rotate_letter(letter_index, "x", value))
        setattr(self, f"x_rot_slider_{letter_index}", x_rot_slider)
        rotation_layout.addWidget(x_rot_slider)

        # Y-вращение
        rotation_layout.addWidget(QLabel("Вокруг оси Y:"))
        y_rot_slider = QSlider(Qt.Horizontal)
        y_rot_slider.setRange(0, 360)
        y_rot_slider.setValue(int(letter_obj.rotation.y))
        y_rot_slider.valueChanged.connect(lambda value: self.rotate_letter(letter_index, "y", value))
        setattr(self, f"y_rot_slider_{letter_index}", y_rot_slider)
        rotation_layout.addWidget(y_rot_slider)

        # Z-вращение
        rotation_layout.addWidget(QLabel("Вокруг оси Z:"))
        z_rot_slider = QSlider(Qt.Horizontal)
        z_rot_slider.setRange(0, 360)
        z_rot_slider.setValue(int(letter_obj.rotation.z))
        z_rot_slider.valueChanged.connect(lambda value: self.rotate_letter(letter_index, "z", value))
        setattr(self, f"z_rot_slider_{letter_index}", z_rot_slider)
        rotation_layout.addWidget(z_rot_slider)

        layout.addWidget(rotation_group)

        # Группа для перемещения
        translation_group = QGroupBox("Перемещение")
        translation_layout = QVBoxLayout(translation_group)

        # X-перемещение
        translation_layout.addWidget(QLabel("По оси X:"))
        x_trans_slider = QSlider(Qt.Horizontal)
        x_trans_slider.setRange(-200, 200)
        x_trans_slider.setValue(int(letter_obj.position.x))
        x_trans_slider.valueChanged.connect(lambda value: self.translate_letter(letter_index, "x", value))
        setattr(self, f"x_trans_slider_{letter_index}", x_trans_slider)
        translation_layout.addWidget(x_trans_slider)

        # Y-перемещение
        translation_layout.addWidget(QLabel("По оси Y:"))
        y_trans_slider = QSlider(Qt.Horizontal)
        y_trans_slider.setRange(-200, 200)
        y_trans_slider.setValue(int(letter_obj.position.y))
        y_trans_slider.valueChanged.connect(lambda value: self.translate_letter(letter_index, "y", value))
        setattr(self, f"y_trans_slider_{letter_index}", y_trans_slider)
        translation_layout.addWidget(y_trans_slider)

        # Z-перемещение
        translation_layout.addWidget(QLabel("По оси Z:"))
        z_trans_slider = QSlider(Qt.Horizontal)
        z_trans_slider.setRange(-200, 200)
        z_trans_slider.setValue(int(letter_obj.position.z))
        z_trans_slider.valueChanged.connect(lambda value: self.translate_letter(letter_index, "z", value))
        setattr(self, f"z_trans_slider_{letter_index}", z_trans_slider)
        translation_layout.addWidget(z_trans_slider)

        layout.addWidget(translation_group)

        # Группа для отражения
        reflection_group = QGroupBox("Отражение")
        reflection_layout = QVBoxLayout(reflection_group)

        # Кнопки отражения
        flip_x_btn = QPushButton("Отразить по X")
        flip_x_btn.clicked.connect(lambda: self.flip_letter(letter_index, "x"))
        reflection_layout.addWidget(flip_x_btn)

        flip_y_btn = QPushButton("Отразить по Y")
        flip_y_btn.clicked.connect(lambda: self.flip_letter(letter_index, "y"))
        reflection_layout.addWidget(flip_y_btn)

        flip_z_btn = QPushButton("Отразить по Z")
        flip_z_btn.clicked.connect(lambda: self.flip_letter(letter_index, "z"))
        reflection_layout.addWidget(flip_z_btn)

        layout.addWidget(reflection_group)

        # Сохраняем спинбоксы размеров для обновления во время авто-масштабирования
        setattr(self, f"width_spin_{letter_index}", width_spin)
        setattr(self, f"height_spin_{letter_index}", height_spin)
        setattr(self, f"depth_spin_{letter_index}", depth_spin)

        return panel

    def create_render_panel(self):
        """Создает панель управления настройками отображения"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Группа режима отображения
        render_mode_group = QGroupBox("Режим отображения")
        render_mode_layout = QVBoxLayout(render_mode_group)

        # Выбор режима отображения
        self.render_mode_combo = QComboBox()
        self.render_mode_combo.addItems(["Каркас", "Плоское закрашивание", "Метод Гуро", "Метод Фонга"])
        self.render_mode_combo.setCurrentIndex(1)  # Плоское закрашивание по умолчанию
        self.render_mode_combo.currentIndexChanged.connect(self.change_render_mode)
        render_mode_layout.addWidget(self.render_mode_combo)

        layout.addWidget(render_mode_group)

        # Группа для источника света
        light_group = QGroupBox("Источник света")
        light_layout = QVBoxLayout(light_group)

        # X-позиция источника света
        light_layout.addWidget(QLabel("Позиция X:"))
        self.light_x_slider = QSlider(Qt.Horizontal)
        self.light_x_slider.setRange(-500, 500)
        self.light_x_slider.setValue(int(self.canvas.light.position.x))
        self.light_x_slider.valueChanged.connect(self.update_light_position)
        light_layout.addWidget(self.light_x_slider)

        # Y-позиция источника света
        light_layout.addWidget(QLabel("Позиция Y:"))
        self.light_y_slider = QSlider(Qt.Horizontal)
        self.light_y_slider.setRange(-500, 500)
        self.light_y_slider.setValue(int(self.canvas.light.position.y))
        self.light_y_slider.valueChanged.connect(self.update_light_position)
        light_layout.addWidget(self.light_y_slider)

        # Z-позиция источника света
        light_layout.addWidget(QLabel("Позиция Z:"))
        self.light_z_slider = QSlider(Qt.Horizontal)
        self.light_z_slider.setRange(-500, 500)
        self.light_z_slider.setValue(int(self.canvas.light.position.z))
        self.light_z_slider.valueChanged.connect(self.update_light_position)
        light_layout.addWidget(self.light_z_slider)

        layout.addWidget(light_group)

        return panel

    def create_camera_panel(self):
        """Создает панель управления камерой"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Группа для камеры
        camera_group = QGroupBox("Камера")
        camera_layout = QVBoxLayout(camera_group)

        # Вращение камеры по X
        camera_layout.addWidget(QLabel("Вращение камеры по X:"))
        self.cam_x_slider = QSlider(Qt.Horizontal)
        self.cam_x_slider.setRange(-90, 90)
        self.cam_x_slider.setValue(0)
        self.cam_x_slider.valueChanged.connect(self.rotate_camera_x)
        camera_layout.addWidget(self.cam_x_slider)

        # Вращение камеры по Y
        camera_layout.addWidget(QLabel("Вращение камеры по Y:"))
        self.cam_y_slider = QSlider(Qt.Horizontal)
        self.cam_y_slider.setRange(-90, 90)
        self.cam_y_slider.setValue(0)
        self.cam_y_slider.valueChanged.connect(self.rotate_camera_y)
        camera_layout.addWidget(self.cam_y_slider)

        # Вращение камеры по Z
        camera_layout.addWidget(QLabel("Вращение камеры по Z:"))
        self.cam_z_slider = QSlider(Qt.Horizontal)
        self.cam_z_slider.setRange(-90, 90)
        self.cam_z_slider.setValue(0)
        self.cam_z_slider.valueChanged.connect(self.rotate_camera_z)
        camera_layout.addWidget(self.cam_z_slider)

        # Расстояние до камеры
        camera_layout.addWidget(QLabel("Расстояние до камеры:"))
        self.cam_dist_slider = QSlider(Qt.Horizontal)
        self.cam_dist_slider.setRange(100, 1000)
        self.cam_dist_slider.setValue(500)
        self.cam_dist_slider.valueChanged.connect(self.change_camera_distance)
        camera_layout.addWidget(self.cam_dist_slider)

        # Масштаб обеих букв
        camera_layout.addWidget(QLabel("Масштаб (обе буквы):"))
        self.scale_slider = QSlider(Qt.Horizontal)
        self.scale_slider.setRange(50, 300)
        self.scale_slider.setValue(100)
        self.scale_slider.valueChanged.connect(self.change_scale)
        camera_layout.addWidget(self.scale_slider)

        # Длина осей координат
        camera_layout.addWidget(QLabel("Длина осей:"))
        self.axes_length_slider = QSlider(Qt.Horizontal)
        self.axes_length_slider.setRange(50, 300)
        self.axes_length_slider.setValue(100)
        self.axes_length_slider.valueChanged.connect(self.change_axes_length)
        camera_layout.addWidget(self.axes_length_slider)

        layout.addWidget(camera_group)

        return panel

    def update_letter_size(self, letter_index, dimension, value):
        """Обновляет размер указанной буквы"""
        letter = getattr(self.canvas, f"letter{letter_index}")

        # Обновляем указанное измерение
        setattr(letter, dimension, value)

        # Создаем новую букву с обновленными размерами
        new_letter = Letter3D(letter.letter_type, letter.width, letter.height, letter.depth)

        # Копируем текущие трансформации
        new_letter.position = letter.position
        new_letter.rotation = letter.rotation
        new_letter.scale_factors = letter.scale_factors
        new_letter.x_flipped = letter.x_flipped
        new_letter.y_flipped = letter.y_flipped
        new_letter.z_flipped = letter.z_flipped

        # Обновляем трансформацию и заменяем текущую букву
        new_letter.update_transform()
        setattr(self.canvas, f"letter{letter_index}", new_letter)

        # Обновляем холст
        self.canvas.update()

    def rotate_letter(self, letter_index, axis, value):
        """Вращает указанную букву вокруг указанной оси"""
        letter = getattr(self.canvas, f"letter{letter_index}")
        setattr(letter.rotation, axis, value)
        letter.update_transform()
        self.canvas.update()

    def translate_letter(self, letter_index, axis, value):
        """Перемещает указанную букву по указанной оси"""
        letter = getattr(self.canvas, f"letter{letter_index}")
        setattr(letter.position, axis, value)
        letter.update_transform()
        self.canvas.update()

    def flip_letter(self, letter_index, axis):
        """Отражает указанную букву относительно указанной оси"""
        letter = getattr(self.canvas, f"letter{letter_index}")
        if axis == "x":
            letter.flip_x()
        elif axis == "y":
            letter.flip_y()
        elif axis == "z":
            letter.flip_z()
        letter.update_transform()
        self.canvas.update()

    def auto_scale(self, letter_index):
        """Автоматически масштабирует указанную букву"""
        letter = getattr(self.canvas, f"letter{letter_index}")
        canvas_size = min(self.canvas.width(), self.canvas.height())
        max_dim = max(letter.width, letter.height, letter.depth)
        scale_factor = canvas_size / max_dim / 8  # Делим на 8 для двух букв

        # Обновляем размеры с сохранением пропорций
        new_width = int(letter.width * scale_factor)
        new_height = int(letter.height * scale_factor)
        new_depth = int(letter.depth * scale_factor)

        # Обновляем значения спинбоксов
        getattr(self, f"width_spin_{letter_index}").setValue(new_width)
        getattr(self, f"height_spin_{letter_index}").setValue(new_height)
        getattr(self, f"depth_spin_{letter_index}").setValue(new_depth)

    def change_render_mode(self, index):
        """Изменение режима отображения"""
        modes = ['wireframe', 'flat', 'gouraud', 'phong']
        if index < len(modes):
            self.canvas.set_render_mode(modes[index])
            self.canvas.update()

    def update_light_position(self):
        """Обновление позиции источника света"""
        # Получаем значения слайдеров
        x = self.light_x_slider.value()
        y = self.light_y_slider.value()
        z = self.light_z_slider.value()

        # Устанавливаем новую позицию источника света напрямую в мировых координатах
        self.canvas.set_light_position(x, y, z)

    def rotate_camera_x(self):
        # Обновляем вращение камеры вокруг оси X
        self.canvas.camera.rotation.x = self.cam_x_slider.value()
        self.canvas.camera.update_view_matrix()
        self.canvas.update()

    def rotate_camera_y(self):
        # Обновляем вращение камеры вокруг оси Y
        self.canvas.camera.rotation.y = self.cam_y_slider.value()
        self.canvas.camera.update_view_matrix()
        self.canvas.update()

    def rotate_camera_z(self):
        # Обновляем вращение камеры вокруг оси Z
        self.canvas.camera.rotation.z = self.cam_z_slider.value()
        self.canvas.camera.update_view_matrix()
        self.canvas.update()

    def change_camera_distance(self):
        # Изменяем расстояние до камеры
        self.canvas.camera.position.y = -self.cam_dist_slider.value()
        self.canvas.camera.update_view_matrix()
        self.canvas.update()

    def change_scale(self):
        # Обновляем масштаб обеих букв
        scale_factor = self.scale_slider.value() / 100

        # Обновляем масштаб для первой буквы
        self.canvas.letter1.scale_factors.x = scale_factor
        self.canvas.letter1.scale_factors.y = scale_factor
        self.canvas.letter1.scale_factors.z = scale_factor
        self.canvas.letter1.update_transform()

        # Обновляем масштаб для второй буквы
        self.canvas.letter2.scale_factors.x = scale_factor
        self.canvas.letter2.scale_factors.y = scale_factor
        self.canvas.letter2.scale_factors.z = scale_factor
        self.canvas.letter2.update_transform()

        self.canvas.update()

    def change_axes_length(self):
        # Изменение длины осей координат
        length = self.axes_length_slider.value()
        self.canvas.set_axes_length(length)

    def change_letter_color(self, letter_index, color):
        """Изменяет цвет указанной буквы"""
        letter = getattr(self.canvas, f"letter{letter_index}")
        letter.set_color(color)
        self.canvas.update()

    def show_color_picker(self, letter_index):
        """Отображает диалог выбора цвета и применяет выбранный цвет к букве"""
        # Получаем текущую букву
        letter = getattr(self.canvas, f"letter{letter_index}")

        # Создаем диалог выбора цвета с текущим цветом буквы
        color_dialog = QColorDialog(letter.color, self)
        color_dialog.setWindowTitle(f"Выбор цвета для буквы {letter.letter_type}")

        # Если пользователь выбрал цвет и нажал ОК
        if color_dialog.exec():
            # Получаем выбранный цвет
            selected_color = color_dialog.selectedColor()

            # Применяем новый цвет к букве
            self.change_letter_color(letter_index, selected_color)

            # Обновляем фон кнопки выбора цвета
            color_btn = getattr(self, f"color_btn_{letter_index}")
            color_btn.setStyleSheet(
                f"background-color: rgb({selected_color.red()}, {selected_color.green()}, {selected_color.blue()}); color: white;")

