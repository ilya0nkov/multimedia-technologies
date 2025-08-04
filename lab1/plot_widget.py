from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter
from plot_style import PlotStyle
from plot_line import PlotLine
from plot_diagram import PlotDiagram
from plot_triangle import PlotTriangle


class PlotWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(1000, 600)
        self.style = PlotStyle()
        self.x_values = None
        self.y_values = None
        self.function_input = None

    def set_data(self, x_values, y_values, function_input):
        self.x_values = x_values
        self.y_values = y_values
        self.function_input = function_input
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(self.style.background_color)
        painter.drawRect(self.rect())

        if self.x_values is not None and self.y_values is not None:
            plot = PlotTriangle(
                self.x_values,
                self.y_values,
                self.function_input,
                self.width(),
                self.height()
            )
            plot.draw_grid(painter, self.style)
            plot.draw_plot(painter)
