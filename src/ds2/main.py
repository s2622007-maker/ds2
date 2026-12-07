import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.INDIGO_400
    color: ft.Colors = ft.Colors.WHITE


# 科学計算ボタンの一覧（4列ずつ並べる）
SCIENTIFIC_ROWS = [
    ["sin", "cos", "tan", "π"],
    ["log", "ln", "√", "x²"],
    ["eˣ", "1/x", "x!", "e"],
]
SCIENTIFIC_FUNCS = ("sin", "cos", "tan", "log", "ln", "√", "x²", "eˣ", "1/x", "x!")
SCIENTIFIC_CONSTS = {"π": math.pi, "e": math.e}


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        # 科学計算ボタンのパネル（最初は非表示）
        self.sci_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        ScientificButton(content=name, on_click=self.button_clicked)
                        for name in row
                    ]
                )
                for row in SCIENTIFIC_ROWS
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                # 通常 / 科学 モード切り替えボタン
                ft.Row(
                    controls=[
                        ExtraActionButton(content="科学", on_click=self.toggle_scientific),
                    ]
                ),
                self.sci_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_scientific(self, e):
        """「科学」ボタンで科学計算パネルの表示/非表示を切り替える"""
        self.sci_panel.visible = not self.sci_panel.visible
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            self.result.value = self.format_number(float(self.result.value) / 100)
            self.reset()

        elif data == "+/-":
            value = float(self.result.value)
            if value > 0:
                self.result.value = "-" + str(self.result.value)
            elif value < 0:
                self.result.value = str(self.format_number(abs(value)))

        # ---- ここから科学計算 ----
        elif data in SCIENTIFIC_CONSTS:
            # π, e は定数をそのまま表示する
            self.result.value = self.format_number(SCIENTIFIC_CONSTS[data])
            self.new_operand = True

        elif data in SCIENTIFIC_FUNCS:
            self.result.value = self.calculate_scientific(
                data, float(self.result.value)
            )
            self.new_operand = True

        self.update()

    def format_number(self, num):
        # sin(180°) = 1.2e-16 のような誤差を丸める
        num = round(num, 10)
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def calculate_scientific(self, func, x):
        """科学計算。三角関数は「度」で入力する（例: sin 30 = 0.5）"""
        try:
            if func == "sin":
                return self.format_number(math.sin(math.radians(x)))
            elif func == "cos":
                return self.format_number(math.cos(math.radians(x)))
            elif func == "tan":
                # 90°などは tan が定義できないので Error にする
                if abs(math.cos(math.radians(x))) < 1e-10:
                    return "Error"
                return self.format_number(math.tan(math.radians(x)))
            elif func == "log":  # 常用対数
                return self.format_number(math.log10(x))
            elif func == "ln":  # 自然対数
                return self.format_number(math.log(x))
            elif func == "√":
                return self.format_number(math.sqrt(x))
            elif func == "x²":
                return self.format_number(x**2)
            elif func == "eˣ":
                return self.format_number(math.exp(x))
            elif func == "1/x":
                return self.format_number(1 / x)
            elif func == "x!":
                # 階乗は0以上の整数のみ（大きすぎる値も防ぐ）
                if x < 0 or x % 1 != 0 or x > 170:
                    return "Error"
                return self.format_number(float(math.factorial(int(x))))
        except (ValueError, ZeroDivisionError, OverflowError):
            return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)