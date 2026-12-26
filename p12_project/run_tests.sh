#!/usr/bin/env bash
# 測試 Jack OS：編譯後放進官方 VM 模擬器執行，和官方答案、官方 OS 的畫面比對。用法：./run_tests.sh
# 環境變數 JACK_OS 可以換成別的版本，確認測試抓得到錯。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
work="$(mktemp -d /tmp/p12_XXXX)" || exit 1; trap 'rm -rf "${work:?}"' EXIT
export PYTHONDONTWRITEBYTECODE=1

for t in official programs corner errors; do
  python3 "$root/tests/check_$t.py" >"$work/$t" 2>"$work/$t.log" || { echo "$t" >>"$work/broken"; tail -3 "$work/$t.log"; } &
done; wait

pass=0; total=0
section() {
  local status name note; echo "== $1"
  while IFS=$'\t' read -r status name note; do
    total=$((total+1)); [ "$status" = PASS ] && pass=$((pass+1)); printf '%-4s  %-14s %s\n' "$status" "$name" "$note"
  done <"$work/$2"
}
section "官方測試：在官方 VM 模擬器執行" official
section "真正的程式：自製 OS 和官方 OS 比對" programs
section "補測（非官方）：官方沒考到的情況" corner
section "補測（非官方）：故意做錯事，要印出錯誤碼" errors
echo "-- $pass/$total 通過"
[ ! -f "$work/broken" ] || { echo "測試程式中途停掉：$(tr '\n' ' ' <"$work/broken")"; exit 1; }
[ "$total" -gt 0 ] && [ "$pass" -eq "$total" ]
