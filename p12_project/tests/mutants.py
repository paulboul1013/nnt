"""故意改壞 OS，確認測試真的會失敗。

用法：python3 mutants.py            逐一改壞、執行 run_tests.sh，印出每種錯被哪些測試抓到
      python3 mutants.py 資料夾     只把最後一種改壞的 OS 寫進資料夾，錄影的對照組用
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import compile_official

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = {"官方測試": "官方測試", "真正的程式": "真正的程式", "官方沒考到": "補測", "故意做錯事": "錯誤碼"}

# (類別, 說明, 原本, 改成)
MUTANTS = [
    ("Math", "除法加倍時不檢查溢位", "if ((y < x) | (y > -1)) {", "if (y < x) {"),
    ("Math", "除法忘了補負號", "return -quotient;", "return quotient;"),
    ("Math", "開根號不檢查溢位", "if ((square > 0) & ~(square > x))", "if (~(square > x))"),
    ("Math", "乘法用「大於 0」判斷位元", "if (~((y & powersOfTwo[i]) = 0)) {", "if (((y & powersOfTwo[i]) > 0) | (i > 15)) {"),
    ("Memory", "歸還時什麼都不做", "let block = o - 2;", "if (true) { return; }\n        let block = o - 2;"),
    ("Memory", "歸還時不合併", "if ((block + 2 + ram[block + 1]) = next) {", "if (false) {"),
    ("Memory", "切的時候少算標籤 2 格", "let ram[block + 1] = ram[block + 1] - (size + 2);", "let ram[block + 1] = ram[block + 1] - size;"),
    ("String", "setInt 沒有清掉原本的字", "let count = 0;\n        if (val < 0)", "if (val < 0)"),
    ("String", "intValue 遇到非數字不停", "{ let stop = true; }", "{ let i = i + 1; }"),
    ("Output", "右下角印完不繞回", "if (row = 22) { let row = 0; }", "if (row = 23) { let row = 0; }"),
    ("Output", "倒退不擦字", "        do Output.drawChar(32);\n", ""),
    ("Screen", "只塗一格時沒有套右邊界", "if (first = last) { let left = left & right; }", ""),
    ("Screen", "往上的線畫成往下", "else { let nextRow = -32; }", "else { let nextRow = 32; }"),
    ("Screen", "線超過第 15 位時沒換格", "let address = address + 1;\n                }\n            } else {", "}\n            } else {"),
    ("Keyboard", "不等放開按鍵", "while (~(Keyboard.keyPressed() = 0)) { }", ""),
    ("Keyboard", "刪到空了還繼續倒退", "if (line.length() > 0) {\n                    do line.eraseLastChar();\n                    do Output.backSpace();\n                }",
     "if (line.length() > 0) { do line.eraseLastChar(); }\n                do Output.backSpace();"),
    ("Sys", "Memory 太晚準備", "do Memory.init();\n        do Math.init();", "do Math.init();\n        do Memory.init();"),
    ("Sys", "報錯時用字串常數", "do Output.printChar(69);\n        do Output.printChar(82);\n        do Output.printChar(82);", 'do Output.printString("ERR");'),
    ("Output", "印字時不保留另外半格", "(screen[address] & keep) | (map[i] & ~keep)", "map[i] & ~keep"),
]


def write_os(folder, mutant=None):
    for source in (ROOT / "os").glob("*.jack"):
        shutil.copy(source, folder)
    if mutant:
        name, note, old, new = mutant
        path = Path(folder, f"{name}.jack")
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            sys.exit(f"{note}：OS 改過了，要改壞的地方有 {text.count(old)} 處：{old}")
        path.write_text(text.replace(old, new), encoding="utf-8")


def run_tests(mutant=None):
    with tempfile.TemporaryDirectory(prefix="p12_mutant_") as folder:
        write_os(folder, mutant)
        compile_official(folder)   # 改壞的版本要能編譯，否則每個測試都會失敗，不算抓到
        for path in Path(folder).glob("*.vm"):
            path.unlink()
        done = subprocess.run([ROOT / "run_tests.sh"], capture_output=True, text=True, timeout=600,
                              env={**os.environ, "JACK_OS": folder, "EMULATOR_TIMEOUT": "30"})
    failed, section = {name: [] for name in SECTIONS.values()}, ""
    for line in done.stdout.splitlines():
        if line.startswith("== "):
            section = next(short for key, short in SECTIONS.items() if key in line)
        elif match := re.match(r"FAIL\s+(\S+)", line):
            failed[section].append(match[1])
    return done.returncode, failed


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(write_os(sys.argv[1], MUTANTS[-1]))
    if run_tests()[0]:
        sys.exit("沒改壞的 OS 就已經不通過，先修好測試，否則每種錯都會看似被抓到")
    missed = 0
    with ThreadPoolExecutor(1) as pool:   # 每次測試本身就會同時開十幾個模擬器
        for (name, note, *_), (code, failed) in zip(MUTANTS, pool.map(run_tests, MUTANTS)):
            missed += not code
            print("抓到" if code else "漏掉", f"{name}：{note}", sep="  ")
            for section, names in failed.items():
                print(f"      {section} {len(names):2}  {'、'.join(names[:4])}{'…' if len(names) > 4 else ''}", flush=True)
    print(f"-- {len(MUTANTS) - missed}/{len(MUTANTS)} 種錯被抓到")
    sys.exit(bool(missed))
