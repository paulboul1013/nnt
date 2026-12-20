#!/usr/bin/env bash
# 用官方桌面版 CPU 模擬器測試 Project 4，再跑 Fill 的全螢幕補測。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
work="$(mktemp -d /tmp/p4_XXXX)"; trap 'rm -rf "$work"' EXIT
# 目錄名稱不能有「.」：官方組譯器會從路徑的第一個點切斷檔名
cp -r "$root/../p1_project/downloads/nand2tetris/tools" "$root/programs" "$work/"  # 模擬器會改寫自己的設定檔，所以用副本
fail=0
for t in mult/Mult mult/Mult-hold fill/FillAutomatic; do
  msg="$(sh "$work/tools/CPUEmulator.sh" "$work/programs/$t.tst" 2>&1 | tail -1)"
  if [[ "$msg" == *"Comparison ended successfully"* ]]; then r=PASS; else r=FAIL; fail=1; fi
  printf '%-4s  %-18s %s\n' "$r" "$t" "$msg"
done
echo "-- Fill 全螢幕補測"
sh "$work/tools/Assembler.sh" "$work/programs/fill/Fill.asm" >/dev/null
python3 "$work/programs/fill/check_fill.py" "$work/programs/fill/Fill.hack" || fail=1
exit $fail
