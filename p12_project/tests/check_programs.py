"""把真正的程式放到自己的 OS 上跑，按同樣的鍵，畫面要和官方 OS 完全相同。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。

每個程式跑三次：官方 OS、自製 OS、自製 OS 再加上 p11 自製的編譯器。
"""
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import CLASSES, ROOT, SUITE, attempt, build, compile_mine, compile_official, report, shorten_wait
from emulator import KEYBOARD, Script, copy_tools, screen_text

work = Path(tempfile.mkdtemp(prefix="p12_programs_"))
NEW_LINE, LEFT, UP, RIGHT, DOWN = 128, 130, 131, 132, 133


def frames(script, count):
    """遊戲每一格畫面呼叫一次 Sys.wait。停在 Sys.wait 裡，這一格就都畫好了。"""
    for _ in range(count):
        script.leave("Sys.wait", 32)
        script.enter("Sys.wait", 32)


def average(script):
    for key in [ord("3"), NEW_LINE, *b"10", NEW_LINE, *b"20", NEW_LINE, *b"33", NEW_LINE]:
        script.enter("Keyboard.keyPressed")
        script.set(KEYBOARD, key)
        script.steps(3000)
        script.set(KEYBOARD, 0)
        script.steps(3000)
    script.finish()


def square(script):
    script.enter("Sys.wait", 32)
    for key, count in [(RIGHT, 21), (DOWN, 11), (ord("X"), 2), (ord("Z"), 2), (LEFT, 6), (UP, 11)]:
        script.set(KEYBOARD, key)
        frames(script, count)
        script.read_screen()
        script.set(KEYBOARD, 0)
        frames(script, 1)
    script.set(KEYBOARD, ord("Q"))
    frames(script, 2)
    script.set(KEYBOARD, 0)
    script.finish()


# 第幾格畫面按哪個鍵，和 p11 相同。漏接之前會得 3 分
PONG_KEYS = {8: LEFT, 12: RIGHT, 32: LEFT, 36: RIGHT, 55: LEFT, 59: RIGHT, 75: LEFT, 79: RIGHT, 112: LEFT, 129: RIGHT,
             133: LEFT, 154: RIGHT, 158: LEFT, 179: RIGHT, 183: LEFT, 204: RIGHT, 208: LEFT, 231: RIGHT, 235: LEFT,
             264: RIGHT, 268: LEFT, 291: RIGHT, 320: LEFT, 325: RIGHT, 380: LEFT}


def pong(script):
    script.enter("Sys.wait", 32)
    for frame in range(1, max(PONG_KEYS) + 2):
        script.set(KEYBOARD, PONG_KEYS.get(frame, 0))
        frames(script, 1)
        if frame % 100 == 0:
            script.read_screen()
    script.finish()


def snake(script):
    """p9 的自動駕駛貪食蛇，不用按鍵。"""
    script.enter("Sys.wait", 32)
    for _ in range(4):
        frames(script, 60)
        script.read_screen()


def play(name, source, scenario, expected):
    def run(kind, mine, compiler):
        folder = build(work / f"{name}_{kind}", source, mine, compiler)
        shorten_wait(folder)
        script = Script()
        scenario(script)
        script.read_screen()
        return script.run(folder)
    with ThreadPoolExecutor(3) as pool:
        official = pool.submit(run, "official", [], compile_official)
        versions = {"自製 OS": pool.submit(run, "mine", CLASSES, compile_official),
                    "自製 OS 加自製編譯器": pool.submit(run, "chain", CLASSES, compile_mine)}
        lines = [line.strip() for line in screen_text(official.result()[-1]) if "□" not in line]
        if expected and not set(expected) <= set(lines):
            return f"官方 OS 的畫面就不對：{lines}"
        for kind, job in versions.items():
            if job.result() != official.result():
                return f"{kind}的畫面和官方 OS 不同"


JACK = SUITE / "projects/11"
CASES = [("Pong", "按左右鍵 25 次，Game Over、Score: 3", JACK / "Pong", pong, ["Game Over", "Score: 3"]),
         ("Square", "方向鍵和 x、z，方塊的 6 個位置", JACK / "Square", square, None),
         ("Average", "輸入 10、20、33，The average is 21", JACK / "Average", average, ["The average is 21"]),
         ("ComplexArrays", "五項的實際值都等於預期值", JACK / "ComplexArrays", Script.finish,
          ["Test 5: expected result: 110; actual result: 110"]),
         ("Snake", "p9 自己寫的自動駕駛貪食蛇，跑 240 格畫面", ROOT.parent / "p9_project/snake_auto", snake, None)]

copy_tools(work)
with ThreadPoolExecutor(2) as pool:
    for job in [pool.submit(attempt, name, note, play, name, *rest) for name, note, *rest in CASES]:
        name, note, problem = job.result()
        report(name, f"{note}；畫面和官方 OS 相同", problem)
shutil.rmtree(work)
