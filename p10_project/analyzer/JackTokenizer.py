"""把 .jack 的文字切成 token，去掉空白和註解。只管切字，不管排法對不對。"""
import re

# token 的類型，字串就是 XML 的標籤名
KEYWORD = "keyword"
SYMBOL = "symbol"
IDENTIFIER = "identifier"
INT_CONST = "integerConstant"
STRING_CONST = "stringConstant"

KEYWORDS = set("""class constructor function method field static var int char boolean void
                  true false null this let do if else while return""".split())
MAX_INT = 32767

BLANK = re.compile(r"(?:\s|//[^\n]*|/\*.*?\*/)*", re.DOTALL)   # .*? 遇到第一個 */ 就停
TOKEN = re.compile(rf"""(?P<word>[A-Za-z_][A-Za-z_0-9]*)
                      | (?P<{INT_CONST}>[0-9]+)
                      | "(?P<{STRING_CONST}>[^"\n]*)"
                      | (?P<{SYMBOL}>[][{{}}().,;+\-*&|<>=~]|/(?!\*))   # /* 沒有結尾時，不能當成除號
                    """, re.VERBOSE)


class JackTokenizer:
    def __init__(self, path):
        with open(path, encoding="utf-8-sig", errors="replace") as f:   # 註解裡可能有非 UTF-8 的字元
            self._text = f.read()
        self._start = 0   # 目前 token 的起點
        self._type = self._value = None
        self._next = BLANK.match(self._text).end()   # 下一個 token 的起點，空白和註解已經跳過

    def hasMoreTokens(self):
        return self._next < len(self._text)

    def advance(self):
        self._start = self._next
        match = TOKEN.match(self._text, self._start)
        if not match:
            raise ValueError(f"看不懂的內容：{self._text[self._start:].splitlines()[0]}")
        self._type, self._value = match.lastgroup, match[match.lastgroup]
        if self._type == "word":   # 讀完整個字才查表，doSomething 才不會被切成 do
            self._type = KEYWORD if self._value in KEYWORDS else IDENTIFIER
        if self._type == INT_CONST and int(self._value) > MAX_INT:
            raise ValueError(f"整數最大是 {MAX_INT}：{self._value}")
        self._next = BLANK.match(self._text, match.end()).end()

    @property
    def line_number(self):
        """目前 token 在原始檔的行號，錯誤訊息用。"""
        return self._text.count("\n", 0, self._start) + 1

    def tokenType(self):
        return self._type

    # 以下五個取出目前 token 的內容，要先用 tokenType 確認類型

    def keyWord(self):
        return self._value

    def symbol(self):
        return self._value

    def identifier(self):
        return self._value

    def intVal(self):
        return int(self._value)

    def stringVal(self):
        """不含前後的雙引號，中間的空白原樣保留。"""
        return self._value
