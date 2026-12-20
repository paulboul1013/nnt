"""把 C 指令的三個欄位查成位元。"""

_COMP = {   # a = 0 的寫法；含 A 的換成 M 就是 a = 1，c 位元不變
    "0": "101010", "1": "111111", "-1": "111010",
    "D": "001100", "A": "110000", "!D": "001101", "!A": "110001", "-D": "001111", "-A": "110011",
    "D+1": "011111", "A+1": "110111", "D-1": "001110", "A-1": "110010",
    "D+A": "000010", "D-A": "010011", "A-D": "000111", "D&A": "000000", "D|A": "010101",
}
COMP = {text: "0" + bits for text, bits in _COMP.items()}
COMP |= {text.replace("A", "M"): "1" + bits for text, bits in _COMP.items() if "A" in text}

# 課本第一版寫 MD、AMD，第二版寫 DM、ADM，兩種都收
DEST = {"": "000", "M": "001", "D": "010", "MD": "011", "DM": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111", "ADM": "111"}

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}


def _lookup(table, name, text):
    if text not in table:
        raise ValueError(f"不認得的 {name}：{text!r}")
    return table[text]


def dest(text):
    return _lookup(DEST, "dest", text)


def comp(text):
    """7 位元：a 加上 c1 到 c6。"""
    return _lookup(COMP, "comp", text)


def jump(text):
    return _lookup(JUMP, "jump", text)
