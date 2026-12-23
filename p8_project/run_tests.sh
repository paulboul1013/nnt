#!/usr/bin/env bash
# 翻譯測試程式，放進官方桌面版 CPU 模擬器執行。用法：./run_tests.sh
# 官方測試比對 .cmp；補測沒有 .cmp，改和官方 VM 模擬器直接跑同一份 .vm 的結果比對。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export TRANSLATOR="${TRANSLATOR:-$root/translator/VMTranslator.py}"   # 可換成別的版本，確認測試抓得到錯
suite="$root/../p1_project/downloads/nand2tetris"
work="$(mktemp -d /tmp/p8_XXXX)" || exit 1; trap 'rm -rf "${work:?}"' EXIT
cp -r "$suite/tools" "$work/tools"   # 模擬器會改寫自己的設定檔，所以用副本
files=(BasicLoop FibonacciSeries SimpleFunction)      # 輸入一個 .vm 檔
folders=(NestedCall FibonacciElement StaticsTest)     # 輸入資料夾
for t in "${files[@]}" "${folders[@]}"; do cp -r "$suite"/projects/8/*/"$t" "$work/$t"; done
python3 "$root/tests/make_extra.py" "$work" >"$work/extra" || exit 1   # 產生到一半失敗就停，不能只跑剩下的
mapfile -t extra <"$work/extra"

run() {   # 測試名稱、翻譯器的輸入、是否也在 VM 模擬器執行
  local d="$work/$1"
  timeout 60 python3 "$TRANSLATOR" "$2" >"$d/log" 2>&1 &&
    timeout 60 sh "$work/tools/CPUEmulator.sh" "$d/$1.tst" >"$d/log" 2>&1
  [ -z "$3" ] || timeout 60 sh "$work/tools/VMEmulator.sh" "$d/$1VME.tst" >"$d/vm.log" 2>&1
}
for t in "${files[@]}"; do run "$t" "$work/$t/$t.vm" & done
for t in "${folders[@]}"; do run "$t" "$work/$t" & done; wait
for t in "${extra[@]}"; do run "$t" "$work/$t" vm & done; wait

pass=0; total=0
result() { total=$((total+1)); [ "$1" = PASS ] && pass=$((pass+1)); printf '%-4s  %-17s %s\n' "$@"; }
size() { echo "$(grep -vcE '^(//|\()' "$work/$1/$1.asm") 條組合語言"; }
echo "== 官方測試程式"
for t in "${files[@]}" "${folders[@]}"; do
  d="$work/$t"; msg="$(tail -1 "$d/log")"
  if [[ "$msg" == *"Comparison ended successfully"* ]] && diff -q --strip-trailing-cr "$d/$t.cmp" "$d/$t.out" >/dev/null
  then result PASS "$t" "$(size "$t")，${msg##*- }"; else result FAIL "$t" "${msg##*/}"; fi
done
echo "== 補測（非官方）：和 VM 模擬器比對"
for t in "${extra[@]}"; do
  want="$work/$t/vm.out"; got="$work/$t/cpu.out"
  if [ ! -s "$want" ]; then result FAIL "$t" "VM 模擬器沒有輸出：$(tail -1 "$work/$t/vm.log")"
  elif [ ! -s "$got" ]; then result FAIL "$t" "沒有輸出：$(tail -1 "$work/$t/log")"
  elif cmp -s "$want" "$got"; then result PASS "$t" "$(size "$t")，$(grep -v RAM "$got" | grep -oE -- '-?[0-9]+ *\|' | wc -l) 格 RAM 與 VM 模擬器相同"
  else result FAIL "$t" "與 VM 模擬器不同：$(diff "$want" "$got" | sed -n '2p;/^>/{p;q}' | tr -s ' \n' ' ')"; fi
done
echo "== 補測（非官方）：命令列"
python3 "$root/tests/check_cli.py" "$TRANSLATOR" >"$work/cli" || exit 1
while IFS=$'\t' read -r status name note; do result "$status" "$name" "$note"; done <"$work/cli"
echo "-- $pass/$total 通過"
[ "$pass" -eq "$total" ]
