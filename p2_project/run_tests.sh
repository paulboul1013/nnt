#!/usr/bin/env bash
# 用官方桌面版模擬器測試 Project 2。用法：./run_tests.sh [測試名稱...]，不給名稱則測全部。
# 在暫存目錄合併 p1 與 p2 的 .hdl，所以零件全是自製晶片，只有 Nand 是內建的。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
p1="$root/../p1_project"
sim="$p1/downloads/nand2tetris/tools/HardwareSimulator.sh"
[ $# -eq 0 ] && set -- HalfAdder FullAdder Add16 Inc16 ALU-basic ALU ALU-zr
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
cp "$p1"/chips/*.hdl "$root"/chips/*.{hdl,tst,cmp} "$work"/
for t in "$@"; do sh "$sim" "$work/$t.tst" >"$work/$t.log" 2>&1 & done; wait
fail=0
for t in "$@"; do
  msg="$(tail -1 "$work/$t.log")"
  if [[ "$msg" == *"Comparison ended successfully"* ]]; then r=PASS; else r=FAIL; fail=$((fail+1)); fi
  printf '%-4s  %-10s %s\n' "$r" "$t" "$msg"
done
echo "-- $(($# - fail))/$# 通過"
[ "$fail" -eq 0 ]
