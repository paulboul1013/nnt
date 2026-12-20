#!/usr/bin/env python3
"""Hack 組譯器。用法：python3 HackAssembler.py Prog.asm，在同一個資料夾產生 Prog.hack。"""
import sys
from pathlib import Path

import Code
from Parser import A_INSTRUCTION, L_INSTRUCTION, Parser
from SymbolTable import SymbolTable

PREDEFINED = {f"R{i}": i for i in range(16)} | {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4, "SCREEN": 16384, "KBD": 24576}
FIRST_VARIABLE = 16
MAX_CONSTANT = 32767   # A 指令只有 15 位元放數字


def first_pass(parser, symbols):
    """只找標籤：記下每個標籤後面那條指令的位址。"""
    address = 0
    while parser.hasMoreLines():
        parser.advance()
        if parser.instructionType() != L_INSTRUCTION:
            address += 1
        elif symbols.contains(parser.symbol()):
            raise ValueError(f"標籤重複，或和預定義符號同名：{parser.symbol()}")
        else:
            symbols.addEntry(parser.symbol(), address)


def second_pass(parser, symbols):
    """逐條翻譯，回傳每條指令的 16 個 0/1。查不到的符號就是新變數。"""
    output = []
    next_variable = FIRST_VARIABLE
    while parser.hasMoreLines():
        parser.advance()
        kind = parser.instructionType()
        if kind == L_INSTRUCTION:
            continue
        if kind == A_INSTRUCTION:
            symbol = parser.symbol()
            if symbol.isdecimal():
                value = int(symbol)
                if value > MAX_CONSTANT:
                    raise ValueError(f"數字超過 {MAX_CONSTANT}：{symbol}")
            else:
                if not symbols.contains(symbol):
                    symbols.addEntry(symbol, next_variable)
                    next_variable += 1
                value = symbols.getAddress(symbol)
            output.append(f"{value:016b}")
        else:
            output.append("111" + Code.comp(parser.comp()) + Code.dest(parser.dest()) + Code.jump(parser.jump()))
    return output


def assemble(source):
    symbols = SymbolTable()
    for symbol, address in PREDEFINED.items():
        symbols.addEntry(symbol, address)
    for run_pass in (first_pass, second_pass):   # 每一遍都從檔案開頭重新讀
        parser = Parser(source)
        try:
            result = run_pass(parser, symbols)
        except ValueError as error:
            raise ValueError(f"{source}:{parser.line_number}: {error}") from None
    return result


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        sys.exit("用法：python3 HackAssembler.py Prog.asm")
    source = Path(sys.argv[1])
    try:
        instructions = assemble(source)
    except (OSError, ValueError) as error:
        sys.exit(f"錯誤：{error}")
    source.with_suffix(".hack").write_text("".join(line + "\n" for line in instructions), newline="\n")


if __name__ == "__main__":
    main()
