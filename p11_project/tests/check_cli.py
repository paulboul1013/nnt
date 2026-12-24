"""檢查編譯器的命令列行為：輸出放哪裡、出錯時怎麼辦。

用法：python3 check_cli.py JackCompiler.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import compile_jack, report

compiler = Path(sys.argv[1]).resolve()
MAIN = "class Main {\n  function void main() {\n    return;\n  }\n}\n"


def check(name, note, files, arguments, expected, cwd=".", error=None):
    """expected 是該產生的 .vm；error 是錯誤訊息裡該出現的字，None 表示應該成功。"""
    with tempfile.TemporaryDirectory(prefix="p11_cli_") as folder:
        root = Path(folder)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text)
        done = compile_jack(compiler, *arguments, cwd=root / cwd)
        made = sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and str(p.relative_to(root)) not in files)
        kept = all((root / path).read_text() == text for path, text in files.items())
        ok = made == expected and kept and "Traceback" not in done.stderr and (
            done.returncode == 0 if error is None else done.returncode != 0 and error in done.stderr)
        return name, note, None if ok else f"結束碼 {done.returncode}，產生 {made}，{done.stderr.strip()[-120:]!r}"


two = {"Prog/Main.jack": MAIN, "Prog/A.jack": "class A {}", "Prog/note.txt": "x"}
CASES = [
    ("OneFile", "輸入一個檔：只產生同資料夾的 Main.vm", two, ["Prog/Main.jack"], ["Prog/Main.vm"]),
    ("Folder", "輸入資料夾：每個 .jack 一個 .vm，不理其他檔案", two, ["Prog"], ["Prog/A.vm", "Prog/Main.vm"]),
    ("CurrentFolder", "路徑是 .", two, ["."], ["Prog/A.vm", "Prog/Main.vm"], "Prog"),
    ("EmptyFolder", "資料夾沒有 .jack：回報錯誤", {"Prog/a.txt": ""}, ["Prog"], [], ".", "Prog"),
    ("Missing", "檔案不存在：回報錯誤", {}, ["None.jack"], [], ".", "None.jack"),
    ("NotJack", "不是 .jack：回報錯誤", {"a.txt": MAIN}, ["a.txt"], [], ".", "a.txt"),
    ("KeepOld", "出錯時，舊的 .vm 原封不動", {"A.jack": "class A {", "A.vm": "old"}, ["A.jack"], [], ".", "A.jack:1")]

# 錯誤的程式：要指出行號，不能默默接受。名稱 → (說明, 第幾行, 程式)
BAD = {
    "NoBrace": ("while 少了左大括號", 3, MAIN.replace("return;", "while (true) return; }")),
    "NoSemicolon": ("少了分號，下一個 token 才發現", 4, MAIN.replace("return;", "return")),
    "ExtraText": ("類別後面還有東西", 6, MAIN + "}"),
    "LetNumber": ("let 5 = x", 3, MAIN.replace("return;", "let 5 = x;")),
    "DoExpression": ("do 後面不是呼叫", 3, MAIN.replace("return;", "do x + 1;")),
    "Undeclared": ("讀取沒有宣告過的變數", 3, MAIN.replace("return;", "return foo;")),
    "UndeclaredLet": ("寫入沒有宣告過的變數", 3, MAIN.replace("return;", "let foo = 1; return;")),
    "OldLocal": ("用到上一個子程式的區域變數", 3, "class Main {\n function void f() { var int x; return; }\n function int g() { return x; }\n}")}
CASES += [(name, note, {"Main.jack": code}, ["Main.jack"], [], ".", f"Main.jack:{line}: ") for name, (note, line, code) in BAD.items()]
with ThreadPoolExecutor(8) as pool:
    for result in pool.map(lambda case: check(*case), CASES):
        report(*result)
