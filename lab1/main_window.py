from PySide6.QtWidgets import QMainWindow, QWidget, QLineEdit, QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QComboBox
from plot_widget import PlotWidget
from data_processer import DataProcessor
from plot_generator import PlotGenerator


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Graph Visualization App")
        self.resize(900, 700)
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Создание виджетов
        self.plot_widget = PlotWidget()
        self.function_inputs = []
        self.start_input = QLineEdit("1")
        self.stop_input = QLineEdit("10")
        self.num_input = QLineEdit("100")
        self.add_function_button = QPushButton("Add Function")
        self.plot_button = QPushButton("Plot")
        self.delete_function_button = QPushButton("Delete Function")

        # Макеты
        main_layout = QVBoxLayout(self.central_widget)
        self.function_layout = QVBoxLayout()

        # Настройка полей диапазона
        range_layout = QHBoxLayout()
        range_layout.addWidget(QLabel("Start:"))
        range_layout.addWidget(self.start_input)
        range_layout.addWidget(QLabel("Stop:"))
        range_layout.addWidget(self.stop_input)
        range_layout.addWidget(QLabel("Points:"))
        range_layout.addWidget(self.num_input)

        # Кнопки управления
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.add_function_button)
        button_layout.addWidget(self.delete_function_button)

        # Компоновка элементов
        main_layout.addLayout(range_layout)
        main_layout.addLayout(self.function_layout)
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self.plot_button)
        main_layout.addWidget(self.plot_widget)

        # Добавление первого ввода
        self.add_function_input()

        # Сигналы
        self.add_function_button.clicked.connect(self.add_function_input)
        self.plot_button.clicked.connect(self.plot_graph)
        self.delete_function_button.clicked.connect(self.delete_last_function)

    def delete_last_function(self):
        if len(self.function_inputs) > 1:
            last_input = self.function_inputs.pop()
            last_input.deleteLater()

    def add_function_input(self):
        function_input = QLineEdit()
        function_input.setPlaceholderText("Enter function (e.g., x**2 + sin(x))")
        self.function_inputs.append(function_input)
        if len(self.function_inputs) == 1:
            function_input.setText("cos(x)")
        self.function_layout.addWidget(function_input)

    def plot_graph(self):
        try:
            data_processor = DataProcessor(
                self.function_inputs,
                self.start_input.text(),
                self.stop_input.text(),
                self.num_input.text()
            )
            x_values, y_values = data_processor.process_data()

            plot_generator = PlotGenerator(x_values, y_values, self.function_inputs)
            plot_generator.generate_plot(self.plot_widget)
        except Exception as e:
            print(f"Error: {e}")


# Пример использования
if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)

    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec())
