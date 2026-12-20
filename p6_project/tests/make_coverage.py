"""產生補測用的 .asm：四支官方程式沒測到的 comp、dest、jump、預定義符號和格式。"""
import sys
from pathlib import Path

COMP = "0 1 -1 D A M !D !A !M -D -A -M D+1 A+1 M+1 D-1 A-1 M-1 D+A D+M D-A D-M A-D M-D D&A D&M D|A D|M".split()
DEST = ["", "M=", "D=", "MD=", "A=", "AM=", "AD=", "AMD="]   # 官方桌面版只收 MD、AMD，不收 DM、ADM
JUMP = ["", ";JGT", ";JEQ", ";JGE", ";JLT", ";JNE", ";JLE", ";JMP"]
PREDEFINED = [f"R{i}" for i in range(16)] + "SP LCL ARG THIS THAT SCREEN KBD".split()

# 行尾註解、Tab、指令中間的空格、大小寫不同的符號、R16 是變數、檔尾的標籤、檔尾沒有換行
FORMAT = """// 整行註解
@Loop // 行尾註解
@loop
\t@R16\t// Tab
D = M + 1 ; JGT
@ 5
@a.b_c$d:e
(A1)
(B1)   // 連續標籤
@A1
@B1
@LATER
@32767
@007
0;JMP//緊貼的註解
@loop

(LATER)"""

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
(out / "AllC.asm").write_text("".join(f"{d}{c}{j}\n" for c in COMP for d in DEST for j in JUMP))
(out / "Predefined.asm").write_text("".join(f"@{s}\n" for s in PREDEFINED))
(out / "Format.asm").write_text(FORMAT)
(out / "FormatCRLF.asm").write_bytes(FORMAT.replace("\n", "\r\n").encode())
(out / "Empty.asm").write_text("// 沒有指令\n")
