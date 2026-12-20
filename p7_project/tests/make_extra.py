"""產生補測：每個測試一份 .vm，加上 VM 模擬器和 CPU 模擬器各一份腳本，輸出同樣的 RAM。

用法：python3 make_extra.py 資料夾。VM 模擬器的輸出就是標準答案，不必自己算。
"""
import sys
from pathlib import Path


def push(value):
    """推入任意 16 位元整數。VM 只能推 0 到 32767，負的要自己算。"""
    if value == -32768:
        return ["push constant 32767", "neg", "push constant 1", "sub"]
    return [f"push constant {abs(value)}"] + (["neg"] if value < 0 else [])


def fill(segment, indexes, first):
    """從 first 開始，依序把數字存進各格。"""
    return [line for n, i in enumerate(indexes) for line in (f"push constant {first + n}", f"pop {segment} {i}")]


MAX_CYCLES = 30000   # 程式沒有迴圈，跑完後 PC 繼續往後走，走到 32767 模擬器會報錯
STACK = [0, 256]   # SP 和堆疊底
VALUES = [0, 1, -1, 5, -3, 20000, -20000, 32767, -32767, -32768]
PAIRS = [(x, y) for x in VALUES for y in VALUES]


def every_pair(commands):
    return [line for x, y in PAIRS for command in commands for line in push(x) + push(y) + [command]]


# 名稱 → (VM 指令, 要比對的 RAM 位址)
TESTS = {
    "Compare": (every_pair(["eq", "gt", "lt"]), [0, *range(256, 256 + 3 * len(PAIRS))]),
    "Arithmetic": (every_pair(["add", "sub", "and", "or"]), [0, *range(256, 256 + 4 * len(PAIRS))]),
    "Unary": ([line for x in VALUES for c in ("neg", "not") for line in push(x) + [c]],
              [0, *range(256, 256 + 2 * len(VALUES))]),
    # temp 全部存滿再做其他 pop，確認沒有借用 temp 當暫存
    "Temp": (fill("temp", range(8), 10) + fill("local", [2], 99) + [f"push temp {i}" for i in range(8)],
             [0, *range(5, 13), 302, *range(256, 264)]),
    "Segments": ([line for n, s in enumerate(["local", "argument", "this", "that"])
                  for line in fill(s, [0, 1, 7], 100 * (n + 1)) + [f"push {s} {i}" for i in (0, 1, 7)]],
                 [*range(5), *range(256, 268), 300, 301, 307, 400, 401, 407, 3000, 3001, 3007, 3010, 3011, 3017]),
    # 指標改過再改回來，this、that 要跟著換地方
    "Pointer": ([line for p, s in ((0, "this"), (1, "that")) for line in [
                    "push constant 3030", f"pop pointer {p}", "push constant 7", f"pop {s} 0",
                    "push constant 3040", f"pop pointer {p}", "push constant 8", f"pop {s} 0",
                    "push constant 3030", f"pop pointer {p}", f"push {s} 0", f"push pointer {p}"]],
                [*range(5), *range(256, 260), 3030, 3040]),
    "Static": (fill("static", [0, 1, 100], 5) + ["push static 0", "push static 1", "sub", "push static 100"],
               STACK + [257]),
    "Format": (["// 整行註解", "", "push constant 7 // 行尾註解", "\tpush\tconstant   8\t", "  add//緊貼的註解",
                "push  constant 1", "   "], STACK + [257]),
}

out = Path(sys.argv[1])
for name, (lines, addresses) in TESTS.items():
    count = sum(bool(line.split("//")[0].strip()) for line in lines)
    newline = "\r\n" if name == "Format" else "\n"
    (out / f"{name}.vm").write_text(newline.join(lines), encoding="utf-8", newline="")   # 檔尾沒有換行
    output = "".join(
        "output-list " + " ".join(f"RAM[{a}]%D1.6.1" for a in addresses[i:i + 10]) + ";\noutput;\n"
        for i in range(0, len(addresses), 10))
    registers = {"sp": 256, "local": 300, "argument": 400, "this": 3000, "that": 3010}
    vm_setup = "".join(f"set {r} {v}, " for r, v in registers.items())
    cpu_setup = "".join(f"set RAM[{i}] {v}, " for i, v in enumerate(registers.values()))
    (out / f"{name}VME.tst").write_text(
        f"load {name}.vm, output-file {name}.vm.out, {vm_setup}\nrepeat {count} {{ vmstep; }}\n{output}")
    (out / f"{name}.tst").write_text(
        f"load {name}.asm, output-file {name}.cpu.out, {cpu_setup}\nrepeat {min(count * 40, MAX_CYCLES)} {{ ticktock; }}\n{output}")
