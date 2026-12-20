#!/usr/bin/env bash
# 用官方桌面版硬體模擬器測試 Project 5。用法：./run_tests.sh [測試名稱...]，不給名稱則測全部。
# 邏輯閘和 ALU 用自製的 p1、p2 晶片；暫存器、PC、RAM16K 用內建版，因為測試腳本只能讀內建零件的內部狀態。
# Memory.tst 要有人按 K 和 Y，所以在虛擬螢幕上用 xdotool 送出真的按鍵（見 capture_desktop.sh）。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -eq 0 ] && set -- Memory Memory-kbd CPU CPU-external CPU-ainst ComputerAdd ComputerMax ComputerRect ComputerRect-screen ComputerHello
work="$(mktemp -d /tmp/p5_XXXX)"; trap 'rm -rf "$work"' EXIT
cp -r "$root/../p1_project/downloads/nand2tetris/tools" "$work/tools"   # 模擬器會改寫自己的設定檔，所以用副本
mkdir "$work/chips"; cp "$root"/../p1_project/chips/*.hdl "$root"/../p2_project/chips/*.hdl "${CHIPS:-$root/chips}"/* "$work/chips/"
for t in "$@"; do   # 同時執行
  if [ "$t" = Memory ]; then "$root/capture_desktop.sh" --check
  else timeout 60 sh "$work/tools/HardwareSimulator.sh" "$work/chips/$t.tst"; fi >"$work/$t.log" 2>&1 &
done; wait
fail=0
for t in "$@"; do
  msg="$(tail -1 "$work/$t.log")"
  if [[ "$msg" == *"Comparison ended successfully"* ]]; then r=PASS; else r=FAIL; fail=$((fail+1)); fi
  printf '%-4s  %-20s %s\n' "$r" "$t" "${msg##*/}"
done
echo "-- $(($# - fail))/$# 通過"
[ "$fail" -eq 0 ]
