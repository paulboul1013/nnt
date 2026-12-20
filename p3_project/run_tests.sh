#!/usr/bin/env bash
# 用官方桌面版模擬器測試 Project 3。用法：./run_tests.sh [測試名稱...]，不給名稱則測全部。
# a 的測試零件全是自製晶片（p1、p2、p3），只有 Nand 和 DFF 是內建的。
# b 的測試照官方設計，另外用內建的 RAM64（BUILTIN_RAM64=0 可改用自製的 RAM64，但很慢）。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
p1="$root/../p1_project"; p2="$root/../p2_project"
[ $# -eq 0 ] && set -- Bit Register RAM8 RAM64 PC PC-hold RAM512 RAM4K RAM16K
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
cp -r "$p1/downloads/nand2tetris/tools" "$work/tools"   # 模擬器會改寫自己的設定檔，所以用副本
mkdir "$work/a" "$work/b"
for d in a b; do cp "$p1"/chips/*.hdl "$p2"/chips/*.hdl "$root/chips/$d"/*.{hdl,tst,cmp} "$work/$d"/; done
[ "${BUILTIN_RAM64:-1}" = 0 ] && cp "$root"/chips/a/*.hdl "$work/b"/
fail=0
for t in "$@"; do
  d=a; [ -f "$work/b/$t.tst" ] && d=b
  start=$SECONDS
  msg="$(sh "$work/tools/HardwareSimulator.sh" "$work/$d/$t.tst" 2>&1 | tail -1)"
  if [[ "$msg" == *"Comparison ended successfully"* ]]; then r=PASS; else r=FAIL; fail=$((fail+1)); fi
  printf '%-4s  %s/%-9s %s (%ds)\n' "$r" "$d" "$t" "$msg" $((SECONDS - start))
done
echo "-- $(($# - fail))/$# 通過"
[ "$fail" -eq 0 ]
