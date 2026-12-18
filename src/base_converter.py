# -*- coding: utf-8 -*-
"""进位制转换步骤演示器（单文件、仅标准库）。

设计思路见 docs/prompt-ui-a2.md。
整体分为三层：
    ConvertLayer  —— 纯算法层，只做校验、换算与步骤生成，绝不接触界面控件；
    ConverterUI   —— 界面层，负责窗口、控件、布局与结果渲染；
    main          —— 入口层，负责组装界面并绑定按钮事件。
算法层返回的「步骤」是结构化字典列表，界面层只负责逐行渲染，便于后续扩展
（例如导出步骤、切换语言、换成 Web 界面）。
"""

from __future__ import annotations

# tkinter 只在入口层 main() 中按需导入：这样算法层可以脱离图形环境单独测试，
# 也更严格地满足「算法层不得依赖界面控件」的模块化约束。
# 注解使用延迟求值，因此类定义时不需要 tk 这个名字真实存在。


# ==========================================================================
# 算法层 convert：不引用任何 tkinter 对象，可单独测试、单独复用
# ==========================================================================
class ConvertLayer:
    """进位制换算与推导步骤生成。

    步骤统一用字典表示，字段含义：
        phase —— 所属阶段标题，界面可据此分组显示；
        kind  —— 行类型（title / detail / note / result），界面据此配色；
        text  —— 该行要展示的完整中文文字。
    """

    ALLOWED_BASES = (2, 8, 10, 16)   # 支持的进制，界面下拉框与此保持一致
    DIGITS = "0123456789ABCDEF"       # 进制数码表，16 进制最大到 F
    MAX_DIGITS = 24                  # 限制输入位数，避免步骤过长、数值过大

    # 各进制在结果区显示的常见前缀，帮助区分 1010 到底是哪种进制
    PREFIX = {2: "0b", 8: "0o", 10: "", 16: "0x"}

    @staticmethod
    def _step(phase: str, kind: str, text: str) -> dict:
        """构造一条结构化步骤记录，保证所有步骤字段一致。"""
        return {"phase": phase, "kind": kind, "text": text}

    @classmethod
    def _validate(cls, value_text: str, src_base: int, dst_base: int) -> str:
        """校验输入，返回错误说明；校验通过时返回空字符串。

        检查顺序：进制合法性 → 空输入 → 位数上限 → 逐字符合法性。
        任何一项不通过都不抛异常，交由界面层以中文提示展示。
        """
        if src_base not in cls.ALLOWED_BASES or dst_base not in cls.ALLOWED_BASES:
            return "仅支持 2、8、10、16 进制之间的转换。"
        value_text = value_text.strip()
        if not value_text:
            return "请输入要转换的数值。"
        if len(value_text) > cls.MAX_DIGITS:
            return "输入位数超过 %d 位，请缩短输入后再试。" % cls.MAX_DIGITS
        allowed = cls.DIGITS[:src_base]
        for index, char in enumerate(value_text.upper(), start=1):
            if char not in allowed:
                return ("第 %d 位字符 '%s' 不是 %d 进制的合法数字（仅允许 %s）。"
                        % (index, char, src_base, "、".join(allowed)))
        return ""

    @classmethod
    def _to_decimal_steps(cls, value_text: str, base: int,
                          phase: str, steps: list) -> int:
        """按权展开：把 base 进制数转成十进制，并逐位生成推导步骤。

        每一位记录「位值 × 位权 = 贡献值」以及累加过程，
        这样学生能看清十进制结果是怎么一步步加出来的。
        """
        clean = value_text.strip().upper()
        length = len(clean)
        steps.append(cls._step(phase, "title",
                               "【按权展开】把 %s(%d) 逐位展开求和" % (clean, base)))
        total = 0
        for index, char in enumerate(clean):
            digit_value = cls.DIGITS.index(char)      # 该位字符对应的数值（A→10）
            power = length - index - 1                # 位权指数，最左位最高
            weight = base ** power                    # 位权 = 进制 ^ 指数
            contribution = digit_value * weight       # 该位对总和的贡献
            old_total = total
            total += contribution
            steps.append(cls._step(
                phase, "detail",
                "第 %d 位：%s（=%d） × %d^%d（=%d） = %d　| 累加：%d + %d = %d"
                % (index + 1, char, digit_value, base, power, weight,
                   contribution, old_total, contribution, total)))
        steps.append(cls._step(phase, "note",
                               "各位贡献值累加完毕，得到十进制值：%d" % total))
        return total

    @classmethod
    def _from_decimal_steps(cls, decimal_value: int, base: int,
                            phase: str, steps: list) -> str:
        """除基取余：把十进制数转成 base 进制，并逐行生成推导步骤。

        每一步记录「商 ÷ 基数 = 新商 … 余数」；循环结束后说明
        余数必须逆序排列才是正确结果，这是学生最容易搞错的地方。
        """
        steps.append(cls._step(phase, "title",
                               "【除基取余】把十进制 %d 转成 %d 进制" % (decimal_value, base)))
        if decimal_value == 0:
            steps.append(cls._step(phase, "note", "十进制 0 转成任意进制仍为 0。"))
            return "0"

        remainders = []       # 依次记录每次的余数（先得到的是低位）
        number = decimal_value
        index = 1
        while number > 0:
            quotient, remainder = divmod(number, base)
            char = cls.DIGITS[remainder]
            remainders.append(char)
            steps.append(cls._step(
                phase, "detail",
                "第 %d 步：%d ÷ %d = %d … 余 %d（记作 %s）"
                % (index, number, base, quotient, remainder, char)))
            number = quotient
            index += 1

        reversed_chars = list(reversed(remainders))   # 余数逆序排列得到最终结果
        result = "".join(reversed_chars)
        steps.append(cls._step(
            phase, "note",
            "余数按产生顺序为 %s；逆序排列后得到：%s" % ("".join(remainders), result)))
        return result

    @classmethod
    def convert(cls, value_text: str, src_base: int, dst_base: int) -> dict:
        """对外唯一入口：完成一次转换，返回结果与完整步骤。

        返回字典字段：
            ok      —— 是否成功；
            error   —— 失败时的中文提示；
            result  —— 带进制标注的结果，如 1101(2)；
            prefix  —— 带前缀的写法，如 0b1101；
            decimal —— 中间十进制值，便于核对；
            steps   —— 结构化步骤列表。
        目标不是十进制、且源也不是十进制时，以十进制为桥梁分两段展示。
        """
        empty = {"ok": False, "error": "", "result": "", "prefix": "",
                 "decimal": 0, "steps": []}
        error = cls._validate(value_text, src_base, dst_base)
        if error:
            empty["error"] = error
            return empty

        clean = value_text.strip().upper()
        steps = []

        # 第一段：源进制 → 十进制。源本身就是十进制时无需展开。
        if src_base == 10:
            decimal_value = int(clean)
            steps.append(cls._step("第一段", "title",
                                   "【源值】输入已是十进制：%d" % decimal_value))
        else:
            phase = "第一段：%d 进制 → 十进制" % src_base
            decimal_value = cls._to_decimal_steps(clean, src_base, phase, steps)

        # 第二段：十进制 → 目标进制。目标就是十进制时无需除基取余。
        if dst_base == 10:
            result_text = str(decimal_value)
            steps.append(cls._step("第二段", "note",
                                   "目标进制为十进制，结果即为 %s。" % result_text))
        else:
            phase = "第二段：十进制 → %d 进制" % dst_base
            result_text = cls._from_decimal_steps(decimal_value, dst_base, phase, steps)

        prefix = cls.PREFIX[dst_base] + result_text
        steps.append(cls._step("结论", "result",
                               "转换完成：%s(%d) → %s(%d)，即 %s"
                               % (clean, src_base, result_text, dst_base, prefix)))
        return {"ok": True, "error": "", "result": "%s(%d)" % (result_text, dst_base),
                "prefix": prefix, "decimal": decimal_value, "steps": steps}


