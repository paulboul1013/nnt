"""檢查翻譯器的命令列行為：輸出放哪裡、什麼時候寫 bootstrap、出錯時怎麼辦。

用法：python3 check_cli.py VMTranslator.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import subprocess
import sys
import tempfile
from pathlib import Path

translator = Path(sys.argv[1]).resolve()
SYS = "function Sys.init 0\nlabel END\ngoto END\n"
MAIN = "function Main.main 0\npush constant 7\nreturn\n"


def check(name, note, files, argument, expected, bootstrap=None, cwd=".", error=None):
    """expected 是該產生的 .asm；None 表示應該失敗，而且不留下任何 .asm。error 是錯誤訊息裡該出現的字。"""
    with tempfile.TemporaryDirectory(prefix="p8_cli_") as folder:
        root = Path(folder)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text, encoding="latin-1")   # é 在這裡是不合法的 UTF-8
        command = [sys.executable, str(translator)] + ([] if argument is None else [argument])
        done = subprocess.run(command, cwd=root / cwd, capture_output=True, text=True, timeout=30)
        made = [str(p.relative_to(root)) for p in root.rglob("*.asm")]
        if expected is None:
            ok = done.returncode != 0 and not made and "Traceback" not in done.stderr and error in done.stderr
        else:
            ok = done.returncode == 0 and made == [expected]
            if ok:
                code = [line for line in (root / expected).read_text().split("\n") if line and not line.startswith("//")]
                ok = (code[:4] == ["@256", "D=A", "@SP", "M=D"]) == bootstrap
        detail = f"；結束碼 {done.returncode}，產生 {made}，{done.stderr.strip()[-80:]!r}"
        print("PASS" if ok else "FAIL", name, note + ("" if ok else detail), sep="\t")


two = {"Prog/Sys.vm": SYS, "Prog/Main.vm": MAIN}
check("OneFile", "輸入一個檔：同資料夾的 .asm，沒有 bootstrap", two, "Prog/Main.vm", "Prog/Main.asm", False)
check("Folder", "輸入資料夾：資料夾/資料夾.asm，有 bootstrap", two, "Prog", "Prog/Prog.asm", True)
check("FolderSlash", "路徑結尾有斜線", two, "Prog/", "Prog/Prog.asm", True)
check("CurrentFolder", "沒有參數：翻譯目前的資料夾", two, None, "Prog/Prog.asm", True, cwd="Prog")
check("OneFileFolder", "資料夾只有一個 .vm：沒有 bootstrap", {"Prog/Sys.vm": SYS}, "Prog", "Prog/Prog.asm", False)
check("Latin1Comment", "註解裡有非 UTF-8 的字元：照常翻譯", {"A.vm": "push constant 7 // caf\xe9\n"}, "A.vm", "A.asm", False)
check("EmptyFolder", "資料夾沒有 .vm：回報錯誤", {"Prog/a.txt": ""}, "Prog", None, error="Prog")
check("Missing", "檔案不存在：回報錯誤", {}, "None.vm", None, error="None.vm")
check("BadCommand", "指令錯誤：指出檔名和行號，不留 .asm", {**two, "Prog/Main.vm": MAIN + "jump X\n"}, "Prog", None, error="Main.vm:4")
