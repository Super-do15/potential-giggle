# -*- coding: utf-8 -*-
"""进位制转换步骤演示器 + 移位运算演示（单文件、仅标准库）。

设计思路见 docs/prompt-ui-a2.md。
整体分为三层：
    ConvertLayer / ShiftLayer —— 纯算法层，只做校验、换算与步骤生成，绝不接触界面控件；
    ConverterUI               —— 界面层，负责窗口、控件、布局与结果渲染；
    main                      —— 入口层，负责组装界面并绑定按钮事件。
算法层返回的「步骤」是结构化字典列表，界面层只负责逐行渲染，便于后续扩展
（例如导出步骤、切换语言、换成 Web 界面）。

本版本在原进位制转换基础上，通过 ttk.Notebook 增加「移位运算」标签页，
支持逻辑左移 / 逻辑右移 / 算术左移 / 算术右移，并按 32 位补码逐位展示过程。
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
# 算法层 shift：32 位补码移位运算，不引用任何 tkinter 对象
# ==========================================================================
class ShiftLayer:
    """32 位补码的移位运算与逐位推导步骤生成。

    约定：机器字长为 32 位，输入值先解析成 0 ~ 2^32-1 的无符号位模式，
    再按有符号补码解释以说明符号位变化。四种操作定义如下：
        逻辑左移   —— 整体左移，低位补 0；
        逻辑右移   —— 整体右移，高位补 0（不保留符号）；
        算术左移   —— 补码下与逻辑左移相同，低位补 0；
        算术右移   —— 整体右移，高位补符号位（保留正负号）。
    """

    WORD_BITS = 32
    MASK = (1 << 32) - 1        # 0xFFFFFFFF，用于截取低 32 位
    SIGN_BIT = 1 << 31          # 0x80000000，最高位即符号位
    ALLOWED_BASES = (2, 8, 10, 16)
    DIGITS = "0123456789ABCDEF"

    @staticmethod
    def _step(phase: str, kind: str, text: str) -> dict:
        """构造一条结构化步骤记录，与 ConvertLayer 保持同一格式。"""
        return {"phase": phase, "kind": kind, "text": text}

    @classmethod
    def to_binary(cls, value: int, bits: int = 32) -> str:
        """把 0 ~ 2^bits-1 的值格式化为固定 bits 位的二进制字符串。"""
        return format(value & ((1 << bits) - 1), "0%db" % bits)

    @classmethod
    def signed_value(cls, value: int) -> int:
        """把 32 位无符号位模式按有符号补码解释，返回对应的十进制整数。"""
        value &= cls.MASK
        return value - (1 << 32) if value & cls.SIGN_BIT else value

    @classmethod
    def _validate(cls, value_text: str, src_base: int, count_text: str) -> str:
        """校验移位输入，返回错误说明；通过时返回空字符串。"""
        if src_base not in cls.ALLOWED_BASES:
            return "仅支持 2、8、10、16 进制输入。"
        value_text = value_text.strip()
        if not value_text:
            return "请输入要进行移位的数值。"
        allowed = cls.DIGITS[:src_base]
        for index, char in enumerate(value_text.upper(), start=1):
            if char not in allowed:
                return ("第 %d 位字符 '%s' 不是 %d 进制的合法数字。"
                        % (index, char, src_base))
        # 解析后必须落在 32 位无符号范围内
        if int(value_text, src_base) > cls.MASK:
            return "数值超过 32 位无符号范围（最大 0xFFFFFFFF）。"
        count_text = count_text.strip()
        if not count_text.isdigit():
            return "移位位数必须是 0 到 31 之间的整数。"
        count = int(count_text)
        if count > 31:
            return "移位位数不能超过 31（32 位字长）。"
        return ""

    @classmethod
    def shift(cls, value_text: str, src_base: int,
              count_text: str, operation: str) -> dict:
        """执行一次移位，返回结果与完整步骤。

        operation 取值为 logical_left / logical_right /
        arithmetic_left / arithmetic_right。
        """
        empty = {"ok": False, "error": "", "result": "", "binary": "",
                 "signed": 0, "steps": []}
        error = cls._validate(value_text, src_base, count_text)
        if error:
            empty["error"] = error
            return empty

        value = int(value_text.strip(), src_base) & cls.MASK
        count = int(count_text.strip())
        steps = []

        labels = {
            "logical_left": "逻辑左移",
            "logical_right": "逻辑右移",
            "arithmetic_left": "算术左移",
            "arithmetic_right": "算术右移",
        }
        if operation not in labels:
            empty["error"] = "未知的移位类型。"
            return empty
        label = labels[operation]

        original_bits = cls.to_binary(value)
        sign_char = original_bits[0]
        steps.append(cls._step("准备", "title",
                               "【%s】把 %s(%d) 写成 32 位补码" % (label, value_text.strip().upper(), src_base)))
        steps.append(cls._step("准备", "detail",
                               "32 位位模式：%s　| 十六进制：0x%08X　| 有符号值：%d"
                               % (original_bits, value, cls.signed_value(value))))
        steps.append(cls._step("准备", "note",
                               "最高位（符号位）为 %s，%s。"
                               % (sign_char, "表示负数" if sign_char == "1" else "表示非负数")))

        # 按操作分别计算，并记录「补什么位」这一关键区别
        if operation in ("logical_left", "arithmetic_left"):
            result = (value << count) & cls.MASK
            steps.append(cls._step("移位", "detail",
                                   "整体左移 %d 位，低位补 0（逻辑左移与算术左移在补码下相同）。" % count))
            if count:
                lost = original_bits[:count]
                steps.append(cls._step("移位", "note",
                                       "被移出的高位是 %s；低位补入 %d 个 0。" % (lost, count)))
        elif operation == "logical_right":
            result = (value >> count) & cls.MASK
            steps.append(cls._step("移位", "detail",
                                   "整体右移 %d 位，高位补 0（逻辑右移不保留符号）。" % count))
            if count:
                lost = original_bits[-count:]
                steps.append(cls._step("移位", "note",
                                       "被移出的低位是 %s；高位补入 %d 个 0。" % (lost, count)))
        else:  # arithmetic_right
            signed = cls.signed_value(value)
            result = (signed >> count) & cls.MASK
            steps.append(cls._step("移位", "detail",
                                   "整体右移 %d 位，高位补符号位 %s（算术右移保留符号）。"
                                   % (count, sign_char)))
            if count:
                lost = original_bits[-count:]
                steps.append(cls._step("移位", "note",
                                       "被移出的低位是 %s；高位补入 %d 个 %s。"
                                       % (lost, count, sign_char)))

        result_bits = cls.to_binary(result)
        steps.append(cls._step("结论", "result",
                               "移位完成：%s → %s；十六进制 0x%08X；有符号值 %d。"
                               % (original_bits, result_bits, result, cls.signed_value(result))))
        return {"ok": True, "error": "", "result": "0x%08X" % result,
                "binary": result_bits, "signed": cls.signed_value(result),
                "steps": steps}


# ==========================================================================
# 界面层 ui：只负责控件、布局与渲染，不包含任何换算逻辑
# ==========================================================================
class ConverterUI:
    """1024x768 主窗口，用 Notebook 分「进位制转换」「移位运算」两个标签页。"""

    BASE_OPTIONS = ("2", "8", "10", "16")
    FONT_MAIN = ("Microsoft YaHei", 11)
    FONT_TITLE = ("Microsoft YaHei", 15, "bold")
    FONT_RESULT = ("Microsoft YaHei", 18, "bold")
    FONT_STEPS = ("Microsoft YaHei", 11)

    def __init__(self, root: tk.Tk):
        """构建整个界面：先建标签页容器，再分别构建两个页面。"""
        self.root = root
        root.title("进位制转换与移位演示器")
        root.geometry("1024x768")
        root.minsize(900, 700)     # 允许放大但不允许缩得太小导致控件重叠

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.convert_page = ttk.Frame(notebook, padding=6)
        self.shift_page = ttk.Frame(notebook, padding=6)
        notebook.add(self.convert_page, text=" 进位制转换 ")
        notebook.add(self.shift_page, text=" 移位运算 ")

        self._build_convert_page()
        self._build_shift_page()

    # ---------- 标签页一：进位制转换 ----------
    def _build_convert_page(self):
        """转换页：输入区 / 操作区 / 结果区 / 步骤区，自上而下排布。"""
        page = self.convert_page
        self.value_var = tk.StringVar()
        self.src_var = tk.StringVar(value="10")
        self.dst_var = tk.StringVar(value="2")
        self.result_var = tk.StringVar(value="等待转换…")

        tk.Label(page, text="进位制转换步骤演示器",
                 font=self.FONT_TITLE).pack(pady=(4, 2))
        tk.Label(page, text="输入数值与进制，逐行查看完整的推导过程（不只是结果）",
                 font=self.FONT_MAIN, fg="#666666").pack(pady=(0, 8))

        frame = ttk.LabelFrame(page, text=" 输入区 ", padding=10)
        frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(frame, text="数值：", font=self.FONT_MAIN).grid(row=0, column=0, sticky="w")
        entry = ttk.Entry(frame, textvariable=self.value_var, font=self.FONT_MAIN, width=34)
        entry.grid(row=0, column=1, sticky="w", padx=(0, 24))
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

        action = ttk.Frame(page, padding=(0, 6))
        action.pack(fill="x", padx=8)
        self.convert_button = ttk.Button(action, text="开始转换")
        self.convert_button.pack(side="left", padx=(0, 10))
        self.clear_button = ttk.Button(action, text="清空")
        self.clear_button.pack(side="left")

        result = ttk.LabelFrame(page, text=" 结果区 ", padding=10)
        result.pack(fill="x", padx=8, pady=4)
        ttk.Label(result, textvariable=self.result_var,
                  font=self.FONT_RESULT, foreground="#1a56db").pack(anchor="w")

        self.convert_steps = self._make_steps_area(page, " 步骤展示区 ")

    # ---------- 标签页二：移位运算 ----------
    def _build_shift_page(self):
        """移位页：输入区 / 四个移位按钮 / 结果区 / 步骤区。"""
        page = self.shift_page
        self.shift_value_var = tk.StringVar()
        self.shift_base_var = tk.StringVar(value="10")
        self.shift_count_var = tk.StringVar(value="1")
        self.shift_result_var = tk.StringVar(value="等待移位…")

        tk.Label(page, text="移位运算演示器（32 位补码）",
                 font=self.FONT_TITLE).pack(pady=(4, 2))
        tk.Label(page, text="输入数值与位数，对比逻辑移位与算术移位的区别",
                 font=self.FONT_MAIN, fg="#666666").pack(pady=(0, 8))

        frame = ttk.LabelFrame(page, text=" 输入区 ", padding=10)
        frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(frame, text="数值：", font=self.FONT_MAIN).grid(row=0, column=0, sticky="w")
        entry = ttk.Entry(frame, textvariable=self.shift_value_var,
                          font=self.FONT_MAIN, width=24)
        entry.grid(row=0, column=1, sticky="w", padx=(0, 18))
        ttk.Label(frame, text="源进制：", font=self.FONT_MAIN).grid(row=0, column=2, sticky="w")
        ttk.Combobox(frame, textvariable=self.shift_base_var, values=self.BASE_OPTIONS,
                     state="readonly", width=6, font=self.FONT_MAIN).grid(row=0, column=3, padx=(0, 18))
        ttk.Label(frame, text="移位位数：", font=self.FONT_MAIN).grid(row=0, column=4, sticky="w")
        ttk.Spinbox(frame, textvariable=self.shift_count_var, from_=0, to=31,
                    width=5, font=self.FONT_MAIN).grid(row=0, column=5)
        ttk.Label(frame,
                  text="提示：逻辑右移高位补 0，算术右移高位补符号位；左移低位一律补 0。",
                  font=self.FONT_MAIN, foreground="#888888").grid(
                      row=1, column=0, columnspan=6, sticky="w", pady=(8, 0))

        action = ttk.Frame(page, padding=(0, 6))
        action.pack(fill="x", padx=8)
        ttk.Button(action, text="逻辑左移",
                   command=lambda: self._on_shift("logical_left")).pack(side="left", padx=(0, 6))
        ttk.Button(action, text="逻辑右移",
                   command=lambda: self._on_shift("logical_right")).pack(side="left", padx=(0, 6))
        ttk.Button(action, text="算术左移",
                   command=lambda: self._on_shift("arithmetic_left")).pack(side="left", padx=(0, 6))
        ttk.Button(action, text="算术右移",
                   command=lambda: self._on_shift("arithmetic_right")).pack(side="left", padx=(0, 6))
        self.shift_clear_button = ttk.Button(action, text="清空")
        self.shift_clear_button.pack(side="left")

        result = ttk.LabelFrame(page, text=" 结果区 ", padding=10)
        result.pack(fill="x", padx=8, pady=4)
        ttk.Label(result, textvariable=self.shift_result_var,
                  font=self.FONT_RESULT, foreground="#1a56db").pack(anchor="w")

        self.shift_steps = self._make_steps_area(page, " 移位步骤展示区 ")

    def _make_steps_area(self, parent, title: str):
        """构造一个带滚动条与行类型配色的步骤展示区，返回 Text 控件。"""
        frame = ttk.LabelFrame(parent, text=title, padding=8)
        frame.pack(fill="both", expand=True, padx=8, pady=(4, 10))
        text = tk.Text(frame, wrap="word", font=self.FONT_STEPS,
                       state="disabled", height=12)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.tag_configure("title", foreground="#1a56db",
                           font=("Microsoft YaHei", 11, "bold"), spacing1=6)
        text.tag_configure("detail", foreground="#24292f")
        text.tag_configure("note", foreground="#6a737d")
        text.tag_configure("result", foreground="#0a7d3f",
                           font=("Microsoft YaHei", 11, "bold"), spacing1=6)
        return text

    # ---------- 供 main 层调用的接口 ----------
    def set_handlers(self, on_convert, on_clear):
        """由入口层注入转换页按钮回调，界面层不自己写业务逻辑。"""
        self._on_convert = on_convert
        self.convert_button.configure(command=on_convert)
        self.clear_button.configure(command=on_clear)

    def set_shift_handler(self, on_shift):
        """由入口层注入移位回调，签名接收 operation 字符串。"""
        self._on_shift = on_shift

    def get_input(self):
        """读取转换页输入，返回 (数值字符串, 源进制, 目标进制)。"""
        return (self.value_var.get(), int(self.src_var.get()), int(self.dst_var.get()))

    def get_shift_input(self):
        """读取移位页输入，返回 (数值字符串, 源进制, 位数字符串)。"""
        return (self.shift_value_var.get(), int(self.shift_base_var.get()),
                self.shift_count_var.get())

    def show_result(self, outcome: dict):
        """渲染转换结果区与步骤区；只使用算法层返回的结构化数据。"""
        self.result_var.set("%s　　（前缀写法：%s）"
                            % (outcome["result"], outcome["prefix"] or "无"))
        self._render_steps(self.convert_steps, outcome["steps"])

    def show_shift_result(self, outcome: dict):
        """渲染移位结果区与步骤区。"""
        self.shift_result_var.set("%s　　（有符号值：%d）"
                                  % (outcome["result"], outcome["signed"]))
        self._render_steps(self.shift_steps, outcome["steps"])

    def _render_steps(self, text_widget, steps: list):
        """把结构化步骤逐行写入 Text，并套用对应行类型的样式。"""
        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        for step in steps:
            text_widget.insert("end", step["text"] + "\n", step["kind"])
        text_widget.configure(state="disabled")
        text_widget.see("1.0")   # 每次都回到第一行开始看

    def show_error(self, message: str):
        """校验失败时弹中文提示，并清空上一次的转换结果与步骤。"""
        messagebox.showwarning("输入有误", message)
        self.result_var.set("等待转换…")
        self._render_steps(self.convert_steps,
                           [{"kind": "note", "text": "请先修正输入后重新点击「开始转换」。"}])

    def show_shift_error(self, message: str):
        """移位校验失败时的中文提示。"""
        messagebox.showwarning("输入有误", message)
        self.shift_result_var.set("等待移位…")
        self._render_steps(self.shift_steps,
                           [{"kind": "note", "text": "请先修正输入后重新选择移位操作。"}])

    def clear(self):
        """清空转换页输入、结果、步骤，并恢复默认进制。"""
        self.value_var.set("")
        self.src_var.set("10")
        self.dst_var.set("2")
        self.result_var.set("等待转换…")
        self._render_steps(self.convert_steps, [])

    def clear_shift(self):
        """清空移位页输入、结果、步骤，并恢复默认值。"""
        self.shift_value_var.set("")
        self.shift_base_var.set("10")
        self.shift_count_var.set("1")
        self.shift_result_var.set("等待移位…")
        self._render_steps(self.shift_steps, [])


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
        """转换页按钮回调：取输入 → 调用算法层 → 把结果交回界面层渲染。"""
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

    def handle_shift(operation):
        """移位页按钮回调：取输入 → 调用移位算法层 → 渲染结果。"""
        try:
            value_text, src_base, count_text = ui.get_shift_input()
            outcome = ShiftLayer.shift(value_text, src_base, count_text, operation)
        except Exception as exc:
            ui.show_shift_error("移位过程出现异常：%s" % exc)
            return
        if not outcome["ok"]:
            ui.show_shift_error(outcome["error"])
            return
        ui.show_shift_result(outcome)

    ui.set_handlers(handle_convert, ui.clear)
    ui.set_shift_handler(handle_shift)
    ui.shift_clear_button.configure(command=ui.clear_shift)
    root.mainloop()


if __name__ == "__main__":
    main()
