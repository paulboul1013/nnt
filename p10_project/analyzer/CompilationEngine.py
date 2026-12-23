"""照 Jack 文法解析 token，印出 XML。每個 compileXxx 對應一條規則，也對應一種標籤。

約定：呼叫 compileXxx 時，目前的 token 是 Xxx 的第一個；結束時停在 Xxx 後面的第一個。
"""
from contextlib import contextmanager
from xml.sax.saxutils import escape

from JackTokenizer import IDENTIFIER, INT_CONST, KEYWORD, STRING_CONST, SYMBOL

OPERATORS = "+-*/&|<>="
UNARY_OPERATORS = "-~"
KEYWORD_CONSTANTS = ("true", "false", "null", "this")


def token_xml(tokenizer):
    """目前的 token 寫成一行 XML。"""
    kind = tokenizer.tokenType()
    value = {KEYWORD: tokenizer.keyWord, SYMBOL: tokenizer.symbol, IDENTIFIER: tokenizer.identifier,
             INT_CONST: tokenizer.intVal, STRING_CONST: tokenizer.stringVal}[kind]()
    return f"<{kind}> {escape(str(value))} </{kind}>"   # escape 換掉 & < >；" 不會出現在 token 裡


class CompilationEngine:
    def __init__(self, tokenizer, output):
        self._tokenizer = tokenizer
        self._output = output
        self._depth = 0
        self._statements = {"let": self.compileLet, "if": self.compileIf, "while": self.compileWhile,
                            "do": self.compileDo, "return": self.compileReturn}
        self._advance()

    # ---- 結構 ----

    def compileClass(self):
        with self._element("class"):
            self._process("class")
            self._process_identifier()
            self._process("{")
            while self._at("static", "field"):
                self.compileClassVarDec()
            while self._at("constructor", "function", "method"):
                self.compileSubroutine()
            self._process("}")
        if self._type is not None:
            raise self._error("檔案結束")

    def compileClassVarDec(self):
        with self._element("classVarDec"):
            self._process("static", "field")
            self._process_variables()

    def compileSubroutine(self):
        with self._element("subroutineDec"):
            self._process("constructor", "function", "method")
            if self._at("void"):
                self._process("void")
            else:
                self._process_type()
            self._process_identifier()
            self._process("(")
            self.compileParameterList()
            self._process(")")
            self.compileSubroutineBody()

    def compileParameterList(self):
        """不含外面的括號；沒有參數也要印標籤。"""
        with self._element("parameterList"):
            if not self._at(")"):
                self._process_type()
                self._process_identifier()
                while self._at(","):
                    self._process(",")
                    self._process_type()
                    self._process_identifier()

    def compileSubroutineBody(self):
        with self._element("subroutineBody"):
            self._process("{")
            while self._at("var"):
                self.compileVarDec()
            self.compileStatements()
            self._process("}")

    def compileVarDec(self):
        with self._element("varDec"):
            self._process("var")
            self._process_variables()

    # ---- 句子 ----

    def compileStatements(self):
        """不含外面的大括號。"""
        with self._element("statements"):
            while self._at(*self._statements):
                self._statements[self._tokenizer.keyWord()]()

    def compileLet(self):
        with self._element("letStatement"):
            self._process("let")
            self._process_identifier()
            if self._at("["):
                self._process_index()
            self._process("=")
            self.compileExpression()
            self._process(";")

    def compileIf(self):
        with self._element("ifStatement"):
            self._process("if")
            self._process_condition()
            self._process_block()
            if self._at("else"):
                self._process("else")
                self._process_block()

    def compileWhile(self):
        with self._element("whileStatement"):
            self._process("while")
            self._process_condition()
            self._process_block()

    def compileDo(self):
        with self._element("doStatement"):   # 官方答案在 do 後面沒有 expression 和 term
            self._process("do")
            self._process_identifier()
            self._process_call()
            self._process(";")

    def compileReturn(self):
        with self._element("returnStatement"):
            self._process("return")
            if not self._at(";"):
                self.compileExpression()
            self._process(";")

    # ---- 運算式 ----

    def compileExpression(self):
        """運算子沒有優先順序，照原本的順序平排。"""
        with self._element("expression"):
            self.compileTerm()
            while self._at(*OPERATORS):
                self._process(*OPERATORS)
                self.compileTerm()

    def compileTerm(self):
        with self._element("term"):
            if self._at("("):
                self._process("(")
                self.compileExpression()
                self._process(")")
            elif self._at(*UNARY_OPERATORS):
                self._process(*UNARY_OPERATORS)
                self.compileTerm()
            elif self._type == IDENTIFIER:   # 變數、a[i] 還是呼叫？印完名字，看下一個 token 才知道
                self._process_identifier()
                if self._at("["):
                    self._process_index()
                elif self._at("(", "."):
                    self._process_call()
            elif self._type in (INT_CONST, STRING_CONST) or self._at(*KEYWORD_CONSTANTS):
                self._process_token()
            else:
                raise self._error("運算式")

    def compileExpressionList(self):
        """不含外面的括號。回傳有幾個 expression，p11 產生 call 指令時要用。"""
        count = 0
        with self._element("expressionList"):
            if not self._at(")"):
                self.compileExpression()
                count = 1
                while self._at(","):
                    self._process(",")
                    self.compileExpression()
                    count += 1
        return count

    # ---- 沒有標籤的規則，直接印裡面的 token ----

    def _process_type(self):
        if self._type == IDENTIFIER:   # 類別名稱
            self._process_identifier()
        else:
            self._process("int", "char", "boolean")

    def _process_variables(self):
        """type varName (',' varName)* ';'"""
        self._process_type()
        self._process_identifier()
        while self._at(","):
            self._process(",")
            self._process_identifier()
        self._process(";")

    def _process_condition(self):
        self._process("(")
        self.compileExpression()
        self._process(")")

    def _process_block(self):
        self._process("{")
        self.compileStatements()
        self._process("}")

    def _process_index(self):
        self._process("[")
        self.compileExpression()
        self._process("]")

    def _process_call(self):
        """呼叫裡第一個名字後面的部分：f(…) 的 (…)，或 a.f(…) 的 .f(…)"""
        if self._at("."):
            self._process(".")
            self._process_identifier()
        self._process("(")
        self.compileExpressionList()
        self._process(")")

    # ---- 核對、印出、前進 ----

    def _at(self, *words):
        """目前的 token 是不是其中一個 keyword 或 symbol。字串 "{" 不算 {。"""
        return (self._type == KEYWORD and self._tokenizer.keyWord() in words
                or self._type == SYMBOL and self._tokenizer.symbol() in words)

    def _process(self, *words):
        if not self._at(*words):
            raise self._error(" 或 ".join(words))
        self._process_token()

    def _process_identifier(self):
        if self._type != IDENTIFIER:
            raise self._error("名稱")
        self._process_token()

    def _process_token(self):
        self._write(token_xml(self._tokenizer))
        self._advance()

    def _advance(self):
        """前進一格；後面沒有 token 了，類型就是 None，跟任何東西都對不上。"""
        if self._tokenizer.hasMoreTokens():
            self._tokenizer.advance()
            self._type = self._tokenizer.tokenType()
        else:
            self._type = None

    def _error(self, expected):
        found = "檔案結束" if self._type is None else token_xml(self._tokenizer)
        return ValueError(f"這裡應該是 {expected}，卻是 {found}")

    @contextmanager
    def _element(self, tag):
        """印開頭和結尾的標籤，中間的內容縮排一層。印標籤不會前進。"""
        self._write(f"<{tag}>")
        self._depth += 1
        yield
        self._depth -= 1
        self._write(f"</{tag}>")

    def _write(self, line):
        self._output.write("  " * self._depth + line + "\n")
