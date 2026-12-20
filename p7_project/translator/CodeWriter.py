"""把 VM 指令寫成 Hack 組合語言。"""
from pathlib import Path

from Parser import C_PUSH

BINARY = {"add": "D+M", "sub": "M-D", "and": "D&M", "or": "D|M"}   # M 是 x，D 是 y（堆疊頂端）
UNARY = {"neg": "-M", "not": "!M"}
COMPARE = {"eq": "JEQ", "gt": "JGT", "lt": "JLT"}

BASE = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}   # 位址 = 指標的內容 + i
FIXED = {"temp": (5, 8), "pointer": (3, 2)}                                  # (第 0 格的位址, 共幾格)
MAX_CONSTANT = 32767   # A 指令只有 15 位元放數字

PUSH_D = ["@SP", "M=M+1", "A=M-1", "M=D"]   # 把 D 推入堆疊
POP_D = ["@SP", "AM=M-1", "D=M"]            # 彈出到 D，之後 A 指著剛彈出的那一格


class CodeWriter:
    def __init__(self, path):
        self._file = open(path, "w", encoding="utf-8", newline="\n")
        self._static_prefix = Path(path).stem   # Xxx.vm 的 static i 叫做 Xxx.i
        self._label_count = 0                   # 標籤在整個 .asm 裡不能重複

    def writeComment(self, text):
        self._file.write(f"// {text}\n")

    def writeArithmetic(self, command):
        if command in UNARY:
            self._write(["@SP", "A=M-1", f"M={UNARY[command]}"])
        elif command in BINARY:
            self._write(POP_D + ["A=A-1", f"M={BINARY[command]}"])
        else:
            self._write_compare(command)

    def writePushPop(self, command, segment, index):
        if segment == "constant":
            if command != C_PUSH or index > MAX_CONSTANT:
                raise ValueError(f"constant 只能 push 0 到 {MAX_CONSTANT}")
            self._write([f"@{index}", "D=A"] + PUSH_D)
        elif segment in BASE:
            # 位址要在執行時算：D = 指標的內容 + i
            address = [f"@{index}", "D=A", f"@{BASE[segment]}"]
            if command == C_PUSH:
                self._write(address + ["A=D+M", "D=M"] + PUSH_D)
            else:   # 彈出的值也要用 D，所以先把位址存到 R13
                self._write(address + ["D=D+M", "@R13", "M=D"] + POP_D + ["@R13", "A=M", "M=D"])
        else:
            symbol = self._direct_symbol(segment, index)
            self._write([f"@{symbol}", "D=M"] + PUSH_D if command == C_PUSH else POP_D + [f"@{symbol}", "M=D"])

    def close(self):
        self._file.close()

    def _direct_symbol(self, segment, index):
        """翻譯時就知道位址的區段：temp 和 pointer 是數字，static 是符號，由組譯器配位址。"""
        if segment == "static":
            return f"{self._static_prefix}.{index}"
        if segment not in FIXED:
            raise ValueError(f"不認得的區段：{segment}")
        start, size = FIXED[segment]
        if index >= size:
            raise ValueError(f"{segment} 只有 0 到 {size - 1}")
        return start + index

    def _write_compare(self, command):
        n = self._label_count
        self._label_count += 1
        if command == "eq":   # 繞回之後仍然是差為 0 才相等，直接相減
            difference = POP_D + ["A=A-1", "D=M-D"]
        else:
            # 異號時 x - y 可能超出 16 位元而正負相反，所以只在同號時相減。
            # 異號時只需要正負號：x 是負的就用 x，否則用 1
            difference = POP_D + [
                f"@Y_NEGATIVE_{n}", "D;JLT",
                "@SP", "A=M-1", "D=M", f"@DECIDE_{n}", "D;JLT",        # x < 0 <= y
                f"@SAME_SIGN_{n}", "0;JMP",
                f"(Y_NEGATIVE_{n})",
                "@SP", "A=M-1", "D=M", f"@SAME_SIGN_{n}", "D;JLT",
                "D=1", f"@DECIDE_{n}", "0;JMP",                        # y < 0 <= x
                f"(SAME_SIGN_{n})",
                "@SP", "A=M", "D=M", "A=A-1", "D=M-D",                 # y 還留在剛彈出的那一格
                f"(DECIDE_{n})"]
        self._write(difference + [
            "@SP", "A=M-1", "M=-1",   # 先填 true，不成立才改成 false
            f"@END_{n}", f"D;{COMPARE[command]}",
            "@SP", "A=M-1", "M=0",
            f"(END_{n})"])

    def _write(self, lines):
        self._file.write("".join(line + "\n" for line in lines))
