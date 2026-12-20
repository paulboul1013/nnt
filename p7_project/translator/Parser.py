"""讀取 .vm，去掉註解和空白，把每條指令拆成類型和參數。只管語法，不管意思。"""

C_ARITHMETIC = "C_ARITHMETIC"
C_PUSH = "C_PUSH"
C_POP = "C_POP"
C_LABEL = "C_LABEL"
C_GOTO = "C_GOTO"
C_IF = "C_IF"
C_FUNCTION = "C_FUNCTION"
C_CALL = "C_CALL"
C_RETURN = "C_RETURN"

# 指令名稱 → (類型, 後面有幾個參數)。分支和函式要到 p8 才翻譯，這裡先認得
COMMANDS = {name: (C_ARITHMETIC, 0) for name in "add sub neg eq gt lt and or not".split()} | {
    "push": (C_PUSH, 2), "pop": (C_POP, 2),
    "label": (C_LABEL, 1), "goto": (C_GOTO, 1), "if-goto": (C_IF, 1),
    "function": (C_FUNCTION, 2), "call": (C_CALL, 2), "return": (C_RETURN, 0)}


class Parser:
    def __init__(self, path):
        self._lines = []   # (原始檔行號, 切開的詞)，先濾掉沒有指令的行
        with open(path, encoding="utf-8") as f:
            for number, line in enumerate(f, 1):
                words = line.split("//")[0].split()   # 任意長度的空白都能切，包含 Tab 和 \r
                if words:
                    self._lines.append((number, words))
        self._next = 0
        self.line_number = 0   # 目前指令在原始檔的行號，錯誤訊息用
        self._words = []

    def hasMoreLines(self):
        return self._next < len(self._lines)

    def advance(self):
        self.line_number, self._words = self._lines[self._next]
        self._next += 1
        name, *args = self._words
        if name not in COMMANDS or len(args) != COMMANDS[name][1]:
            raise ValueError(f"不認得的指令：{self.text()}")
        if len(args) == 2 and not args[1].isdecimal():
            raise ValueError(f"第二個參數要是數字：{self.text()}")

    def text(self):
        """整條指令，寫進 .asm 當註解用。"""
        return " ".join(self._words)

    def commandType(self):
        return COMMANDS[self._words[0]][0]

    def arg1(self):
        """第一個參數。算術邏輯指令沒有參數，回傳指令本身。"""
        return self._words[0 if self.commandType() == C_ARITHMETIC else 1]

    def arg2(self):
        return int(self._words[2])
