#!/usr/bin/env bash
# 翻譯測試程式，放進官方桌面版 CPU 模擬器執行。用法：./run_tests.sh
# 官方測試比對 .cmp；補測沒有 .cmp，改和官方 VM 模擬器直接跑同一份 .vm 的結果比對。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
translator="${TRANSLATOR:-$root/translator/VMTranslator.py}"   # 可換成別的版本，確認測試抓得到錯
suite="$root/../p1_project/downloads/nand2tetris"
work="$(mktemp -d /tmp/p7_XXXX)"; trap 'rm -rf "$work"' EXIT
cp -r "$suite/tools" "$work/tools"   # 模擬器會改寫自己的設定檔，所以用副本
official=(SimpleAdd StackTest BasicTest PointerTest StaticTest)
extra=(Compare Arithmetic Unary Temp Segments Pointer Static Format)
for t in "${official[@]}"; do cp "$suite"/projects/7/*/"$t"/* "$work/"; done
python3 "$root/tests/make_extra.py" "$work" || exit 1

run() {   # 翻譯後在 CPU 模擬器執行；補測另外在 VM 模擬器執行
  python3 "$translator" "$work/$1.vm" >"$work/$1.log" 2>&1 &&
    timeout 60 sh "$work/tools/CPUEmulator.sh" "$work/$1.tst" >"$work/$1.log" 2>&1
  [ -z "$2" ] || timeout 60 sh "$work/tools/VMEmulator.sh" "$work/$1VME.tst" >"$work/$1.vm.log" 2>&1
}
for t in "${official[@]}"; do run "$t" & done
for t in "${extra[@]}"; do run "$t" vm & done; wait

pass=0; total=0
result() { total=$((total+1)); [ "$1" = PASS ] && pass=$((pass+1)); printf '%-4s  %-12s %s\n' "$@"; }
size() { echo "$(grep -vcE '^(//|\()' "$work/$1.asm") 條組合語言"; }
echo "== 官方測試程式"
for t in "${official[@]}"; do
  msg="$(tail -1 "$work/$t.log")"
  if [[ "$msg" == *"Comparison ended successfully"* ]] && diff -q --strip-trailing-cr "$work/$t.cmp" "$work/$t.out" >/dev/null
  then result PASS "$t" "$(size "$t")，${msg##*- }"; else result FAIL "$t" "${msg##*/}"; fi
done
echo "== 補測（非官方）"
for t in "${extra[@]}"; do
  want="$work/$t.vm.out"; got="$work/$t.cpu.out"
  if [ ! -s "$want" ]; then result FAIL "$t" "VM 模擬器沒有輸出：$(tail -1 "$work/$t.vm.log")"
  elif [ ! -s "$got" ]; then result FAIL "$t" "沒有輸出：$(tail -1 "$work/$t.log")"
  elif cmp -s "$want" "$got"; then result PASS "$t" "$(size "$t")，$(grep -oE -- '-?[0-9]+ *\|' <(grep -v RAM "$got") | wc -l) 格 RAM 與 VM 模擬器相同"
  else result FAIL "$t" "與 VM 模擬器不同：$(diff "$want" "$got" | sed -n '2p;/^>/{p;q}' | tr -s ' \n' ' ')"; fi
done
echo "-- $pass/$total 通過"
[ "$pass" -eq "$total" ]
