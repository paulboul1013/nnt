#!/usr/bin/env python3
"""VM 翻譯器。用法：python3 VMTranslator.py Prog.vm，在同一個資料夾產生 Prog.asm。"""
import sys
from pathlib import Path

from CodeWriter import CodeWriter
from Parser import C_ARITHMETIC, C_POP, C_PUSH, Parser


def translate(parser, writer):
    while parser.hasMoreLines():
        parser.advance()
        writer.writeComment(parser.text())
        kind = parser.commandType()
        if kind == C_ARITHMETIC:
            writer.writeArithmetic(parser.arg1())
        elif kind in (C_PUSH, C_POP):
            writer.writePushPop(kind, parser.arg1(), parser.arg2())
        else:
            raise ValueError(f"還不支援的指令（p8 才會加）：{parser.text()}")


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".vm"):
        sys.exit("用法：python3 VMTranslator.py Prog.vm")
    source = Path(sys.argv[1])
    target = source.with_suffix(".asm")
    try:
        parser = Parser(source)
        writer = CodeWriter(target)
    except OSError as error:
        sys.exit(f"錯誤：{error}")
    try:
        translate(parser, writer)
    except ValueError as error:
        writer.close()
        target.unlink()   # 不留下翻到一半的檔案，以免被拿去測試
        sys.exit(f"錯誤：{source}:{parser.line_number}: {error}")
    writer.close()


if __name__ == "__main__":
    main()
