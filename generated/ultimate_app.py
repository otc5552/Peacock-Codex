import ast
import operator
import tkinter as tk


OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def safe_calculate(expression):
    node = ast.parse(expression, mode="eval").body

    def walk(item):
        if isinstance(item, ast.Constant) and isinstance(item.value, (int, float)):
            return item.value
        if isinstance(item, ast.BinOp) and type(item.op) in OPS:
            return OPS[type(item.op)](walk(item.left), walk(item.right))
        if isinstance(item, ast.UnaryOp) and type(item.op) in OPS:
            return OPS[type(item.op)](walk(item.operand))
        raise ValueError("Unsupported expression")

    return walk(node)

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("312x390")

        self.display = tk.Entry(self, width=40, borderwidth=5)
        self.display.grid(row=0, column=0, columnspan=4, padx=10, pady=10)

        buttons = [
            ('7', 1, 0), ('8', 1, 1), ('9', 1, 2), ('/', 1, 3),
            ('4', 2, 0), ('5', 2, 1), ('6', 2, 2), ('*', 2, 3),
            ('1', 3, 0), ('2', 3, 1), ('3', 3, 2), ('-', 3, 3),
            ('C', 4, 0), ('0', 4, 1), ('=', 4, 2), ('+', 4, 3)
        ]

        for (text, row, col) in buttons:
            button = tk.Button(self, text=text, width=10, height=3, command=lambda t=text: self.click(t))
            button.grid(row=row, column=col)

    def click(self, value):
        if value == '=':
            try:
                result = safe_calculate(self.display.get())
                self.display.delete(0, tk.END)
                self.display.insert(0, str(result))
            except Exception:
                self.display.delete(0, tk.END)
                self.display.insert(0, "Error")
        elif value == 'C':
            self.display.delete(0, tk.END)
        else:
            self.display.insert(tk.END, value)

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
