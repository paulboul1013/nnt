"""故意改壞編譯器，確認測試真的會失敗。

用法：python3 mutants.py            逐一改壞、執行 run_tests.sh，印出每種錯被哪些測試抓到
      python3 mutants.py 資料夾     只把最後一種改壞的編譯器寫進資料夾，錄影的對照組用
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
SECTIONS = {"在官方 VM 模擬器執行": "官方程式", "逐條比對": "逐條比對", "沒用到的寫法": "補測執行", "手寫": "手寫答案"}

# (說明, 原本, 改成)，都在 CompilationEngine.py
MUTANTS = [
    ("運算式由右往左算", "self.compileTerm()\n            if operator in", "self.compileExpression()\n            if operator in"),
    ("do 沒有丟掉回傳值", "self._writer.writePop(TEMP, 0)   # 不要回傳值", "pass"),
    ("void 沒有交回 0", "self._writer.writePush(CONSTANT, 0)   # void 也要交回一個值", "pass"),
    ("true 寫成 1", "self._writer.writePush(CONSTANT, 1)\n            self._writer.writeArithmetic(NEG)", "self._writer.writePush(CONSTANT, 1)"),
    ("if、while 忘了 not", "self._writer.writeArithmetic(NOT)\n", ""),
    ("while 最後才取標籤號碼", "self._writer.writeGoto(start)\n        self._writer.writeLabel(end)",
     'self._writer.writeGoto(start)\n        self._writer.writeLabel(f"L{self._label_count}")'),
    ("function 後面寫成參數個數", "self._subroutine_table.varCount(VAR))", "self._subroutine_table.varCount(ARG))"),
    ("constructor 連 static 也算一格", "self._class_table.varCount(FIELD))", "self._class_table.varCount(FIELD) + self._class_table.varCount(STATIC))"),
    ("method 的參數從 argument 0 編號", 'if category == "method":   #', 'if category == "none":   #'),
    ("method 開頭沒有設定 THIS", 'elif category == "method":', 'elif category == "none":'),
    ("呼叫 method 少算一個引數", "owner, count = table.typeOf(name), 1", "owner, count = table.typeOf(name), 0"),
    ("把變數名稱當成類別", "owner, count = table.typeOf(name), 1", "owner, count = name, 1"),
    ("沒有點的呼叫忘了放 this", "self._writer.writePush(POINTER, 0)\n        else:\n            self._process", "pass\n        else:\n            self._process"),
    ("先找類別表，才找子程式表", "(self._subroutine_table, self._class_table):", "(self._class_table, self._subroutine_table):"),
    ("換子程式時沒有清空符號表", "self._subroutine_table.reset()\n", "pass\n"),
    ("a[i] = b[j] 太早設定 THAT", """self._process("=")
            self.compileExpression()
            self._writer.writePop(TEMP, 0)        # 右邊算完才設定 THAT，否則會被右邊的 b[j] 蓋掉
            self._writer.writePop(POINTER, 1)
            self._writer.writePush(TEMP, 0)
""", """self._writer.writePop(POINTER, 1)
            self._process("=")
            self.compileExpression()
"""),
]


def write_compiler(folder, mutant=None):
    for source in (ROOT / "compiler").glob("*.py"):
        shutil.copy(source, folder)
    if mutant:
        name, old, new = mutant
        engine = Path(folder, "CompilationEngine.py")
        text = engine.read_text(encoding="utf-8")
        if text.count(old) != 1:
            sys.exit(f"{name}：編譯器改過了，要改壞的地方有 {text.count(old)} 處：{old}")
        engine.write_text(text.replace(old, new), encoding="utf-8")


def run_tests(mutant=None):
    with tempfile.TemporaryDirectory(prefix="p11_mutant_") as folder:
        write_compiler(folder, mutant)
        done = subprocess.run([ROOT / "run_tests.sh"], capture_output=True, text=True, timeout=300,
                              env={**os.environ, "COMPILER": f"{folder}/JackCompiler.py", "EMULATOR_TIMEOUT": "15"})
    failed, section = {name: [] for name in SECTIONS.values()}, ""
    for line in done.stdout.splitlines():
        if line.startswith("== "):
            section = next((short for key, short in SECTIONS.items() if key in line and ("沒用到" in line) == ("沒用到" in key)), "")
        elif section and (match := re.match(r"FAIL\s+(\S+)", line)):
            failed[section].append(match[1])
    return done.returncode, failed


if len(sys.argv) > 1:
    sys.exit(write_compiler(sys.argv[1], MUTANTS[-1]))
if run_tests()[0]:
    sys.exit("沒改壞的編譯器就已經不通過，先修好測試，否則每種錯都會看似被抓到")
missed = 0
with ThreadPoolExecutor(2) as pool:   # 每次測試本身就會同時開十幾個模擬器，不要一次全跑
    for (name, *_), (code, failed) in zip(MUTANTS, pool.map(run_tests, MUTANTS)):
        missed += not code
        print("抓到" if code else "漏掉", name, sep="  ")
        for section, names in failed.items():
            print(f"      {section} {len(names):2}  {'、'.join(names[:4])}{'…' if len(names) > 4 else ''}", flush=True)
print(f"-- {len(MUTANTS) - missed}/{len(MUTANTS)} 種錯被抓到")
sys.exit(bool(missed))
