"""A small, safe desktop calculator built with Python's standard library."""

from __future__ import annotations

import ast
import math
import operator
import tkinter as tk
from tkinter import ttk


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def calculate(expression: str) -> float:
    """Evaluate basic arithmetic without executing arbitrary Python code."""
    if not expression.strip():
        raise ValueError("Enter a calculation first.")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError) as exc:
        raise ValueError("That calculation is not valid.") from exc
    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError("That calculation is too long.")

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if not math.isfinite(node.value):
                raise ValueError("Number is outside the supported range.")
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent is too large.")
            result = _BINARY_OPERATORS[type(node.op)](left, right)
            if isinstance(result, complex) or not math.isfinite(result):
                raise ValueError("Result is outside the supported range.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[type(node.op)](visit(node.operand))
        raise ValueError("Use numbers and +, −, ×, ÷, parentheses, or powers.")

    try:
        return visit(tree)
    except ZeroDivisionError as exc:
        raise ValueError("Cannot divide by zero.") from exc
    except OverflowError as exc:
        raise ValueError("Result is outside the supported range.") from exc


class Calculator:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Calculator")
        self.root.resizable(False, False)
        self.root.configure(bg="#f4f6fa")
        self.expression = tk.StringVar()
        self.status = tk.StringVar(value="Ready")

        style = ttk.Style(root)
        style.configure("Calc.TButton", font=("Segoe UI", 16), padding=(8, 13))
        style.configure("Accent.TButton", font=("Segoe UI", 16, "bold"), padding=(8, 13))

        frame = ttk.Frame(root, padding=16)
        frame.grid(sticky="nsew")
        self.display = ttk.Entry(
            frame, textvariable=self.expression, justify="right",
            font=("Segoe UI", 26), width=18,
        )
        self.display.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 6), ipady=10)
        ttk.Label(frame, textvariable=self.status, anchor="e", foreground="#64748b").grid(
            row=1, column=0, columnspan=4, sticky="ew", pady=(0, 10)
        )

        keys = [
            ("C", "⌫", "(", ")"),
            ("7", "8", "9", "÷"),
            ("4", "5", "6", "×"),
            ("1", "2", "3", "−"),
            ("0", ".", "^", "+"),
        ]
        for row_index, row in enumerate(keys, start=2):
            for column, label in enumerate(row):
                command = self.clear if label == "C" else self.backspace if label == "⌫" else lambda value=label: self.insert(value)
                ttk.Button(frame, text=label, style="Calc.TButton", command=command).grid(
                    row=row_index, column=column, sticky="nsew", padx=3, pady=3
                )
        ttk.Button(frame, text="=", style="Accent.TButton", command=self.solve).grid(
            row=7, column=0, columnspan=4, sticky="nsew", padx=3, pady=(6, 3)
        )
        for column in range(4):
            frame.columnconfigure(column, weight=1, minsize=66)

        root.bind("<Return>", lambda _event: self.solve())
        root.bind("<KP_Enter>", lambda _event: self.solve())
        root.bind("<Escape>", lambda _event: self.clear())
        self.display.focus_set()

    def insert(self, value: str) -> None:
        translated = {"÷": "/", "×": "*", "−": "-", "^": "**"}.get(value, value)
        self.display.insert(tk.INSERT, translated)
        self.status.set("Ready")

    def clear(self) -> None:
        self.expression.set("")
        self.status.set("Ready")

    def backspace(self) -> None:
        cursor = self.display.index(tk.INSERT)
        if cursor > 0:
            self.display.delete(cursor - 1)

    def solve(self) -> None:
        try:
            result = calculate(self.expression.get())
            if isinstance(result, float) and result.is_integer():
                shown = str(int(result))
            else:
                shown = f"{result:.12g}"
            self.expression.set(shown)
            self.status.set("Ready")
            self.display.icursor(tk.END)
        except ValueError as exc:
            self.status.set(str(exc))


def main() -> None:
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
