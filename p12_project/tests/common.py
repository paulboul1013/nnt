"""各支測試共用的小工具。"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUITE = ROOT.parent / "p1_project/downloads/nand2tetris"
OS = Path(os.environ.get("JACK_OS", ROOT / "os")).resolve()   # 可換成別的版本，確認測試抓得到錯
CLASSES = ["Memory", "Array", "Math", "String", "Output", "Screen", "Keyboard", "Sys"]
MY_COMPILER = ROOT.parent / "p11_project/compiler/JackCompiler.py"


def compile_official(folder):
    """官方編譯器。有錯時結束碼仍然是 0，錯誤寫在 stderr。"""
    done = subprocess.run(["sh", SUITE / "tools/JackCompiler.sh", folder], capture_output=True, text=True, timeout=60)
    if done.stderr.strip():
        raise RuntimeError(f"官方編譯器：{done.stderr.strip()[-200:]}")


def compile_mine(folder):
    """p11 自己寫的編譯器。"""
    done = subprocess.run([sys.executable, MY_COMPILER, folder], capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise RuntimeError(done.stderr.strip()[-200:])


def build(target, program, mine=CLASSES, compiler=compile_official):
    """把程式和 mine 這幾個自製的 OS 類別放進 target 一起編譯。其餘類別執行時用官方的 .vm。

    program 是資料夾，或是 {類別名稱: 原始碼}。
    """
    target.mkdir(parents=True)
    if isinstance(program, dict):
        for name, text in program.items():
            (target / f"{name}.jack").write_text(text, encoding="utf-8")
    else:
        for path in Path(program).glob("*.jack"):   # 只複製 .jack，不會拿到別人編譯好的 .vm
            shutil.copy(path, target)
    for name in mine:
        shutil.copy(OS / f"{name}.jack", target)
    compiler(target)
    return target


def shorten_wait(folder):
    """遊戲每格畫面都呼叫 Sys.wait，在這裡只是空轉。把內圈的次數改成 1，其他不動。"""
    path = folder / "Sys.vm"
    text = (path if path.exists() else SUITE / "tools/OS/Sys.vm").read_text()
    loops = [line for line in text.splitlines() if line.strip() in ("push constant 550", "push constant 50")]
    assert len(loops) == 1, "Sys.wait 的寫法改了"
    path.write_text(text.replace(loops[0], "push constant 1"))


def report(name, note, problem=None):
    print("FAIL" if problem else "PASS", name, f"{note}：{problem}" if problem else note, sep="\t", flush=True)


def attempt(name, note, test, *arguments):
    """執行一項測試。test 回傳問題，沒有問題就回傳 None。"""
    try:
        problem = test(*arguments)
    except RuntimeError as error:
        problem = str(error)
    return name, note, problem
