"""各支測試共用的小工具。"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUITE = ROOT.parent / "p1_project/downloads/nand2tetris"


def compile_jack(compiler, *arguments, cwd=None):
    return subprocess.run([sys.executable, str(compiler), *map(str, arguments)], cwd=cwd,
                          capture_output=True, text=True, timeout=60)


def compile_official(folder):
    """官方編譯器。有錯時結束碼仍然是 0，錯誤寫在 stderr。"""
    done = subprocess.run(["sh", SUITE / "tools/JackCompiler.sh", folder], capture_output=True, text=True, timeout=60)
    if done.stderr.strip():
        raise RuntimeError(f"官方編譯器：{done.stderr.strip()[-200:]}")


def copy_program(source, target):
    """只複製 .jack，不會拿到別人編譯好的 .vm。"""
    target.mkdir(parents=True)
    for path in sorted(Path(source).glob("*.jack")):
        shutil.copy(path, target)
    return target


def write_program(files, target):
    target.mkdir(parents=True)
    for name, text in files.items():
        (target / f"{name}.jack").write_text(text, encoding="utf-8")
    return target


def report(name, note, problem=None):
    print("FAIL" if problem else "PASS", name, f"{note}：{problem}" if problem else note, sep="\t", flush=True)
