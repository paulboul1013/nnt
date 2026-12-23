"""故意改壞分析器，確認測試真的會失敗。用法：python3 mutants.py

逐一改壞、執行 run_tests.sh，印出每種錯被哪些測試抓到。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENIZER, ENGINE = "JackTokenizer.py", "CompilationEngine.py"

# (說明, 檔案, 原本, 改成)
MUTANTS = [
    ("只比對開頭就當成 keyword", TOKENIZER, "(?P<word>[A-Za-z_]", "(?P<word>do|if|[A-Za-z_]"),
    ("/* */ 一路吃到最後一個 */", TOKENIZER, r"/\*.*?\*/", r"/\*.*\*/"),
    ("先刪註解，字串裡的 // 也刪了", TOKENIZER, "self._text = f.read()", 'self._text = re.sub("//.*", "", f.read())'),
    ("字串前後的空白被去掉", TOKENIZER, "match[match.lastgroup]", "match[match.lastgroup].strip()"),
    ("-2 當成一個整數", TOKENIZER, ">[0-9]+)", ">-?[0-9]+)"),
    ("換寫時 & 最後才換", ENGINE, "escape(str(value))",
     'str(value).replace("<", "&lt;").replace(">", "&gt;").replace("&", "&amp;")'),
    ("空的參數列不印標籤", ENGINE, "self.compileParameterList()\n", 'self._at(")") or self.compileParameterList()\n'),
    ("do 後面多了 expression 和 term", ENGINE, 'self._process("do")\n            self._process_identifier()\n            self._process_call()',
     'self._process("do")\n            self.compileExpression()'),
    ("一個 expression 最多一個運算子", ENGINE, "while self._at(*OPERATORS)", "if self._at(*OPERATORS)"),
    ("一元運算子把後面整串都包進去", ENGINE, "self._process(*UNARY_OPERATORS)\n                self.compileTerm()",
     "self._process(*UNARY_OPERATORS)\n                self.compileExpression()"),
    ("term 沒有看下一個是不是 (", ENGINE, 'elif self._at("(", "."):', 'elif self._at("."):'),
    ("return 一定要有值", ENGINE, 'if not self._at(";"):', "if True:"),
    ("字串 \"{\" 也當成大括號", ENGINE, 'or self._type == SYMBOL and', "or"),
]


def run_tests(mutant=None):
    with tempfile.TemporaryDirectory(prefix="p10_mutant_") as folder:
        for source in (ROOT / "analyzer").glob("*.py"):
            shutil.copy(source, folder)
        if mutant:
            name, file, old, new = mutant
            text = Path(folder, file).read_text(encoding="utf-8")
            if text.count(old) != 1:
                sys.exit(f"{name}：分析器改過了，要改壞的地方有 {text.count(old)} 處：{old}")
            Path(folder, file).write_text(text.replace(old, new), encoding="utf-8")
        done = subprocess.run([ROOT / "run_tests.sh"], capture_output=True, text=True, timeout=300,
                              env={**os.environ, "ANALYZER": f"{folder}/JackAnalyzer.py"})
    failed, section = {}, ""
    for line in done.stdout.splitlines():
        if line.startswith("== "):
            section = "官方" if "官方測試檔" in line else "補測"
        elif match := re.match(r"FAIL\s+(\S+)", line):
            failed.setdefault(section, []).append(match[1])
    return done.returncode, failed


if run_tests()[0]:
    sys.exit("沒改壞的分析器就已經不通過，先修好測試，否則每種錯都會看似被抓到")
missed = 0
with ThreadPoolExecutor(3) as pool:   # 每次測試本身就會同時開很多程序，不要一次全跑
    for (name, *_), (code, failed) in zip(MUTANTS, pool.map(run_tests, MUTANTS)):
        missed += not code
        print("抓到" if code else "漏掉", name, sep="  ")
        for section in ("官方", "補測"):
            names = failed.get(section, [])
            print(f"      {section} {len(names):2}  {'、'.join(names[:4])}{'…' if len(names) > 4 else ''}")
print(f"-- {len(MUTANTS) - missed}/{len(MUTANTS)} 種錯被抓到")
sys.exit(bool(missed))
