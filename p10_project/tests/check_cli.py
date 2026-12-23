"""檢查分析器的命令列行為：輸出放哪裡、出錯時怎麼辦。

用法：python3 check_cli.py JackAnalyzer.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import sys
import tempfile
from pathlib import Path

from common import analyze, report

analyzer = Path(sys.argv[1]).resolve()
MAIN = "class Main {\n  function void main() {\n    return;\n  }\n}\n"


def check(name, note, files, arguments, expected, cwd=".", error=None):
    """expected 是該產生的 .xml；error 是錯誤訊息裡該出現的字，None 表示應該成功。"""
    with tempfile.TemporaryDirectory(prefix="p10_cli_") as folder:
        root = Path(folder)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text)
        done = analyze(analyzer, *arguments, cwd=root / cwd)
        made = sorted(str(p.relative_to(root)) for p in root.rglob("*.xml") if str(p.relative_to(root)) not in files)
        kept = all((root / path).read_text() == text for path, text in files.items() if error or not path.endswith(".xml"))
        ok = made == expected and kept and "Traceback" not in done.stderr and (
            done.returncode == 0 if error is None else done.returncode != 0 and error in done.stderr)
        report(name, note, None if ok else f"結束碼 {done.returncode}，產生 {made}，{done.stderr.strip()[-120:]!r}")


two = {"Prog/Main.jack": MAIN, "Prog/A.jack": "class A {}", "Prog/note.txt": "x"}
check("OneFile", "輸入一個檔：只產生同資料夾的 Main.xml", two, ["Prog/Main.jack"], ["Prog/Main.xml"])
check("Folder", "輸入資料夾：每個 .jack 一個 .xml，不理其他檔案", two, ["Prog"], ["Prog/A.xml", "Prog/Main.xml"])
check("CurrentFolder", "路徑是 .", two, ["."], ["Prog/A.xml", "Prog/Main.xml"], cwd="Prog")
check("Tokens", "加上 --tokens：只產生 T.xml", two, ["--tokens", "Prog"], ["Prog/AT.xml", "Prog/MainT.xml"])
check("EmptyFolder", "資料夾沒有 .jack：回報錯誤", {"Prog/a.txt": ""}, ["Prog"], [], error="Prog")
check("Missing", "檔案不存在：回報錯誤", {}, ["None.jack"], [], error="None.jack")
check("NotJack", "不是 .jack：回報錯誤", {"a.txt": MAIN}, ["a.txt"], [], error="a.txt")
check("KeepOld", "出錯時，舊的 .xml 原封不動", {"A.jack": "class A {", "A.xml": "old"}, ["A.jack"], [], error="A.jack:1")

# 語法錯誤：要指出行號，不能默默接受。名稱 → (說明, 第幾行, 程式)
BAD = {
    "NoBrace": ("while 少了左大括號（投影片 p20）", 3, MAIN.replace("return;", "while (g = 100) let x = x - r; }")),
    "NoLastBrace": ("少了最後一個右大括號", 4, MAIN.rstrip()[:-1]),
    "ExtraText": ("類別後面還有東西", 6, MAIN + "}"),
    "LetNumber": ("let 5 = x", 3, MAIN.replace("return;", "let 5 = x;")),
    "DoExpression": ("do 後面不是呼叫", 3, MAIN.replace("return;", "do x + 1;")),
    "StringBrace": ("字串 \"{\" 不能當成大括號", 3, MAIN.replace("return;", 'while (x) "{" }')),
    "OpenComment": ("註解沒有結尾", 3, MAIN.replace("return;", "/* return;")),
    "OpenString": ("字串沒有結尾", 3, MAIN.replace("return;", 'return "abc;')),
    "BigNumber": ("整數超過 32767", 3, MAIN.replace("return;", "return 32768;")),
    "Empty": ("空的檔案", 1, "")}
for name, (note, line, code) in BAD.items():
    check(name, note, {"Main.jack": code}, ["Main.jack"], [], error=f"Main.jack:{line}: ")
