#!/usr/bin/env bash
# 測試 Jack 編譯器：編譯後放進官方 VM 模擬器執行，也和官方編譯器逐條比對。用法：./run_tests.sh
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
compiler="${COMPILER:-$root/compiler/JackCompiler.py}"   # 可換成別的版本，確認測試抓得到錯
work="$(mktemp -d /tmp/p11_XXXX)" || exit 1; trap 'rm -rf "${work:?}"' EXIT
export PYTHONDONTWRITEBYTECODE=1

for t in programs equivalent corner snippets cli; do
  python3 "$root/tests/check_$t.py" "$compiler" >"$work/$t" 2>"$work/$t.log" || { echo "$t" >>"$work/broken"; tail -3 "$work/$t.log"; } &
done; wait

pass=0; total=0
section() {
  local status name note; echo "== $1"
  while IFS=$'\t' read -r status name note; do
    total=$((total+1)); [ "$status" = PASS ] && pass=$((pass+1)); printf '%-4s  %-16s %s\n' "$status" "$name" "$note"
  done <"$work/$2"
}
section "官方測試程式：在官方 VM 模擬器執行" programs
section "和官方編譯器逐條比對" equivalent
section "補測（非官方）：官方沒用到的寫法，在官方 VM 模擬器執行" corner
section "補測（非官方）：手寫的預期指令" snippets
section "補測（非官方）：命令列與錯誤訊息" cli
echo "-- $pass/$total 通過"
[ ! -f "$work/broken" ] || { echo "測試程式中途停掉：$(tr '\n' ' ' <"$work/broken")"; exit 1; }
[ "$total" -gt 0 ] && [ "$pass" -eq "$total" ]
