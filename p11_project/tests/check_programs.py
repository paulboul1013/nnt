"""把六個官方測試程式編譯後，放進官方 VM 模擬器執行，檢查螢幕和 RAM。

用法：python3 check_programs.py JackCompiler.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
每個程式要過兩關：結果符合自己推算的預期值；最後的整個螢幕（8192 格）和官方編譯器編出來的完全相同。
另外 Project 12 有三個程式附官方答案 .cmp，直接用官方腳本比對。
"""
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import SUITE, compile_jack, compile_official, copy_program, report
from emulator import KEYBOARD, Script, black_box, copy_tools, run_script, screen_text

compiler = Path(sys.argv[1]).resolve()
work = Path(tempfile.mkdtemp(prefix="p11_programs_"))
NEW_LINE, LEFT, UP, RIGHT, DOWN = 128, 130, 131, 132, 133


def frames(script, count):
    """遊戲每一格畫面呼叫一次 Sys.wait，每次上千步。停在 Sys.wait 裡，這一格就都畫好了。"""
    for _ in range(count):
        script.leave("Sys.wait", 32)
        script.enter("Sys.wait", 32)


def seven(script):
    script.finish()
    return lambda text, reads: (f"螢幕顯示 {'、'.join(text)}", text == ["7"])


def complex_arrays(script):
    script.finish()

    def check(text, reads):
        pairs = [re.fullmatch(r"Test \d: expected result: (-?\d+); actual result: (-?\d+)", line) for line in text]
        return ("實際值 " + "、".join(p[2] if p else "?" for p in pairs) + "，都等於預期值",
                [p and p.groups() for p in pairs] == [(n, n) for n in ("5", "40", "0", "77", "110")])
    return check


def average(script):
    for key in [ord("3"), NEW_LINE, *b"10", NEW_LINE, *b"20", NEW_LINE, *b"33", NEW_LINE]:
        script.enter("Keyboard.keyPressed")   # 還在印字的時候按鍵會漏掉，等它真的來讀鍵盤
        script.set(KEYBOARD, key)
        script.steps(2000)
        script.set(KEYBOARD, 0)
        script.steps(2000)
    script.finish()
    return lambda text, reads: ("輸入 10、20、33，" + (text or [""])[-1],
                                text == ["How many numbers? 3", "Enter a number: 10", "Enter a number: 20",
                                         "Enter a number: 33", "The average is 21"])


def square(script):
    """按鍵 → 停下來看方塊的範圍 (左, 上, 右, 下)。方塊每格畫面走 2 像素，按下後的第一格還照舊方向走。"""
    script.enter("Sys.wait", 32)
    script.read_screen()
    expected = [(0, 0, 30, 30)]
    for key, count, box in [(RIGHT, 21, (40, 0, 70, 30)), (DOWN, 11, (44, 20, 74, 50)),
                            (ord("X"), 2, (44, 26, 76, 58)), (ord("Z"), 2, (44, 32, 74, 62)),
                            (LEFT, 6, (34, 36, 64, 66)), (UP, 11, (30, 16, 60, 46))]:
        script.set(KEYBOARD, key)
        frames(script, count)
        script.read_screen()
        expected.append(box)
        script.set(KEYBOARD, 0)
        frames(script, 1)
    script.set(KEYBOARD, ord("Q"))
    frames(script, 2)
    script.set(KEYBOARD, 0)
    script.finish()

    def check(text, reads):
        boxes = [black_box(cells) for cells in reads]
        return "右、下、x、z、左、上各按一次，方塊的 7 個位置都對，q 離開", boxes == expected
    return check


# 第幾格畫面按哪個鍵。漏接之前會得 3 分，也就是球碰到球拍 3 次
PONG_KEYS = {8: LEFT, 12: RIGHT, 32: LEFT, 36: RIGHT, 55: LEFT, 59: RIGHT, 75: LEFT, 79: RIGHT, 112: LEFT, 129: RIGHT,
             133: LEFT, 154: RIGHT, 158: LEFT, 179: RIGHT, 183: LEFT, 204: RIGHT, 208: LEFT, 231: RIGHT, 235: LEFT,
             264: RIGHT, 268: LEFT, 291: RIGHT, 320: LEFT, 325: RIGHT, 380: LEFT}


def pong(script):
    script.enter("Sys.wait", 32)
    for frame in range(1, max(PONG_KEYS) + 2):
        script.set(KEYBOARD, PONG_KEYS.get(frame, 0))
        frames(script, 1)
    script.finish()

    def check(text, reads):
        text = [line.strip() for line in text if "□" not in line]   # 球、球拍和橫線不是字
        return f"按左右鍵 {len(PONG_KEYS)} 次，畫面顯示 {'、'.join(text)}", text == ["Game Over", "Score: 3"]
    return check


