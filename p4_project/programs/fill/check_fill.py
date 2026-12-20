"""Fill 的補測：檢查整個螢幕的 8192 格，官方 FillAutomatic.tst 只看 9 格。

用法：python3 check_fill.py Fill.hack（用官方組譯器產生的機器碼）
這裡用一個小型 Hack 模擬器執行，並確認程式從不寫到變數與螢幕以外的記憶體。
"""
import sys

ALU = lambda x, y, c: (lambda o: ~o if c & 1 else o)(
    (lambda a, b: a + b if c & 2 else a & b)(
        ~(0 if c & 32 else x) if c & 16 else (0 if c & 32 else x),
        ~(0 if c & 8 else y) if c & 4 else (0 if c & 8 else y)))
s16 = lambda v: (v + 32768) % 65536 - 32768

rom = [int(l, 2) for l in open(sys.argv[1]).read().split()]
ram = [0] * 24577
A = D = pc = 0
stray = set()

def run(steps):
    global A, D, pc
    for _ in range(steps):
        i = rom[pc]
        if i < 32768:
            A = i; pc += 1; continue
        out = s16(ALU(D, ram[A] if i & 4096 else A, i >> 6 & 63))
        addr = A
        if i & 8:
            if not (16 <= addr < 24 or 16384 <= addr < 24576): stray.add(addr)
            ram[addr] = out
        if i & 16: D = out
        if i & 32: A = out & 32767
        pc = addr if (i & 4 and out < 0) or (i & 2 and out == 0) or (i & 1 and out > 0) else pc + 1

ok = True
# 字母 K、空白、Enter、左方向鍵、F12，以及每次放開
for key in (0, 75, 0, 32, 0, 128, 0, 130, 0, 152, 0):
    ram[24576] = key
    run(250_000)                       # 足夠塗完兩輪以上
    want = -1 if key else 0
    bad = sum(v != want for v in ram[16384:24576])
    ok &= bad == 0
    print(f"按鍵代碼 {key:>3} -> 應為{'全黑' if key else '全白'}，不符的格數：{bad}/8192")
print("寫到不該寫的位址：", sorted(stray) or "無")
ok &= not stray
print("PASS" if ok else "FAIL")
sys.exit(not ok)
