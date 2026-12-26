"""官方的八個測試，再加 MemoryDiag。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。

每個都跑兩次：只換一個類別（其他七個用官方的）、八個全部換成自己的。
"""
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import CLASSES, SUITE, attempt, build, report
from emulator import KEYBOARD, Script, copy_tools, pixels, run_script, screen_text
from shapes import draw

work = Path(tempfile.mkdtemp(prefix="p12_official_"))
TESTS = SUITE / "projects/12"
NEW_LINE, BACKSPACE = 128, 129


def compare(folder, mine):
    """用官方的 .tst 和 .cmp。官方 OS 開機就要 110 萬步，超過腳本的 100 萬步，所以有用到官方類別時要加長。"""
    name = Path(folder).name
    target = build(work / f"{name}_{len(mine)}", TESTS / folder, mine)
    for path in (SUITE / "tools/OS").glob("*.vm"):
        if not (target / path.name).exists():
            shutil.copy(path, target)
    shutil.copy(TESTS / folder / f"{name}.cmp", target)
    script = (TESTS / folder / f"{name}.tst").read_text()
    assert script.count("repeat 1000000 ") == 1
    if mine != CLASSES:
        script = script.replace("repeat 1000000 ", "repeat 3000000 ")
    (target / f"{name}.tst").write_text(script)
    message = run_script(work / "tools", target / f"{name}.tst").splitlines()[-1]
    return None if message == "End of script - Comparison ended successfully" else message


def run(name, mine, keys=None):
    script = Script()
    if keys:
        keys(script)
    script.finish()
    script.read_screen()
    return script.run(build(work / f"{name}_{len(mine)}", TESTS / name, mine))[-1]


def show(name, mine, expected, keys=None):
    """畫面上的字要對，而且整個螢幕 8192 格都和官方 OS 相同。"""
    cells = run(name, mine, keys)
    text = screen_text(cells)
    if text != expected:
        return "多出或少了：" + "、".join(sorted(set(text) ^ set(expected)))[:150]
    return None if cells == official[name].result() else "字對了，但畫面和官方 OS 不同"


def press(script, *keys):
    for key in keys:
        script.enter("Keyboard.keyPressed")   # 還在印字的時候按鍵會漏掉，等它真的來讀鍵盤
        script.set(KEYBOARD, key)
        script.steps(3000)
        script.set(KEYBOARD, 0)
        script.steps(3000)


def type_all(script):
    """每一題都先答錯一次，並用倒退鍵改正。"""
    press(script, ord("x"), ord(" "), ord("4"), ord("3"))
    press(script, *b"JILL", NEW_LINE, *b"JAX", BACKSPACE, *b"CK", NEW_LINE)
    press(script, *b"321", NEW_LINE, *b"-329", BACKSPACE, *b"123", NEW_LINE)


STRING = ["new,appendChar: abcde", "setInt: 12345", "setInt: -32767", "length: 5", "charAt[2]: 99",
          "setCharAt(2,'-'): ab-de", "eraseLastChar: ab-d", "intValue: 456", "intValue: -32123",
          "backSpace: 129", "doubleQuote: 34", "newLine: 128"]
OUTPUT = ["A" + " " * 62 + "B", "0123456789", "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz",
          "!#$%&'()*+,-./:;<=>?@[]^_`{|}~\"", "-12346789", "C" + " " * 62 + "D"]
KEYS = ["keyPressed test:", "Please press the 'space' key", "Please press the 'space' key", "ok", "readChar test:",
        "(Verify that the pressed character is echoed to the screen)",
        "Please press the number '3': 4", "Please press the number '3': 3", "ok", "readLine test:",
        "(Verify echo and usage of 'backspace')", "Please type 'JACK' and press enter: JILL",
        "Please type 'JACK' and press enter: JACK", "ok", "readInt test:", "(Verify echo and usage of 'backspace')",
        "Please type '-32123' and press enter: 321", "Please type '-32123' and press enter: -32123", "ok",
        "Test completed successfully"]


def house(mine):
    """ScreenTest 的 15 個圖形照定義重畫一次，每個點都要相同。"""
    rays = [(140, 26, 140, 6), (163, 35, 178, 20), (174, 60, 194, 60), (163, 85, 178, 100),
            (140, 94, 140, 114), (117, 85, 102, 100), (106, 60, 86, 60), (117, 35, 102, 20)]
    expected = draw([("drawLine", 0, 220, 511, 220), ("drawRectangle", 280, 90, 410, 220), ("setColor", False),
                     ("drawRectangle", 350, 120, 390, 219), ("drawRectangle", 292, 120, 332, 150), ("setColor", True),
                     ("drawCircle", 360, 170, 3), ("drawLine", 280, 90, 345, 35), ("drawLine", 345, 35, 410, 90),
                     ("drawCircle", 140, 60, 30), *[("drawLine", *ray) for ray in rays]])
    wrong = pixels(run("ScreenTest", mine)) ^ expected
    return f"{len(wrong)} 個點不對" if wrong else None


def wait(mine):
    """放開按鍵後，等待期間不能提早印出訊息。真正的秒數要在桌面版量，見 capture_desktop.sh。"""
    script = Script()
    press(script, ord("a"))
    script.enter("Sys.wait")
    script.steps(600_000)      # 官方的 Sys.wait(2000) 約 90 萬步
    script.read_screen()
    script.finish()
    script.read_screen()
    before, after = map(screen_text, script.run(build(work / f"SysTest_{len(mine)}", TESTS / "SysTest", mine)))
    if len(before) != 2:
        return "沒有等待就印出訊息"
    return None if after == [*before, "Time is up. Make sure that 2 seconds elapsed."] else f"最後的畫面是 {after}"


CASES = [("MemoryTest", "Memory", "官方答案 .cmp", lambda mine: compare("MemoryTest", mine)),
         ("MemoryDiag", "Memory", "官方答案 .cmp，會檢查重疊和重複利用", lambda mine: compare("MemoryTest/MemoryDiag", mine)),
         ("ArrayTest", "Array", "官方答案 .cmp", lambda mine: compare("ArrayTest", mine)),
         ("MathTest", "Math", "官方答案 .cmp", lambda mine: compare("MathTest", mine)),
         ("StringTest", "String", "12 行都對，每個像素和官方 OS 相同", lambda mine: show("StringTest", mine, STRING)),
         ("OutputTest", "Output", "四個角落和 95 個字都對，每個像素和官方 OS 相同", lambda mine: show("OutputTest", mine, OUTPUT)),
         ("ScreenTest", "Screen", "房子和太陽的每個像素都符合定義", house),
         ("KeyboardTest", "Keyboard", "每題先答錯再用倒退鍵改正，四個 ok，每個像素和官方 OS 相同",
          lambda mine: show("KeyboardTest", mine, KEYS, type_all)),
         ("SysTest", "Sys", "放開按鍵後先等待，才印出訊息", wait)]

copy_tools(work)
with ThreadPoolExecutor(5) as pool:
    official = {name: pool.submit(run, name, [], keys) for name, keys in
                [("KeyboardTest", type_all), ("StringTest", None), ("OutputTest", None)]}
    jobs = [(pool.submit(attempt, name, f"只換 {one}", test, [one]), pool.submit(attempt, name, "全部換掉", test, CLASSES), note)
            for name, one, note, test in CASES]
    for *pair, note in jobs:
        (name, one, first), (_, everything, second) = (job.result() for job in pair)
        report(name, f"{one}、{everything}：{note}", first and f"{one}：{first}" or second and f"{everything}：{second}")
shutil.rmtree(work)