def shorten_wait(folder):
    """Pong 每格畫面等 50 毫秒，在這裡只是空轉。把官方 Sys.wait 的內圈從 50 次改成 1 次，其他不動。"""
    text = (SUITE / "tools/OS/Sys.vm").read_text()
    assert text.count("push constant 50\n") + text.count("push constant 50\r\n") == 1
    (folder / "Sys.vm").write_text(text.replace("push constant 50", "push constant 1"))


def run_both(name, scenario):
    """回傳這個程式的 (說明, 問題)。"""
    def run(kind):
        folder = copy_program(SUITE / "projects/11" / name, work / f"{name}_{kind}")
        if kind == "mine":
            done = compile_jack(compiler, folder)
            if done.returncode:
                raise RuntimeError(done.stderr.strip()[-150:])
        else:
            compile_official(folder)
        if name == "Pong":
            shorten_wait(folder)
        script = Script()
        check = scenario(script)
        script.read_screen()
        return check, script.run(folder)
    with ThreadPoolExecutor(2) as pair:
        mine, official = pair.submit(run, "mine"), pair.submit(run, "official")
        try:
            check, reads = mine.result()
        except RuntimeError as error:
            return "無法執行", str(error)
        note, ok = check(screen_text(reads[-1]), reads[:-1])
        if not ok:
            return note, "和預期不同"
        if reads != official.result()[1]:
            return note, "畫面和官方編譯器的版本不同"
        return note + "；畫面和官方版相同", None


def convert(value):
    """RAM[8000] 放 value，執行後 RAM[8001] 到 RAM[8016] 要是它的 16 個位元，最低位在前。"""
    folder = copy_program(SUITE / "projects/11/ConvertToBin", work / f"ConvertToBin_{value}")
    done = compile_jack(compiler, folder)
    if done.returncode:
        return "無法編譯", done.stderr.strip()[-150:]
    script = Script()
    script.set(8000, value)
    script.finish()
    script.read(range(8001, 8017))
    try:
        [bits] = script.run(folder)
    except RuntimeError as error:
        return "無法執行", str(error)
    note = f"{value} → {''.join(map(str, reversed(bits)))}"
    return note, None if bits == [value >> i & 1 for i in range(16)] else "位元不對"


def answer(name):
    """用官方的 .tst 和 .cmp。只改執行步數：原本的一百萬步是給內建 OS 用的，載入 OS 的 .vm 要跑久一點。"""
    folder = copy_program(SUITE / "projects/12" / name, work / name)
    done = compile_jack(compiler, folder)
    if done.returncode:
        return "無法編譯", done.stderr.strip()[-150:]
    for path in (SUITE / "tools/OS").glob("*.vm"):
        shutil.copy(path, folder)
    shutil.copy(SUITE / "projects/12" / name / f"{name}.cmp", folder)
    script = (SUITE / "projects/12" / name / f"{name}.tst").read_text()
    assert script.count("repeat 1000000 ") == 1
    (folder / f"{name}.tst").write_text(script.replace("repeat 1000000 ", "repeat 3000000 "))
    try:
        message = run_script(work / "tools", folder / f"{name}.tst").splitlines()[-1]
    except RuntimeError as error:
        message = str(error)
    return message, None if message == "End of script - Comparison ended successfully" else "和官方答案不同"


copy_tools(work)
with ThreadPoolExecutor(12) as pool:
    jobs = [(name, pool.submit(run_both, name, scenario)) for name, scenario in
            [("Pong", pong), ("Seven", seven), ("Square", square), ("Average", average), ("ComplexArrays", complex_arrays)]]
    answers = {name: pool.submit(answer, name) for name in ("ArrayTest", "MathTest", "MemoryTest")}
    values = [pool.submit(convert, value) for value in (13, 171, 0, 32767, -1, -32768)]
    results = {name: job.result() for name, job in jobs}
    notes, problems = zip(*[job.result() for job in values])
    results["ConvertToBin"] = "；".join(notes[:2]) + f"；另外 {len(notes) - 2} 個數也對", next(filter(None, problems), None)
for name in ("Seven", "ConvertToBin", "Square", "Average", "Pong", "ComplexArrays"):
    report(name, *results[name])
for name, job in answers.items():
    report(name, *job.result())
shutil.rmtree(work)
