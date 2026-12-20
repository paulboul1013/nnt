"""符號 → 數字。標籤是 ROM 位址，變數和預定義符號是 RAM 位址。"""


class SymbolTable:
    def __init__(self):
        self._table = {}

    def addEntry(self, symbol, address):
        self._table[symbol] = address

    def contains(self, symbol):
        return symbol in self._table

    def getAddress(self, symbol):
        return self._table[symbol]
