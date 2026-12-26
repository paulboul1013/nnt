"""全部用自製的工具做出機器碼，在官方 CPU 模擬器上執行：編譯器 p11、OS p12、翻譯器 p8、組譯器 p6。

同一份 .vm 也在官方 VM 模擬器執行、按同樣的鍵，兩邊的畫面要完全相同。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from common import CLASSES, ROOT, SUITE, attempt, build, compile_mine, report, shorten_wait
from emulator import KEYBOARD, Script, copy_tools, screen_text

ROM_SIZE = 32768
TRANSLATOR = ROOT.parent / "p8_project/translator/VMTranslator.py"
ASSEMBLER = ROOT.parent / "p6_project/assembler/HackAssembler.py"
LEFT, RIGHT = 130, 132
# 第幾格畫面按哪個鍵，和 check_programs.py 相同。漏接之前會得 3 分
PONG_KEYS = {8: LEFT, 12: RIGHT, 32: LEFT, 36: RIGHT, 55: LEFT, 59: RIGHT, 75: LEFT, 79: RIGHT, 112: LEFT, 129: RIGHT,
             133: LEFT, 154: RIGHT, 158: LEFT, 179: RIGHT, 183: LEFT, 204: RIGHT, 208: LEFT, 231: RIGHT, 235: LEFT,
             264: RIGHT, 268: LEFT, 291: RIGHT, 320: LEFT, 325: RIGHT, 380: LEFT}


class HackScript(Script):
    """和 Script 用法相同，但執行的是機器碼。CPU 不知道函式名稱，改看 PC 是不是函式的位址。"""

    def __init__(self, program):
        super().__init__()
        self._lines[0] = f"load {program.name},"
        self._address = label_addresses(program.with_suffix(".asm"))

    def enter(self, function, stride=1):
        self._lines.append(f"while PC <> {self._address[function]} {{ ticktock; }}")

    def leave(self, function, stride=1):
        self._lines.append("ticktock;")   # 剛進入函式時才會呼叫，走一步 PC 就不在開頭了

    def run(self, folder, timeout=120):
        (folder / "cpu.tst").write_text("\n".join(self._lines) + "\n")
        done = subprocess.run(["sh", folder.parent / "tools/CPUEmulator.sh", folder / "cpu.tst"],
                              capture_output=True, text=True, timeout=timeout)
        if "End of script" not in done.stdout:
            raise RuntimeError(f"CPU 模擬器：{(done.stderr or done.stdout).strip()[-150:]}")
        rows = (folder / "result.out").read_text().splitlines()[1::2]   # 標題和數值輪流出現
        values = iter([int(v) for row in rows for v in row.strip("|").split("|")])
        return [[next(values) for _ in range(count)] for count in self._reads]


def label_addresses(asm):
    """標籤 → 它後面那條指令的 ROM 位址。"""
    addresses, count = {}, 0
    for line in asm.read_text(encoding="utf-8").splitlines():
        if line.startswith("("):
            addresses[line.strip("()")] = count
        elif not line.startswith("//"):
            count += 1
    return addresses


def pong(script):
    script.enter("Sys.wait", 32)
    for frame in range(1, max(PONG_KEYS) + 2):
        script.set(KEYBOARD, PONG_KEYS.get(frame, 0))
        script.leave("Sys.wait", 32)
        script.enter("Sys.wait", 32)
        if frame % 100 == 0:
            script.read_screen()
    script.finish()


def play(name, scenario, expected):
    folder = build(work / name, SUITE / "projects/11" / name, CLASSES, compile_mine)
    shorten_wait(folder)   # 只改一個常數，不影響指令數
    for tool, source in [(TRANSLATOR, folder), (ASSEMBLER, folder / f"{name}.asm")]:
        done = subprocess.run([sys.executable, tool, source], capture_output=True, text=True, timeout=60)
        if done.returncode:
            return done.stderr.strip()[-200:]
    program = folder / f"{name}.hack"
    size = len(program.read_text().splitlines())
    if size > ROM_SIZE:
        return f"{size} 條指令，超過 ROM 的 {ROM_SIZE} 條"
    screens = []
    for script in (Script(), HackScript(program)):
        scenario(script)
        script.read_screen()
        screens.append(script.run(folder))
    if screens[0] != screens[1]:
        return "和 VM 模擬器的畫面不同"
    lines = [line.strip() for line in screen_text(screens[1][-1])]
    if not set(expected) <= set(lines):
        return f"畫面不對：{lines}"


work = Path(tempfile.mkdtemp(prefix="p12_hack_"))
copy_tools(work)
problems = 0
for name, note, *rest in [("Seven", "印出 7", Script.finish, ["7"]),
                          ("Pong", "按左右鍵 25 次，Game Over、Score: 3", pong, ["Game Over", "Score: 3"])]:
    name, note, problem = attempt(name, f"{note}；畫面和 VM 模擬器相同", play, name, *rest)
    report(name, note, problem)
    problems += problem is not None
shutil.rmtree(work)
sys.exit(problems > 0)
