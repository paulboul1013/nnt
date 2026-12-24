#!/usr/bin/env python3
"""Jack 編譯器。用法：python3 JackCompiler.py Xxx.jack 或資料夾

每個 Xxx.jack 在同一個資料夾產生 Xxx.vm。
"""
import argparse
import sys
from pathlib import Path

from CompilationEngine import CompilationEngine
from JackTokenizer import JackTokenizer
from VMWriter import VMWriter


def find_sources(path):
    if path.is_dir():
        sources = sorted(path.glob("*.jack"))
        if not sources:
            sys.exit(f"錯誤：{path} 裡沒有 .jack 檔")
        return sources
    if path.suffix != ".jack":
        sys.exit(f"錯誤：{path} 不是 .jack 檔，也不是資料夾")
    return [path]


def compile_file(source):
    tokenizer = JackTokenizer(source)
    writer = VMWriter(source.with_suffix(".vm"))
    try:
        CompilationEngine(tokenizer, writer).compileClass()
    except ValueError as error:
        sys.exit(f"錯誤：{source}:{tokenizer.line_number}: {error}")
    writer.close()


def main():
    arguments = argparse.ArgumentParser(description="Jack 編譯器")
    arguments.add_argument("source", type=Path, help="Xxx.jack，或含有 .jack 的資料夾")
    try:
        for source in find_sources(arguments.parse_args().source):
            compile_file(source)
    except OSError as error:
        sys.exit(f"錯誤：{error}")


if __name__ == "__main__":
    main()
