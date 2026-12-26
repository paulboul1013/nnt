"""故意改壞翻譯器，確認測試真的會失敗。

用法：python3 mutants.py              逐一改壞、執行 run_tests.sh，印出每種錯被哪些測試抓到
      python3 mutants.py 名稱 資料夾   只把改壞的翻譯器放進資料夾（錄製失敗的 GIF 用）
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATE = '"@R13", "M=D",\n            f"@{1 + len(SAVED)}", "A=D-A", "D=M", "@R14", "M=D"])   # 沒有引數時，回傳值會蓋掉這一格，要先取出'

# 名稱 → (說明, 檔案, [(原本, 改成)])
MUTANTS = {
    "if-no-pop": ("if-goto 不彈出", "CodeWriter.py", [('POP_D + [f"@{self._scoped(label)}"', '["@SP", "A=M-1", "D=M", f"@{self._scoped(label)}"')]),
    "if-positive": ("if-goto 只認正數", "CodeWriter.py", [('"D;JNE"', '"D;JGT"')]),
    "if-negative": ("if-goto 只認負數", "CodeWriter.py", [('"D;JNE"', '"D;JLT"')]),
    "label-no-scope": ("標籤不加函式名", "CodeWriter.py", [('return f"{self._function}${label}"', "return label")]),
    "local-garbage": ("區域變數沒有清成 0", "CodeWriter.py", [('"A=M-1", "M=0"] * local_count', '"A=M-1"] * local_count')]),
    "arg-no-count": ("算 ARG 時忘了減引數個數", "CodeWriter.py", [("1 + len(SAVED) + argument_count", "1 + len(SAVED)")]),
    "return-late": ("先寫回傳值，再讀返回位址", "CodeWriter.py", [
        (LATE, '"@R13", "M=D"])'),
        ('"@SP", "M=D"])\n        for pointer in reversed', '"@SP", "M=D", "@5", "D=A", "@R13", "A=M-D", "D=M", "@R14", "M=D"])\n        for pointer in reversed')]),
    "restore-order": ("四個指標的還原順序相反", "CodeWriter.py", [("in reversed(SAVED)", "in SAVED")]),
    "return-label": ("返回標籤不遞增", "CodeWriter.py", [("self._return_count += 1", "pass")]),
    "shared-always": ("沒用到也寫共用子程序", "CodeWriter.py", [("self._shared = {}", "self._shared = {CALL: self._write_shared_call, RETURN: self._write_shared_return}")]),
    "bootstrap-jump": ("bootstrap 只跳到 Sys.init，沒有 call", "CodeWriter.py", [('self.writeCall("Sys.init", 0)', 'self._write(["@Sys.init", "0;JMP"])')]),
    "bootstrap-always": ("單一檔案也寫 bootstrap", "VMTranslator.py", [("bootstrap=len(sources) > 1", "bootstrap=True")]),
    "static-shared": ("static 不分檔案", "VMTranslator.py", [("writer.setFileName(source.stem)", "writer.setFileName(target.stem)")]),
}


def build(name, folder):
    _, file, changes = MUTANTS[name]
    for source in (ROOT / "translator").glob("*.py"):
        shutil.copy(source, folder)
    text = (folder / file).read_text(encoding="utf-8")
    for old, new in changes:
        if text.count(old) != 1:
            sys.exit(f"{name}：翻譯器改過了，找不到要改壞的地方：{old}")
        text = text.replace(old, new)
    (folder / file).write_text(text, encoding="utf-8")


if len(sys.argv) == 3:
    build(sys.argv[1], Path(sys.argv[2]))
    sys.exit()



def run_tests(folder):
    return subprocess.run([ROOT / "run_tests.sh"], capture_output=True, text=True, timeout=300,
                          env={**os.environ, "TRANSLATOR": f"{folder}/VMTranslator.py"})


if run_tests(ROOT / "translator").returncode:
    sys.exit("沒改壞的翻譯器就已經不通過，先修好測試環境，否則每種錯都會看似被抓到")
missed = 0
for name, (note, _, _) in MUTANTS.items():
    with tempfile.TemporaryDirectory(prefix="p8_mutant_") as folder:
        build(name, Path(folder))
        done = run_tests(folder)
    groups = [[], []]   # 官方、補測
    for line in done.stdout.splitlines():
        if line.startswith("=="):
            group = groups["補測" in line]
        elif line.startswith("FAIL"):
            group.append(line.split()[1])
    missed += not any(groups)
    print(f"{note}\n    官方：{'、'.join(groups[0]) or '抓不到'}\n    補測：{'、'.join(groups[1]) or '抓不到'}", flush=True)
print(f"-- {len(MUTANTS) - missed}/{len(MUTANTS)} 種錯誤被抓到")
sys.exit(missed > 0)
