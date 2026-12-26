"""把 VM 指令寫成 Hack 組合語言。"""
from Parser import C_PUSH

BINARY = {"add": "D+M", "sub": "M-D", "and": "D&M", "or": "D|M"}   # M 是 x，D 是 y（堆疊頂端）
UNARY = {"neg": "-M", "not": "!M"}
COMPARE = {"eq": "JEQ", "gt": "JGT", "lt": "JLT"}

BASE = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}   # 位址 = 指標的內容 + i
FIXED = {"temp": (5, 8), "pointer": (3, 2)}                                  # (第 0 格的位址, 共幾格)
SAVED = ["LCL", "ARG", "THIS", "THAT"]   # call 依這個順序存在返回位址後面，return 從後面往回還原
STACK_START = 256
MAX_CONSTANT = 32767   # A 指令只有 15 位元放數字
CALL, RETURN = "$$CALL", "$$RETURN"   # 共用子程序的標籤；VM 的名字裡不能有 $，所以不會撞名

PUSH_D = ["@SP", "M=M+1", "A=M-1", "M=D"]   # 把 D 推入堆疊
POP_D = ["@SP", "AM=M-1", "D=M"]            # 彈出到 D，之後 A 指著剛彈出的那一格


class CodeWriter:
    def __init__(self, path, bootstrap):
        self._file = open(path, "w", encoding="utf-8", newline="\n")
        self._static_prefix = ""   # Xxx.vm 的 static i 叫做 Xxx.i，由 setFileName 設定
        self._function = ""        # 目前在哪個函式裡，標籤要加上它的名字
        self._label_count = 0      # 標籤在整個 .asm 裡不能重複，換檔案也不歸零
        self._return_count = 0     # 同上，每個 call 一個返回標籤
        self._shared = {}          # 用到的共用子程序：標籤 → 寫出它的方法，close 時才寫在檔尾
        if bootstrap:
            self.writeComment("bootstrap")
            self._write([f"@{STACK_START}", "D=A", "@SP", "M=D"])
            self.writeCall("Sys.init", 0)

    def setFileName(self, name):
        """開始翻譯另一個 .vm 檔；name 不含副檔名。"""
        self._static_prefix = name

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

    def writeLabel(self, label):
        self._write([f"({self._scoped(label)})"])

    def writeGoto(self, label):
        self._write([f"@{self._scoped(label)}", "0;JMP"])

    def writeIf(self, label):
        self._write(POP_D + [f"@{self._scoped(label)}", "D;JNE"])   # true 是 -1，所以判斷「不是 0」

    def writeFunction(self, name, local_count):
        self._function = name
        self._write([f"({name})"] + ["@SP", "M=M+1", "A=M-1", "M=0"] * local_count)

    def writeCall(self, name, argument_count):
        """只交代三件事就跳到共用的 CALL：R13 是要去哪裡，R14 是 ARG 要從 SP 往回幾格，D 是返回位址。"""
        self._shared[CALL] = self._write_shared_call
        return_label = self._scoped(f"ret.{self._return_count}")
        self._return_count += 1
        self._write([
            f"@{name}", "D=A", "@R13", "M=D",
            f"@{1 + len(SAVED) + argument_count}", "D=A", "@R14", "M=D",   # 跨過 CALL 會存的 5 格和引數
            f"@{return_label}", "D=A",
            f"@{CALL}", "0;JMP",
            f"({return_label})"])

    def writeReturn(self):
        self._shared[RETURN] = self._write_shared_return
        self._write([f"@{RETURN}", "0;JMP"])

    def close(self):
        for write in self._shared.values():
            write()
        self._file.close()

    def _write_shared_call(self):
        self.writeComment("共用的 call")
        self._write([f"({CALL})"] + PUSH_D)   # 返回位址
        for pointer in SAVED:
            self._write([f"@{pointer}", "D=M"] + PUSH_D)
        self._write([
            "@SP", "D=M", "@LCL", "M=D",
            "@R14", "D=D-M", "@ARG", "M=D",
            "@R13", "A=M", "0;JMP"])

    def _write_shared_return(self):
        """R13 從 LCL 往回走，依序取出存起來的指標；R14 是返回位址。"""
        self.writeComment("共用的 return")
        self._write([
            f"({RETURN})",
            "@LCL", "D=M", "@R13", "M=D",
            f"@{1 + len(SAVED)}", "A=D-A", "D=M", "@R14", "M=D"])   # 沒有引數時，回傳值會蓋掉這一格，要先取出
        self._write(POP_D + ["@ARG", "A=M", "M=D", "D=A+1", "@SP", "M=D"])
        for pointer in reversed(SAVED):
            self._write(["@R13", "AM=M-1", "D=M", f"@{pointer}", "M=D"])
        self._write(["@R14", "A=M", "0;JMP"])

    def _scoped(self, label):
        """不同函式可以有同名的標籤，翻譯後要加上函式名才不會重複。"""
        return f"{self._function}${label}"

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
