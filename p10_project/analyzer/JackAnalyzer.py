#!/usr/bin/env python3
"""Jack 語法分析器。用法：python3 JackAnalyzer.py [--tokens] Xxx.jack 或資料夾

每個 Xxx.jack 在同一個資料夾產生 Xxx.xml。加上 --tokens 就只切字，產生 XxxT.xml。
"""
import argparse
import io
import sys
from pathlib import Path

from CompilationEngine import CompilationEngine, token_xml
from JackTokenizer import JackTokenizer


def write_tokens(tokenizer, output):
    output.write("<tokens>\n")
    while tokenizer.hasMoreTokens():
        tokenizer.advance()
        output.write(token_xml(tokenizer) + "\n")
    output.write("</tokens>\n")


def find_sources(path):
    if path.is_dir():
        sources = sorted(path.glob("*.jack"))
        if not sources:
            sys.exit(f"錯誤：{path} 裡沒有 .jack 檔")
        return sources
    if path.suffix != ".jack":
        sys.exit(f"錯誤：{path} 不是 .jack 檔，也不是資料夾")
    return [path]


def analyze(source, tokens_only):
    tokenizer = JackTokenizer(source)
    output = io.StringIO()   # 全部做完才寫檔，出錯時不會留下一半的 .xml，也不會弄壞舊的
    try:
        if tokens_only:
            write_tokens(tokenizer, output)
        else:
            CompilationEngine(tokenizer, output).compileClass()
    except ValueError as error:
        sys.exit(f"錯誤：{source}:{tokenizer.line_number}: {error}")
    target = source.with_name(source.stem + ("T.xml" if tokens_only else ".xml"))
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(output.getvalue())


def main():
    arguments = argparse.ArgumentParser(description="Jack 語法分析器")
    arguments.add_argument("source", type=Path, help="Xxx.jack，或含有 .jack 的資料夾")
    arguments.add_argument("--tokens", action="store_true", help="只切字，產生 XxxT.xml")
    options = arguments.parse_args()
    try:
        for source in find_sources(options.source):
            analyze(source, options.tokens)
    except OSError as error:
        sys.exit(f"錯誤：{error}")


if __name__ == "__main__":
    main()