# ==========================================================================
# 界面层 ui：只负责控件、布局与渲染，不包含任何换算逻辑
# ==========================================================================
class ConverterUI:
    """800x600 主窗口，按「输入区 / 操作区 / 结果区 / 步骤区」自上而下排布。"""

    BASE_OPTIONS = ("2", "8", "10", "16")
    FONT_MAIN = ("Microsoft YaHei", 11)
    FONT_TITLE = ("Microsoft YaHei", 15, "bold")
    FONT_RESULT = ("Microsoft YaHei", 18, "bold")
    FONT_STEPS = ("Microsoft YaHei", 11)

    def __init__(self, root: tk.Tk):
        """构建整个界面。所有区块用 pack 垂直排列，步骤区填满剩余空间。"""
        self.root = root
        root.title("进位制转换步骤演示器")
        feature/ui-screen-size
        root.geometry("1024x768")
        root.minsize(800, 960)     # 允许放大但不允许缩得太小导致控件重叠

        self.value_var = tk.StringVar()
        self.src_var = tk.StringVar(value="10")
        self.dst_var = tk.StringVar(value="2")
        self.result_var = tk.StringVar(value="等待转换…")

        self._build_title()
        self._build_input_area()
        self._build_action_area()
        self._build_result_area()
        self._build_steps_area()

    # ---- 各区块构建方法：每个方法只负责一块，便于单独调整布局 ----
    def _build_title(self):
        """顶部标题与一句话说明。"""
        tk.Label(self.root, text="进位制转换步骤演示器",
                 font=self.FONT_TITLE).pack(pady=(14, 2))
        tk.Label(self.root,
                 text="输入数值与进制，逐行查看完整的推导过程（不只是结果）",
                 font=self.FONT_MAIN, fg="#666666").pack(pady=(0, 8))

    def _build_input_area(self):
        """输入区：数值输入框 + 源进制、目标进制两个只读下拉框。"""
        frame = ttk.LabelFrame(self.root, text=" 输入区 ", padding=10)
        frame.pack(fill="x", padx=20, pady=4)

        ttk.Label(frame, text="数值：", font=self.FONT_MAIN).grid(row=0, column=0, sticky="w")
        entry = ttk.Entry(frame, textvariable=self.value_var,
                          font=self.FONT_MAIN, width=34)
        entry.grid(row=0, column=1, sticky="w", padx=(0, 24))
        # 回车等同于点击「开始转换」；回调由 main 层稍后注入，故先做存在性判断
        entry.bind("<Return>", lambda event: self._on_convert()
                   if hasattr(self, "_on_convert") else None)

        ttk.Label(frame, text="源进制：", font=self.FONT_MAIN).grid(row=0, column=2, sticky="w")
        ttk.Combobox(frame, textvariable=self.src_var, values=self.BASE_OPTIONS,
                     state="readonly", width=6, font=self.FONT_MAIN).grid(row=0, column=3, padx=(0, 20))

        ttk.Label(frame, text="目标进制：", font=self.FONT_MAIN).grid(row=0, column=4, sticky="w")
        ttk.Combobox(frame, textvariable=self.dst_var, values=self.BASE_OPTIONS,
                     state="readonly", width=6, font=self.FONT_MAIN).grid(row=0, column=5)

        ttk.Label(frame,
                  text="提示：16 进制可含 A–F（不区分大小写）；最多 24 位；不支持负号与小数。",
                  font=self.FONT_MAIN, foreground="#888888").grid(
                      row=1, column=0, columnspan=6, sticky="w", pady=(8, 0))

    def _build_action_area(self):
        """操作区：开始转换与清空两个按钮，事件由 main 层统一绑定。"""
        frame = ttk.Frame(self.root, padding=(0, 6))
        frame.pack(fill="x", padx=20)
        self.convert_button = ttk.Button(frame, text="开始转换")
        self.convert_button.pack(side="left", padx=(0, 10))
        self.clear_button = ttk.Button(frame, text="清空")
        self.clear_button.pack(side="left")

    def _build_result_area(self):
        """结果区：用大字号突出最终结果与进制标注。"""
        frame = ttk.LabelFrame(self.root, text=" 结果区 ", padding=10)
        frame.pack(fill="x", padx=20, pady=4)
        ttk.Label(frame, textvariable=self.result_var,
                  font=self.FONT_RESULT, foreground="#1a56db").pack(anchor="w")

    def _build_steps_area(self):
        """步骤区：Text + 竖向滚动条，步骤很多时也能完整查看。

        Text 设为 disabled 防止用户误改内容；渲染时临时改回 normal。
        """
        frame = ttk.LabelFrame(self.root, text=" 步骤展示区 ", padding=8)
        frame.pack(fill="both", expand=True, padx=20, pady=(4, 16))

        self.steps_text = tk.Text(frame, wrap="word", font=self.FONT_STEPS,
                                  state="disabled", height=12)
        scrollbar = ttk.Scrollbar(frame, orient="vertical",
                                  command=self.steps_text.yview)
        self.steps_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.steps_text.pack(side="left", fill="both", expand=True)

        # 按行类型配置文字样式，让阶段标题与结论一眼可辨
        self.steps_text.tag_configure("title", foreground="#1a56db",
                                     font=("Microsoft YaHei", 11, "bold"),
                                     spacing1=6)
        self.steps_text.tag_configure("detail", foreground="#24292f")
        self.steps_text.tag_configure("note", foreground="#6a737d")
        self.steps_text.tag_configure("result", foreground="#0a7d3f",
                                      font=("Microsoft YaHei", 11, "bold"),
                                      spacing1=6)

    # ---- 供 main 层调用的接口 ----
    def set_handlers(self, on_convert, on_clear):
        """由入口层注入按钮回调，界面层不自己写业务逻辑。"""
        self._on_convert = on_convert
        self.convert_button.configure(command=on_convert)
        self.clear_button.configure(command=on_clear)

    def get_input(self):
        """读取界面输入，返回 (数值字符串, 源进制, 目标进制)。"""
        return (self.value_var.get(),
                int(self.src_var.get()),
                int(self.dst_var.get()))

    def show_result(self, outcome: dict):
        """渲染结果区与步骤区；只使用算法层返回的结构化数据。"""
        self.result_var.set("%s　　（前缀写法：%s）"
                            % (outcome["result"], outcome["prefix"] or "无"))
        self._render_steps(outcome["steps"])

    def _render_steps(self, steps: list):
        """把结构化步骤逐行写入 Text，并套用对应行类型的样式。"""
        self.steps_text.configure(state="normal")
        self.steps_text.delete("1.0", "end")
        for step in steps:
            self.steps_text.insert("end", step["text"] + "\n", step["kind"])
        self.steps_text.configure(state="disabled")
        self.steps_text.see("1.0")   # 每次转换都回到第一行开始看

    def show_error(self, message: str):
        """校验失败时弹中文提示，并清空上一次的结果与步骤。"""
        messagebox.showwarning("输入有误", message)
        self.result_var.set("等待转换…")
        self._render_steps([{"kind": "note", "text": "请先修正输入后重新点击「开始转换」。"}])

    def clear(self):
        """清空输入、结果、步骤，并把进制下拉框恢复默认值。"""
        self.value_var.set("")
        self.src_var.set("10")
        self.dst_var.set("2")
        self.result_var.set("等待转换…")
        self.steps_text.configure(state="normal")
        self.steps_text.delete("1.0", "end")
        self.steps_text.configure(state="disabled")


# ==========================================================================
# 入口层 main：组装界面 + 绑定事件（唯一调用 tkinter mainloop 的地方）
# ==========================================================================
def main():
    """程序入口：加载图形库、创建窗口、把算法层与界面层接起来、进入事件循环。"""
    global tk, ttk, messagebox
    import tkinter as tk
    from tkinter import ttk, messagebox

    root = tk.Tk()
    ui = ConverterUI(root)

    def handle_convert():
        """按钮回调：取输入 → 调用算法层 → 把结果交回界面层渲染。"""
        try:
            value_text, src_base, dst_base = ui.get_input()
            outcome = ConvertLayer.convert(value_text, src_base, dst_base)
        except Exception as exc:                 # 兜底：任何意外都不让程序崩溃
            ui.show_error("转换过程出现异常：%s" % exc)
            return
        if not outcome["ok"]:
            ui.show_error(outcome["error"])
            return
        ui.show_result(outcome)

    ui.set_handlers(handle_convert, ui.clear)
    root.mainloop()


if __name__ == "__main__":
    main()
