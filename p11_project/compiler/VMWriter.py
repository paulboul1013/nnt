"""把 VM 指令按格式寫進 .vm。只管格式，不懂 Jack。"""

# 區段
CONSTANT = "constant"
ARGUMENT = "argument"
LOCAL = "local"
STATIC = "static"
THIS = "this"
THAT = "that"
POINTER = "pointer"
TEMP = "temp"

# 算術邏輯指令
ADD, SUB, NEG = "add", "sub", "neg"
EQ, GT, LT = "eq", "gt", "lt"
AND, OR, NOT = "and", "or", "not"


class VMWriter:
    def __init__(self, path):
        self._path = path
        self._lines = []

    def writePush(self, segment, index):
        self._write(f"push {segment} {index}")

    def writePop(self, segment, index):
        self._write(f"pop {segment} {index}")

    def writeArithmetic(self, command):
        self._write(command)

    def writeLabel(self, label):
        self._write(f"label {label}")

    def writeGoto(self, label):
        self._write(f"goto {label}")

    def writeIf(self, label):
        self._write(f"if-goto {label}")

    def writeCall(self, name, nArgs):
        self._write(f"call {name} {nArgs}")

    def writeFunction(self, name, nVars):
        self._write(f"function {name} {nVars}")

    def writeReturn(self):
        self._write("return")

    def close(self):
        """這時才真的寫檔。編譯到一半出錯就不會呼叫它，舊的 .vm 不會被弄壞。"""
        with open(self._path, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(line + "\n" for line in self._lines)

    def _write(self, line):
        self._lines.append(line)
