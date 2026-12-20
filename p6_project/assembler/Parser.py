"""讀取 .asm，去掉註解和空白，把每條指令拆成欄位。"""

A_INSTRUCTION = "A_INSTRUCTION"   # @xxx
C_INSTRUCTION = "C_INSTRUCTION"   # dest=comp;jump
L_INSTRUCTION = "L_INSTRUCTION"   # (xxx)


class Parser:
    def __init__(self, path):
        self._lines = []   # (原始檔行號, 指令)，先濾掉沒有指令的行
        with open(path, encoding="utf-8") as f:
            for number, line in enumerate(f, 1):
                text = "".join(line.split("//")[0].split())   # 所有空白都去掉，包含 Tab 和 \r
                if text:
                    self._lines.append((number, text))
        self._next = 0
        self.line_number = 0   # 目前指令在原始檔的行號，錯誤訊息用
        self._text = ""

    def hasMoreLines(self):
        return self._next < len(self._lines)

    def advance(self):
        self.line_number, self._text = self._lines[self._next]
        self._next += 1

    def instructionType(self):
        if self._text.startswith("@"):
            return A_INSTRUCTION
        if self._text.startswith("("):
            return L_INSTRUCTION
        return C_INSTRUCTION

    def symbol(self):
        """@xxx 或 (xxx) 的 xxx，一律是字串。"""
        return self._text.strip("@()")

    # 省略的欄位回傳空字串
    def dest(self):
        return self._text.rpartition("=")[0]

    def comp(self):
        return self._text.rpartition("=")[2].partition(";")[0]

    def jump(self):
        return self._text.partition(";")[2]
