"""18 種錯誤碼：故意做錯事，畫面要出現 ERR 和代碼，然後停住。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。"""
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import CLASSES, attempt, build, report
from emulator import Script, copy_tools, screen_text

# (類別, 代碼, 會出錯的寫法)。代碼出自 Jack OS Error Codes.pdf
ERRORS = [("Sys", 1, "do Sys.wait(-1);"), ("Array", 2, "let a = Array.new(0);"), ("Math", 3, "let i = 5 / i;"),
          ("Math", 4, "let i = Math.sqrt(-1);"), ("Memory", 5, "let i = Memory.alloc(-1);"),
          ("Memory", 6, "let i = Memory.alloc(15000);"), ("Memory", 6, "let i = Memory.alloc(32767);"),
          ("Memory", 6, 'while (true) { let s = "leak"; }'), ("Screen", 7, "do Screen.drawPixel(512, 0);"),
          ("Screen", 7, "do Screen.drawPixel(0, -1);"), ("Screen", 8, "do Screen.drawLine(0, 0, 0, 256);"),
          ("Screen", 9, "do Screen.drawRectangle(5, 5, 4, 9);"), ("Screen", 9, "do Screen.drawRectangle(0, 0, 512, 9);"),
          ("Screen", 12, "do Screen.drawCircle(-1, 9, 1);"), ("Screen", 13, "do Screen.drawCircle(9, 9, 10);"),
          ("Screen", 13, "do Screen.drawCircle(256, 128, 32767);"), ("Screen", 13, "do Screen.drawCircle(9, 9, -1);"),
          ("String", 14, "let s = String.new(-1);"), ("String", 15, "let i = s.charAt(2);"),
          ("String", 15, "let i = s.charAt(-1);"), ("String", 16, "do s.setCharAt(2, 65);"),
          ("String", 17, "do s.appendChar(65); do s.appendChar(65);"),
          ("String", 18, "do s.eraseLastChar(); do s.eraseLastChar(); do s.eraseLastChar();"),
          ("String", 19, "do s.setInt(-123);"), ("Output", 20, "do Output.moveCursor(23, 0);"),
          ("Output", 20, "do Output.moveCursor(0, 64);")]
CHOICE = 8000   # 測試腳本在這裡填號碼，選要做錯哪一件事

branches = "\n".join(f"if (choice = {i}) {{ {code} }}" for i, (_, _, code) in enumerate(ERRORS))
SOURCE = {"Main": f"""class Main {{ function void main() {{
    var int choice, i; var String s; var Array a;
    let choice = Memory.peek({CHOICE});
    let s = String.new(3); do s.appendChar(65); do s.appendChar(65);
    {branches}
    do Output.printString("no error");
    return; }} }}"""}


def run(i):
    folder = work / f"error_{i}"
    shutil.copytree(work / "all", folder)
    script = Script()
    script.set(CHOICE, i)
    script.finish()
    script.read_screen()
    text, code = screen_text(script.run(folder)[0]), ERRORS[i][1]
    return None if text == [f"ERR{code}"] else f"「{ERRORS[i][2]}」應該印 ERR{code}，卻是 {text}"


work = Path(tempfile.mkdtemp(prefix="p12_errors_"))
copy_tools(work)
build(work / "all", SOURCE)
with ThreadPoolExecutor(3) as pool:
    problems = [job.result()[2] for job in [pool.submit(attempt, "", "", run, i) for i in range(len(ERRORS))]]
for name in CLASSES:
    mine = [(code, problem) for (owner, code, _), problem in zip(ERRORS, problems) if owner == name]
    if mine:
        codes = sorted({code for code, _ in mine})
        report(name, f"錯誤碼 {'、'.join(map(str, codes))}，{len(mine)} 例", next((p for _, p in mine if p), None))
shutil.rmtree(work)
