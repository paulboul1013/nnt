#!/usr/bin/env bash
# 用官方桌面版模擬器測試晶片。用法：./run_tests.sh [晶片名稱...]，不給名稱則測全部。
# 桌面版會使用 chips/ 裡你自己寫的零件，只有 Nand 是內建的。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sim="$root/downloads/nand2tetris/tools/HardwareSimulator.sh"
all=(Not And Or Xor Mux DMux Not16 And16 Or16 Mux16 Or8Way Mux4Way16 Mux8Way16 DMux4Way DMux8Way)
[ $# -eq 0 ] && set -- "${all[@]}"
fail=0
for c in "$@"; do
  msg="$(sh "$sim" "$root/chips/$c.tst" 2>&1 | tail -1)"
  if [[ "$msg" == *"Comparison ended successfully"* ]]; then r=PASS; else r=FAIL; fail=$((fail+1)); fi
  printf '%-4s  %-10s %s\n' "$r" "$c" "$msg"
done
echo "-- $(($# - fail))/$# 通過"
[ "$fail" -eq 0 ]
