"""三支測試共用的小工具。"""
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

TOKEN_TAGS = {"keyword", "symbol", "identifier", "integerConstant", "stringConstant"}


def analyze(analyzer, *arguments, cwd=None):
    return subprocess.run([sys.executable, str(analyzer), *map(str, arguments)], cwd=cwd,
                          capture_output=True, text=True, timeout=60)


def read_xml(path):
    return ElementTree.fromstring(Path(path).read_bytes())


def value(node):
    """token 的內容；標籤和內容之間的那一個空格不算。"""
    return node.text[1:-1]


def leaves(node):
    """由左到右列出 (類型, 內容)。"""
    return [(n.tag, value(n)) for n in node.iter() if n.tag in TOKEN_TAGS]


def report(name, note, problem=None):
    print("FAIL" if problem else "PASS", name, f"{note}：{problem}" if problem else note, sep="\t", flush=True)
