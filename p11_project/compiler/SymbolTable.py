"""符號表：記住每個變數的型別、種類、編號。編譯一個類別要用兩張，一張給類別，一張給目前的子程式。"""

# 變數的種類
STATIC = "static"
FIELD = "field"
ARG = "arg"
VAR = "var"
NONE = None   # 表裡沒有這個名字


class SymbolTable:
    def __init__(self):
        self.reset()

    def reset(self):
        """清空，每一種都重新從 0 編號。"""
        self._symbols = {}   # 名字 → (型別, 種類, 編號)
        self._counts = {STATIC: 0, FIELD: 0, ARG: 0, VAR: 0}

    def define(self, name, type, kind):
        self._symbols[name] = (type, kind, self._counts[kind])
        self._counts[kind] += 1

    def varCount(self, kind):
        return self._counts[kind]

    def kindOf(self, name):
        return self._symbols[name][1] if name in self._symbols else NONE

    # 以下兩個要先用 kindOf 確認表裡有這個名字

    def typeOf(self, name):
        return self._symbols[name][0]

    def indexOf(self, name):
        return self._symbols[name][2]
