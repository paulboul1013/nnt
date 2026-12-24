"""照 Jack 文法解析 token，邊讀邊寫 VM 指令。每個 compileXxx 對應一條規則。

約定：
- 呼叫 compileXxx 時，目前的 token 是 Xxx 的第一個；結束時停在 Xxx 後面的第一個。
- 運算式的指令跑完，VM 堆疊剛好多一個值；句子的指令跑完，堆疊和原來一樣高。
"""
from JackTokenizer import IDENTIFIER, INT_CONST, KEYWORD, STRING_CONST, SYMBOL
from SymbolTable import ARG, FIELD, NONE, STATIC, VAR, SymbolTable
from VMWriter import (ADD, AND, ARGUMENT, CONSTANT, EQ, GT, LOCAL, LT, NEG, NOT, OR, POINTER, SUB, TEMP, THAT, THIS)
from VMWriter import STATIC as STATIC_SEGMENT

SEGMENTS = {STATIC: STATIC_SEGMENT, FIELD: THIS, ARG: ARGUMENT, VAR: LOCAL}   # 變數的種類 → 住在哪個區段
OPERATORS = {"+": ADD, "-": SUB, "&": AND, "|": OR, "<": LT, ">": GT, "=": EQ}
OS_OPERATORS = {"*": "Math.multiply", "/": "Math.divide"}                      # VM 沒有乘除，要呼叫 OS
UNARY_OPERATORS = {"-": NEG, "~": NOT}
KEYWORD_CONSTANTS = ("true", "false", "null", "this")


