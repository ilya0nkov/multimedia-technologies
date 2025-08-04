import numpy as np
import sympy as sp
from sympy import zoo


class DataProcessor:
    def __init__(self, functions, start, stop, num):
        self.functions = functions
        self.start = float(start)
        self.stop = float(stop)
        self.num = int(num)

    def process_data(self):
        y_values = []
        x_range = np.linspace(self.start, self.stop, self.num)
        x_sym = sp.Symbol('x')

        for func in self.functions:
            expr = sp.sympify(func.text())
            y_data = []
            for x_val in x_range:
                try:
                    # Вычисляем значение и проверяем на NaN/бесконечность
                    value = expr.subs(x_sym, x_val).evalf()
                    if value.is_real and value not in (zoo, -sp.oo, sp.oo):
                        y_data.append(float(value))
                    else:
                        y_data.append(np.nan)
                except:
                    y_data.append(np.nan)
            y_values.append(np.array(y_data))

        return x_range, np.array(y_values)