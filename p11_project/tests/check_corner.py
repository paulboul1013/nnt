"""官方測試沒有用到的寫法：編譯 corner/，在官方模擬器執行，和手算的答案比對。

用法：python3 check_corner.py JackCompiler.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import sys
import tempfile
from pathlib import Path

from common import compile_jack, copy_program, report
from emulator import Script, copy_tools

# 照 Main.jack 呼叫 save 的順序：組別 → [(說明, 答案)]
EXPECTED = {
    "Operators": [("1 + 2 * 3 由左往右算", 9), ("20 - 5 - 3", 12), ("-3 + 10", 7), ("-(3 + 10)", -13), ("~5", -6),
                  ("- - 4", 4), ("true", -1), ("~true", 0), ("比較結果用 & 和 ~ 連起來", -1), ("6 | 9", 15), ("-7 / 2", -3)],
    "Arrays": [("a[i] = b[j]", 17), ("a[a[0]] = b[a[0]] + a[a[0] - 1]", 34), ("左右兩邊都呼叫函式，先算左邊", 20),
               ("陣列裡放陣列", 55)],
    "Objects": [("p.minus(q)", -3), ("q.minus(p)", 3), ("呼叫 field 物件的 method", 5), ("沒有點的呼叫", 10),
                ("參數、區域變數和 field 同名", 903), ("field 沒被同名的區域變數改到", 3), ("method 裡建立物件", 705),
                ("static 全班共用", 3), ("static 放物件", 7), ("沒有 field 的類別", 7), ("和 null 比較", -1)],
    "Loops": [("巢狀 while、if、else", 363), ("if 不成立，沒有 else", 4), ("空的大括號", 9), ("else 裡面還有 if", -99),
              ("遞迴", 5050), ("do 一千次，堆疊沒有長高", -1)],
    "Strings": [("字串長度", 8), ("字串裡的 //", 47), ("空字串", 0)]}

names = [(group, note, answer) for group, cases in EXPECTED.items() for note, answer in cases]
with tempfile.TemporaryDirectory(prefix="p11_corner_") as folder:
    work = Path(folder)
    copy_tools(work)
    program = copy_program(Path(__file__).parent / "corner", work / "corner")
    done = compile_jack(Path(sys.argv[1]).resolve(), program)
    script = Script()
    script.finish()
    script.read(range(8000, 8000 + len(names)))
    error, values = done.stderr.strip()[-150:], []
    if not error:
        try:
            [values] = script.run(program)
        except RuntimeError as problem:
            error = str(problem)
for group, cases in EXPECTED.items():
    wrong = error or "；".join(f"{note} 應該是 {answer}，卻是 {value}" for (name, note, answer), value in zip(names, values)
                             if name == group and value != answer)
    report(group, f"{'、'.join(note for note, _ in cases[:3])}…共 {len(cases)} 例", wrong)
