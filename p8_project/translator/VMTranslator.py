#!/usr/bin/env python3
"""VM 翻譯器。用法：python3 VMTranslator.py [Prog.vm 或資料夾]，沒有參數就翻譯目前的資料夾。

Prog.vm 產生同資料夾的 Prog.asm；資料夾 Dir 裡的所有 .vm 合成一個 Dir/Dir.asm。
"""
import sys
from pathlib import Path

from CodeWriter import CodeWriter
from Parser import (C_ARITHMETIC, C_CALL, C_FUNCTION, C_GOTO, C_IF, C_LABEL, C_POP, C_PUSH, C_RETURN,
                    Parser)


def translate(parser, writer):
    while parser.hasMoreLines():
        parser.advance()
        writer.writeComment(parser.text())
        kind = parser.commandType()
        if kind == C_ARITHMETIC:
            writer.writeArithmetic(parser.arg1())
        elif kind in (C_PUSH, C_POP):
            writer.writePushPop(kind, parser.arg1(), parser.arg2())
        elif kind == C_LABEL:
            writer.writeLabel(parser.arg1())
        elif kind == C_GOTO:
            writer.writeGoto(parser.arg1())
        elif kind == C_IF:
            writer.writeIf(parser.arg1())
        elif kind == C_FUNCTION:
            writer.writeFunction(parser.arg1(), parser.arg2())
        elif kind == C_CALL:
            writer.writeCall(parser.arg1(), parser.arg2())
        elif kind == C_RETURN:
            writer.writeReturn()


def find_sources(path):
    """回傳 (要翻譯的 .vm, 輸出的 .asm)。"""
    if path.is_dir():
        sources = sorted(path.glob("*.vm"))
        if not sources:
            sys.exit(f"錯誤：{path} 裡沒有 .vm 檔")
        return sources, path / f"{path.resolve().name}.asm"   # resolve：路徑是 . 時也要知道資料夾名稱
    if path.suffix != ".vm":
        sys.exit(f"錯誤：{path} 不是 .vm 檔，也不是資料夾")
    return [path], path.with_suffix(".asm")


def main():
    if len(sys.argv) > 2:
        sys.exit("用法：python3 VMTranslator.py [Prog.vm 或資料夾]")
    sources, target = find_sources(Path(sys.argv[1] if len(sys.argv) == 2 else "."))
    try:
        parsers = [Parser(source) for source in sources]
        writer = CodeWriter(target, bootstrap=len(sources) > 1)   # 官方規定：多個檔案才寫 bootstrap
    except OSError as error:
        sys.exit(f"錯誤：{error}")
    for source, parser in zip(sources, parsers):
        writer.setFileName(source.stem)
        try:
            translate(parser, writer)
        except ValueError as error:
            writer.close()
            target.unlink()   # 不留下翻到一半的檔案，以免被拿去測試
            sys.exit(f"錯誤：{source}:{parser.line_number}: {error}")
    writer.close()


if __name__ == "__main__":
    main()
