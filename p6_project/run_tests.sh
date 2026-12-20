#!/usr/bin/env bash
# 用自製組譯器和官方桌面版組譯器翻譯同一份 .asm，逐位元組比對兩份 .hack。用法：./run_tests.sh
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
asm="${ASSEMBLER:-$root/assembler/HackAssembler.py}"     # 可換成別的版本，確認測試抓得到錯
suite="$root/../p1_project/downloads/nand2tetris"
work="$(mktemp -d /tmp/p6_XXXX)"; trap 'rm -rf "$work"' EXIT
mkdir "$work/mine" "$work/official"
cp "$suite"/projects/6/*/*.asm "$work/mine/"; python3 "$root/tests/make_coverage.py" "$work/mine"
cp "$work"/mine/*.asm "$work/official/"

official=(Add MaxL RectL PongL Max Rect Pong); extra=(AllC Predefined Format FormatCRLF Empty)
for t in "${official[@]}" "${extra[@]}"; do   # 同時執行。官方版出錯時結束碼仍是 0，所以後面只看有沒有產生 .hack
  sh "$suite/tools/Assembler.sh" "$work/official/$t.asm" >"$work/$t.official.log" 2>&1 &
  python3 "$asm" "$work/mine/$t.asm" >"$work/$t.log" 2>&1 &
done; wait

pass=0; total=0
result() { total=$((total+1)); [ "$1" = PASS ] && pass=$((pass+1)); printf '%-4s  %-12s %s\n' "$@"; }
check() {
  local a="$work/mine/$1.hack" b="$work/official/$1.hack"
  if [ ! -f "$b" ]; then result FAIL "$1" "官方版沒有輸出：$(tail -1 "$work/$1.official.log")"
  elif [ ! -f "$a" ]; then result FAIL "$1" "沒有輸出：$(tail -1 "$work/$1.log")"
  elif cmp -s "$a" "$b"; then result PASS "$1" "$(wc -l <"$a") 行，sha256 $(sha256sum "$a" | cut -c1-12) 與官方相同"
  else result FAIL "$1" "第 $(cmp "$a" "$b" 2>&1 | sed 's/.* //') 行起與官方不同"; fi; }
echo "== 官方測試程式"; for t in "${official[@]}"; do check "$t"; done
echo "== 補測（非官方）"; for t in "${extra[@]}"; do check "$t"; done

# 官方桌面版不收 DM、ADM，所以和自己翻的 MD、AMD 比
printf 'MD=M-1\nAMD=D+1;JMP\n' >"$work/mine/MD.asm"; printf 'DM=M-1\nADM=D+1;JMP\n' >"$work/mine/DM.asm"
for t in MD DM; do python3 "$asm" "$work/mine/$t.asm" >"$work/$t.log" 2>&1; done
if [ -s "$work/mine/DM.hack" ] && cmp -s "$work/mine/DM.hack" "$work/mine/MD.hack"; then result PASS DM-ADM "和 MD、AMD 翻出的結果相同"
else result FAIL DM-ADM "$(tail -1 "$work/DM.log")"; fi
echo "-- $pass/$total 通過"
[ "$pass" -eq "$total" ]