class CompilationEngine:
    def __init__(self, tokenizer, writer):
        self._tokenizer = tokenizer
        self._writer = writer
        self._class_table = SymbolTable()        # static、field
        self._subroutine_table = SymbolTable()   # 參數、var，每個子程式重來
        self._class_name = None
        self._label_count = 0
        self._statements = {"let": self.compileLet, "if": self.compileIf, "while": self.compileWhile,
                            "do": self.compileDo, "return": self.compileReturn}
        self._advance()

    # ---- 結構 ----

    def compileClass(self):
        self._process("class")
        self._class_name = self._process_identifier()
        self._process("{")
        while self._at("static", "field"):
            self.compileClassVarDec()
        while self._at("constructor", "function", "method"):
            self.compileSubroutine()
        self._process("}")
        if self._type is not None:
            raise self._error("檔案結束")

    def compileClassVarDec(self):
        kind = {"static": STATIC, "field": FIELD}[self._process("static", "field")]
        self._process_variables(self._class_table, kind)

    def compileSubroutine(self):
        self._subroutine_table.reset()
        category = self._process("constructor", "function", "method")
        if self._at("void"):
            self._process("void")
        else:
            self._process_type()
        name = self._process_identifier()
        if category == "method":   # 物件是第 0 個引數，參數要從 1 開始編號
            self._subroutine_table.define("this", self._class_name, ARG)
        self._process("(")
        self.compileParameterList()
        self._process(")")
        self.compileSubroutineBody(category, name)

    def compileParameterList(self):
        """不含外面的括號。"""
        if not self._at(")"):
            self._process_parameter()
            while self._at(","):
                self._process(",")
                self._process_parameter()

    def compileSubroutineBody(self, category, name):
        self._process("{")
        while self._at("var"):
            self.compileVarDec()
        self._writer.writeFunction(f"{self._class_name}.{name}", self._subroutine_table.varCount(VAR))   # 讀完 var 才知道有幾個
        if category == "constructor":   # 借記憶體，THIS 指向新物件
            self._writer.writePush(CONSTANT, self._class_table.varCount(FIELD))
            self._writer.writeCall("Memory.alloc", 1)
            self._writer.writePop(POINTER, 0)
        elif category == "method":      # THIS 指向呼叫的人傳來的物件
            self._writer.writePush(ARGUMENT, 0)
            self._writer.writePop(POINTER, 0)
        self.compileStatements()
        self._process("}")

    def compileVarDec(self):
        self._process("var")
        self._process_variables(self._subroutine_table, VAR)

    # ---- 句子 ----

    def compileStatements(self):
        """不含外面的大括號。"""
        while self._at(*self._statements):
            self._statements[self._tokenizer.keyWord()]()

    def compileLet(self):
        self._process("let")
        segment, index = self._variable(self._process_identifier())
        if self._at("["):
            self._process_index(segment, index)   # 左邊的地址先留在堆疊上
            self._process("=")
            self.compileExpression()
            self._writer.writePop(TEMP, 0)        # 右邊算完才設定 THAT，否則會被右邊的 b[j] 蓋掉
            self._writer.writePop(POINTER, 1)
            self._writer.writePush(TEMP, 0)
            self._writer.writePop(THAT, 0)
        else:
            self._process("=")
            self.compileExpression()
            self._writer.writePop(segment, index)
        self._process(";")

    def compileIf(self):
        otherwise, end = self._new_label(), self._new_label()
        self._process("if")
        self._process_condition(otherwise)
        self._process_block()
        self._writer.writeGoto(end)
        self._writer.writeLabel(otherwise)
        if self._at("else"):
            self._process("else")
            self._process_block()
        self._writer.writeLabel(end)

    def compileWhile(self):
        start, end = self._new_label(), self._new_label()
        self._process("while")
        self._writer.writeLabel(start)
        self._process_condition(end)
        self._process_block()
        self._writer.writeGoto(start)
        self._writer.writeLabel(end)

    def compileDo(self):
        self._process("do")
        self._process_call(self._process_identifier())
        self._writer.writePop(TEMP, 0)   # 不要回傳值
        self._process(";")

    def compileReturn(self):
        self._process("return")
        if self._at(";"):
            self._writer.writePush(CONSTANT, 0)   # void 也要交回一個值
        else:
            self.compileExpression()
        self._writer.writeReturn()
        self._process(";")

    # ---- 運算式 ----

    def compileExpression(self):
        """運算子沒有優先順序，由左往右算。"""
        self.compileTerm()
        while self._at(*OPERATORS, *OS_OPERATORS):
            operator = self._process(*OPERATORS, *OS_OPERATORS)
            self.compileTerm()
            if operator in OPERATORS:   # 兩邊都放上堆疊了，才寫運算子
                self._writer.writeArithmetic(OPERATORS[operator])
            else:
                self._writer.writeCall(OS_OPERATORS[operator], 2)

    def compileTerm(self):
        if self._at("("):
            self._process("(")
            self.compileExpression()
            self._process(")")
        elif self._at(*UNARY_OPERATORS):
            operator = self._process(*UNARY_OPERATORS)
            self.compileTerm()
            self._writer.writeArithmetic(UNARY_OPERATORS[operator])
        elif self._type == IDENTIFIER:   # 變數、a[i] 還是呼叫？先記住名字，看下一個 token 才知道
            name = self._process_identifier()
            if self._at("["):
                self._process_index(*self._variable(name))
                self._writer.writePop(POINTER, 1)
                self._writer.writePush(THAT, 0)
            elif self._at("(", "."):
                self._process_call(name)
            else:
                self._writer.writePush(*self._variable(name))
        elif self._type == INT_CONST:
            self._writer.writePush(CONSTANT, self._process_token())
        elif self._type == STRING_CONST:
            self._write_string(self._process_token())
        elif self._at(*KEYWORD_CONSTANTS):
            self._write_keyword(self._process(*KEYWORD_CONSTANTS))
        else:
            raise self._error("運算式")

    def compileExpressionList(self):
        """不含外面的括號。回傳有幾個 expression，也就是引數個數。"""
        count = 0
        if not self._at(")"):
            self.compileExpression()
            count = 1
            while self._at(","):
                self._process(",")
                self.compileExpression()
                count += 1
        return count

    # ---- 幾條規則共用的部分 ----

    def _process_type(self):
        return self._process_identifier() if self._type == IDENTIFIER else self._process("int", "char", "boolean")

    def _process_variables(self, table, kind):
        """type varName (',' varName)* ';'，全部登記到 table"""
        type = self._process_type()
        table.define(self._process_identifier(), type, kind)
        while self._at(","):
            self._process(",")
            table.define(self._process_identifier(), type, kind)
        self._process(";")

    def _process_parameter(self):
        type = self._process_type()
        self._subroutine_table.define(self._process_identifier(), type, ARG)

    def _process_condition(self, false_label):
        """'(' expression ')'，不成立就跳到 false_label"""
        self._process("(")
        self.compileExpression()
        self._process(")")
        self._writer.writeArithmetic(NOT)
        self._writer.writeIf(false_label)

    def _process_block(self):
        self._process("{")
        self.compileStatements()
        self._process("}")

    def _process_index(self, segment, index):
        """'[' expression ']'，算出陣列元素的地址，留在堆疊上"""
        self._process("[")
        self._writer.writePush(segment, index)
        self.compileExpression()
        self._process("]")
        self._writer.writeArithmetic(ADD)

    def _process_call(self, name):
        """呼叫裡第一個名字後面的部分：f(…) 的 (…)，或 a.f(…) 的 .f(…)。name 是已經讀過的第一個名字"""
        if not self._at("."):          # draw()：對自己呼叫 method
            owner, count = self._class_name, 1
            self._writer.writePush(POINTER, 0)
        else:
            self._process(".")
            table = self._table_of(name)
            if table:                  # square.draw()：物件當第 0 個引數，類別要查變數的型別
                owner, count = table.typeOf(name), 1
                self._writer.writePush(*self._variable(name))
            else:                      # Screen.clearScreen()：類別名稱
                owner, count = name, 0
            name = self._process_identifier()
        self._process("(")
        count += self.compileExpressionList()
        self._process(")")
        self._writer.writeCall(f"{owner}.{name}", count)

    # ---- 查名字、寫常數 ----

    def _table_of(self, name):
        """先找子程式表，再找類別表。都沒有就回傳 None，表示它不是變數。"""
        for table in (self._subroutine_table, self._class_table):
            if table.kindOf(name) is not NONE:
                return table

    def _variable(self, name):
        """變數住在哪裡：(區段, 編號)"""
        table = self._table_of(name)
        if not table:
            raise ValueError(f"沒有宣告過的變數：{name}")
        return SEGMENTS[table.kindOf(name)], table.indexOf(name)

    def _write_keyword(self, word):
        if word == "this":
            self._writer.writePush(POINTER, 0)
        elif word == "true":   # -1，16 個位元都是 1
            self._writer.writePush(CONSTANT, 1)
            self._writer.writeArithmetic(NEG)
        else:                  # false、null
            self._writer.writePush(CONSTANT, 0)

    def _write_string(self, text):
        """建立空字串，再一個字一個字接上去。appendChar 會把字串交回來，地址一直留在堆疊上。"""
        self._writer.writePush(CONSTANT, len(text))
        self._writer.writeCall("String.new", 1)
        for character in text:
            self._writer.writePush(CONSTANT, ord(character))
            self._writer.writeCall("String.appendChar", 2)

    def _new_label(self):
        self._label_count += 1
        return f"L{self._label_count}"

    # ---- 核對、前進，回傳剛讀過的內容 ----

    def _at(self, *words):
        """目前的 token 是不是其中一個 keyword 或 symbol。字串 "{" 不算 {。"""
        return (self._type == KEYWORD and self._tokenizer.keyWord() in words
                or self._type == SYMBOL and self._tokenizer.symbol() in words)

    def _process(self, *words):
        if not self._at(*words):
            raise self._error(" 或 ".join(words))
        return self._process_token()

    def _process_identifier(self):
        if self._type != IDENTIFIER:
            raise self._error("名稱")
        return self._process_token()

    def _process_token(self):
        value = self._value()
        self._advance()
        return value

    def _value(self):
        tokenizer = self._tokenizer
        return {KEYWORD: tokenizer.keyWord, SYMBOL: tokenizer.symbol, IDENTIFIER: tokenizer.identifier,
                INT_CONST: tokenizer.intVal, STRING_CONST: tokenizer.stringVal}[self._type]()

    def _advance(self):
        """前進一格；後面沒有 token 了，類型就是 None，跟任何東西都對不上。"""
        if self._tokenizer.hasMoreTokens():
            self._tokenizer.advance()
            self._type = self._tokenizer.tokenType()
        else:
            self._type = None

    def _error(self, expected):
        found = "檔案結束" if self._type is None else f"{self._type} {self._value()}"
        return ValueError(f"這裡應該是 {expected}，卻是 {found}")
