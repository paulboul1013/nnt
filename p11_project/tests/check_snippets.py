"""小片段的編譯結果，和手寫的 VM 指令逐行比對。

用法：python3 check_snippets.py JackCompiler.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import SUITE, compile_jack, copy_program, report, write_program

LET = "pop temp 0; pop pointer 1; push temp 0; pop that 0"   # 寫入陣列元素的固定四行


def main(body, variables="int x, y; var Array a, b"):
    """包成 Main.main；x、y、a、b 是 local 0 到 3。"""
    return f"class Main {{ function void main() {{ var {variables}; {body} return; }} }}"


# 名稱 → (說明, [(句子, 預期指令), …])。句子前後的 function、return 由程式補上
STATEMENTS = {
    "Expression": ("投影片 p17、p103", [
        ("let x = x + y - 2;", "push local 0; push local 1; add; push constant 2; sub; pop local 0"),
        ("let x = (x + y) * 2;", "push local 0; push local 1; add; push constant 2; call Math.multiply 2; pop local 0"),
        ("let x = x / -y;", "push local 0; push local 1; neg; call Math.divide 2; pop local 0"),
        ("do Main.f(x, y + 1, -7);", "push local 0; push local 1; push constant 1; add; push constant 7; neg; call Main.f 3; pop temp 0")]),
    "Constants": ("投影片 p83", [
        ("let x = true;", "push constant 1; neg; pop local 0"),
        ("let x = false;", "push constant 0; pop local 0"),
        ("let a = null;", "push constant 0; pop local 2"),
        ('let a = "Hi";', "push constant 2; call String.new 1; push constant 72; call String.appendChar 2; "
                         "push constant 105; call String.appendChar 2; pop local 2")]),
    "If": ("投影片 p31–32", [
        ("if (x < 0) { let y = 0; } else { let y = 1; }",
         "push local 0; push constant 0; lt; not; if-goto L1; push constant 0; pop local 1; goto L2; "
         "label L1; push constant 1; pop local 1; label L2"),
        ("if (x) { }", "push local 0; not; if-goto L1; goto L2; label L1; label L2")]),
    "While": ("投影片 p34–36", [
        ("while (x < 2) { let x = x + 1; }",
         "label L1; push local 0; push constant 2; lt; not; if-goto L2; push local 0; push constant 1; add; pop local 0; goto L1; label L2"),
        ("while (x) { while (y) { } }",
         "label L1; push local 0; not; if-goto L2; label L3; push local 1; not; if-goto L4; goto L3; label L4; goto L1; label L2")]),
    "Array": ("投影片 p70–78", [
        ("let x = a[y];", "push local 2; push local 1; add; pop pointer 1; push that 0; pop local 0"),
        ("let a[2] = x;", f"push local 2; push constant 2; add; push local 0; {LET}"),
        ("let a[x] = b[y];", f"push local 2; push local 0; add; push local 3; push local 1; add; pop pointer 1; push that 0; {LET}")]),
}

# 整個類別 → 預期的整個 .vm
CLASSES = {
    "Object": ("constructor、method、static（投影片 p44–67）", "Point", """
        class Point {
           field int x, y;
           static int pointCount;
           constructor Point new(int ax, int ay) { let x = ax; let y = ay; let pointCount = pointCount + 1; return this; }
           method int distance(Point other) {
              var int dx, dy;
              let dx = x - other.getx();
              let dy = y - other.gety();
              return Math.sqrt((dx * dx) + (dy * dy));
           }
           method void print() { do Output.printInt(x); return; }
        }""", """
        function Point.new 0; push constant 2; call Memory.alloc 1; pop pointer 0; push argument 0; pop this 0; push argument 1;
        pop this 1; push static 0; push constant 1; add; pop static 0; push pointer 0; return;
        function Point.distance 2; push argument 0; pop pointer 0;
        push this 0; push argument 1; call Point.getx 1; sub; pop local 0; push this 1; push argument 1; call Point.gety 1; sub; pop local 1;
        push local 0; push local 0; call Math.multiply 2; push local 1; push local 1; call Math.multiply 2; add; call Math.sqrt 1; return;
        function Point.print 0; push argument 0; pop pointer 0; push this 0; call Output.printInt 1; pop temp 0; push constant 0; return"""),
    "Calls": ("三種呼叫：類別名、變數、沒有點", "Game", """
        class Game {
           field Square square;
           method void run(Square other) { do Game.help(3); do square.moveUp(); do other.moveUp(); do draw(1, 2); return; }
        }""", """
        function Game.run 0; push argument 0; pop pointer 0; push constant 3; call Game.help 1; pop temp 0;
        push this 0; call Square.moveUp 1; pop temp 0; push argument 1; call Square.moveUp 1; pop temp 0;
        push pointer 0; push constant 1; push constant 2; call Game.draw 3; pop temp 0; push constant 0; return"""),
    "Scope": ("每個子程式重新編號，標籤整個檔案不重複", "Main", """
        class Main {
           static int s;
           field int s2; static int t;
           function void f(int a, int b) { var int c; var char d, e; let e = b; if (a) { let t = c; } return; }
           function void g(int b) { var int e; let e = b; if (b) { let s = e; } return; }
        }""", """
        function Main.f 3; push argument 1; pop local 2; push argument 0; not; if-goto L1; push local 0; pop static 1; goto L2; label L1; label L2;
        push constant 0; return;
        function Main.g 1; push argument 0; pop local 0; push argument 0; not; if-goto L3; push local 0; pop static 0; goto L4; label L3; label L4;
        push constant 0; return"""),
}
SEVEN = """function Main.main 0; push constant 1; push constant 2; push constant 3; call Math.multiply 2; add; call Output.printInt 1;
           pop temp 0; push constant 0; return"""   # 投影片 p112


def lines(text):
    return [" ".join(line.split()) for line in text.split(";")]


def compare(folder, name, expected):
    done = compile_jack(compiler, folder)
    if done.returncode:
        return done.stderr.strip()[-150:]
    got = (folder / f"{name}.vm").read_text().splitlines()
    for i in range(max(len(got), len(expected))):
        if got[i:i + 1] != expected[i:i + 1]:
            return f"第 {i + 1} 行應該是 {expected[i:i + 1]}，卻是 {got[i:i + 1]}"


def check(item):
    name, case = item
    folder = work / name
    if name == "Seven":
        return name, "投影片 p112 的標準答案，10 行", compare(copy_program(SUITE / "projects/11/Seven", folder), "Main", lines(SEVEN))
    if name in CLASSES:
        note, file, source, expected = case
        return name, note, compare(write_program({file: source}, folder), file, lines(expected))
    note, cases = case
    problems = []
    for i, (statement, expected) in enumerate(cases):
        problem = compare(write_program({"Main": main(statement)}, folder / str(i)), "Main",
                          ["function Main.main 4", *lines(expected), "push constant 0", "return"])
        if problem:
            problems.append(f"{statement} {problem}")
    return name, f"{note}，{len(cases)} 例", "；".join(problems)


compiler = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(prefix="p11_snippets_") as temporary, ThreadPoolExecutor(8) as pool:
    work = Path(temporary)
    for result in pool.map(check, [("Seven", None), *STATEMENTS.items(), *CLASSES.items()]):
        report(*result)
