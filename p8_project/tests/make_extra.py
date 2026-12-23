"""產生補測：每個測試一個資料夾，裡面有 .vm，加上 VM 模擬器和 CPU 模擬器各一份腳本，輸出同樣的 RAM。

用法：python3 make_extra.py 資料夾，會印出測試名稱。VM 模擬器的輸出就是標準答案，不必自己算。
每個測試都有兩個以上的 .vm，所以一定會用到 bootstrap。
"""
import sys
from pathlib import Path

END = "label END; goto END"   # 模擬器跑固定步數，程式做完後要原地等


def vm(text):
    """用分號隔開的 VM 指令；單獨的數字代表推入那個數。VM 不能直接推負數，要自己取負。"""
    lines = []
    for item in filter(None, map(str.strip, text.replace("\n", ";").split(";"))):
        if item.lstrip("-").isdecimal():
            lines += [f"push constant {item.lstrip('-')}"] + ["neg"] * item.startswith("-")
        else:
            lines.append(item)
    return "\n".join(lines) + "\n"


# 名稱 → ({檔名: VM 程式}, 結果有幾格, CPU 要跑幾個週期)。結果從 RAM[261] 往上疊
TESTS = {
    # 只要不是 0 就要跳，不能只認 -1 或正數；沒跳也要彈出。跳了得 78，沒跳得 79
    "IfValues": ({
        "Sys": "function Sys.init 0;" + "".join(f"{v}; call Main.pick 1;" for v in (0, 1, -1, 2, -2, 32767, -32767)) + END,
        "Main": """function Main.pick 0; 77; push argument 0; if-goto YES
                   2; add; return
                   label YES; 1; add; return"""}, 7, 4000),
    # 兩個檔案、三個函式都用同樣的標籤，比較指令也分散在各檔案
    "LabelScope": ({
        "Sys": f"function Sys.init 0; 3; call A.down 1; 4; call B.down 1; 5; call B.up 1; {END}",
        "A": """function A.down 1; label LOOP; push argument 0; 0; eq; if-goto END
                push local 0; 10; add; pop local 0; push argument 0; 1; sub; pop argument 0; goto LOOP
                label END; push local 0; return""",
        "B": """function B.down 1; label LOOP; push argument 0; 1; lt; if-goto END
                push local 0; 100; add; pop local 0; push argument 0; 1; sub; pop argument 0; goto LOOP
                label END; push local 0; return
                function B.up 2; label LOOP; push local 1; push argument 0; eq; if-goto END
                push local 0; 1000; add; pop local 0; push local 1; 1; add; pop local 1; goto LOOP
                label END; push local 0; return"""}, 3, 8000),
    # 0 到 3 個引數、0 到 9 個區域變數；同一個函式裡重複呼叫；caller 暫放的值不能被動到
    "Arguments": ({
        "Sys": f"""function Sys.init 0; 11; call Main.none 0; call Main.none 0
                   1; 2; call Main.two 2; 7; 8; 9; call Main.three 3; call Main.none 0; {END}""",
        "Main": """function Main.none 0; 40; return
                   function Main.two 9; push local 0; push local 8; add; push argument 0; add; push argument 1; sub; return
                   function Main.three 1; push argument 2; pop local 0; push argument 0; push argument 1; call Main.two 2
                   push local 0; add; push argument 1; add; return"""}, 6, 6000),
    # 被呼叫的函式改掉 THIS、THAT 和 temp，回來後指標要還原，temp 不還原
    "Pointers": ({
        "Sys": f"""function Sys.init 0; 3000; pop pointer 0; 3010; pop pointer 1; 5; pop this 2; 6; pop that 3; 1; pop temp 7
                   3000; call Main.change 1
                   push pointer 0; push pointer 1; push this 2; push that 3; push temp 7; {END}""",
        "Main": """function Main.change 0; 4000; pop pointer 0; 4010; pop pointer 1; 8; pop this 2; 9; pop that 3
                   2; pop temp 7; push this 2; push that 3; add; return"""}, 6, 4000),
    # 遞迴 30 層，加上兩個檔案的函式互相呼叫
    "Recursion": ({
        "Sys": f"function Sys.init 0; 30; call Main.sum 1; 9; call Main.even 1; 10; call Main.even 1; {END}",
        "Main": """function Main.sum 0; push argument 0; if-goto MORE; 0; return
                   label MORE; push argument 0; push argument 0; 1; sub; call Main.sum 1; add; return
                   function Main.even 0; push argument 0; if-goto MORE; 1; return
                   label MORE; push argument 0; 1; sub; call Other.odd 1; return""",
        "Other": """function Other.odd 0; push argument 0; if-goto MORE; 0; return
                    label MORE; push argument 0; 1; sub; call Main.even 1; return"""}, 3, 20000),
    # 三個檔案都用 static 0；B.set 還會透過 A.set 改到 A 的
    "Statics": ({
        "Sys": f"""function Sys.init 0; 1; pop static 0; 2; call A.set 1; pop temp 0; 3; call B.set 1; pop temp 0
                   push static 0; call A.get 0; call B.get 0; {END}""",
        "A": """function A.set 0; push argument 0; pop static 0; 0; return
                function A.get 0; push static 0; return""",
        "B": """function B.set 0; push argument 0; pop static 0; 50; call A.set 1; return
                function B.get 0; push static 0; return"""}, 3, 4000),
}

out = Path(sys.argv[1])
for name, (files, results, cycles) in TESTS.items():
    folder = out / name
    folder.mkdir()
    for stem, text in files.items():
        (folder / f"{stem}.vm").write_text(vm(text), encoding="utf-8")
    addresses = [0, 1, 2, *range(261, 261 + results)]   # SP、LCL、ARG 和結果
    output = f"output-list {' '.join(f'RAM[{a}]%D1.6.1' for a in addresses)};\noutput;\n"
    # VM 模擬器從 Sys.init 開始，SP = 261 等於 bootstrap 已經推入 5 格
    (folder / f"{name}VME.tst").write_text(
        f"load, output-file vm.out, set sp 261, set local 261, set argument 256,\nrepeat 3000 {{ vmstep; }}\n{output}")
    # 堆疊先放垃圾，才看得出區域變數有沒有清成 0。SP 由 bootstrap 設定，這裡不設
    garbage = " ".join(f"set RAM[{a}] -1," for a in range(256, 300))
    (folder / f"{name}.tst").write_text(
        f"load {name}.asm, output-file cpu.out, {garbage}\nrepeat {cycles} {{ ticktock; }}\n{output}")
    print(name)
