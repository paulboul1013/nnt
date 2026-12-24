"""用官方 VM 模擬器執行 .vm，再把 RAM 和螢幕讀回來。

不開視窗時，模擬器不會自動提供 OS，所以把官方的 8 個 OS .vm 放進程式的資料夾一起載入。
"""
import os
import re
import shutil
import signal
import subprocess

from common import SUITE

SCREEN, KEYBOARD = 16384, 24576
TIMEOUT = int(os.environ.get("EMULATOR_TIMEOUT", 40))
CHUNK = 16          # output-list 一次最多約 20 格
BOOT = 1_100_000    # OS 開機固定約 112 萬步。先用 repeat 走完大半，比每一步都比對函式名稱快十倍以上


def run_script(tools, script, timeout=TIMEOUT):
    """執行 .tst，回傳官方模擬器最後的訊息。沒有跑完就丟出 RuntimeError。"""
    process = subprocess.Popen(["sh", tools / "VMEmulator.sh", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    try:
        output, errors = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)   # 只停 sh 的話，裡面的 java 會一直空轉
        process.communicate()
        raise RuntimeError(f"跑了 {timeout} 秒還沒結束") from None
    if "End of script" not in output:
        raise RuntimeError((errors.strip() or output.strip()).splitlines()[-1][-150:])
    return output.strip()


class Script:
    """一步一步累積模擬器的腳本。腳本不能寫巢狀迴圈，重複的動作直接展開。"""

    def __init__(self):
        self._lines = ["load,", "output-file result.out;"]
        self._reads = []
        self._booted = False

    def set(self, address, value):
        self._lines.append(f"set RAM[{address}] {value};")

    def steps(self, count):
        self._boot()
        self._lines.append(f"repeat {count} {{ vmstep; }}")

    def enter(self, function, stride=1):
        """執行到進入 function。每 stride 步才看一次，比較快；要確定 function 會停留得比 stride 久。"""
        self._boot()
        self._lines.append(f'while currentFunction <> "{function}" {{ {", ".join(["vmstep"] * stride)}; }}')

    def leave(self, function, stride=1):
        """執行到離開 function。"""
        self._lines.append(f'while currentFunction = "{function}" {{ {", ".join(["vmstep"] * stride)}; }}')

    def _boot(self):
        if not self._booted:
            self._booted = True
            self.steps(BOOT)

    def finish(self):
        self.enter("Sys.halt", 32)   # 無窮迴圈，進去就不會出來

    def read(self, addresses):
        self._reads.append(len(addresses))
        for i in range(0, len(addresses), CHUNK):
            cells = " ".join(f"RAM[{a}]%D0.6.0" for a in addresses[i:i + CHUNK])
            self._lines.append(f"output-list {cells};\noutput;")

    def read_screen(self):
        self.read(range(SCREEN, KEYBOARD))

    def run(self, folder, timeout=TIMEOUT):
        """回傳每次 read 讀到的整數。folder 裡要有編譯好的 .vm。"""
        for path in (SUITE / "tools/OS").glob("*.vm"):
            if not (folder / path.name).exists():
                shutil.copy(path, folder)
        (folder / "run.tst").write_text("\n".join(self._lines) + "\n")
        run_script(folder.parent / "tools", folder / "run.tst", timeout)
        rows = (folder / "result.out").read_text().splitlines()[1::2]   # 標題和數值輪流出現
        values = [int(v) for row in rows for v in row.strip("|").split("|")]
        results = []
        for count in self._reads:
            results.append(values[:count])
            values = values[count:]
        return results


def copy_tools(work):
    """模擬器會改寫自己的設定檔，所以用副本。"""
    shutil.copytree(SUITE / "tools", work / "tools")


def load_font():
    """從官方 Output.vm 讀出每個字的 11 列點陣。"""
    text = (SUITE / "tools/OS/Output.vm").read_text().replace("\r", "")
    font = {}
    for block in re.findall(r"((?:push constant \d+\n){12})call Output.create 12", text):
        code, *rows = map(int, re.findall(r"\d+", block))
        font[tuple(rows)] = chr(code) if code < 127 else "■"
    return font


def screen_text(cells, font=load_font()):
    """把螢幕上的字認出來：23 行，每行 64 個字。第一行字從第 1 列像素開始。"""
    lines = []
    for line in range(23):
        text = ""
        for column in range(64):
            words = [cells[(1 + line * 11 + y) * 32 + column // 2] for y in range(11)]
            text += font.get(tuple(w >> (8 * (column % 2)) & 0xFF for w in words), "□")
        lines.append(text.rstrip())
    return [line for line in lines if line]


def black_box(cells, last_row=256):
    """最上面 last_row 列裡，黑色像素的範圍：(左, 上, 右, 下)"""
    rows = [y for y in range(last_row) if any(cells[y * 32:y * 32 + 32])]
    columns = [x for x in range(512) if any(cells[y * 32 + x // 16] >> (x % 16) & 1 for y in rows)]
    return columns[0], rows[0], columns[-1], rows[-1]
