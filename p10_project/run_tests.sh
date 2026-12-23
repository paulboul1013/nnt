#!/usr/bin/env bash
# 測試語法分析器。用法：./run_tests.sh
# 官方測試要通過官方的 TextComparer，還要和官方答案逐字相同（TextComparer 不管空白，抓不到字串裡少了空白）。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
analyzer="${ANALYZER:-$root/analyzer/JackAnalyzer.py}"   # 可換成別的版本，確認測試抓得到錯
suite="$root/../p1_project/downloads/nand2tetris"
work="$(mktemp -d /tmp/p10_XXXX)" || exit 1; trap 'rm -rf "${work:?}"' EXIT
export PYTHONDONTWRITEBYTECODE=1

official() {   # 在副本上執行，不會蓋掉同名的官方答案
  local folder="$1" answers="$suite/projects/10/$1" d="$work/$1" answer name log count
  mkdir "$d"; cp "$answers"/*.jack "$d"
  python3 "$analyzer" --tokens "$d" 2>"$d/log" && python3 "$analyzer" "$d" 2>>"$d/log"
  for answer in "$answers"/*.xml; do
    name="$(basename "$answer")"
    if [ ! -f "$d/$name" ]; then printf 'FAIL\t%s\t沒有輸出：%s\n' "$folder/$name" "$(tail -1 "$d/log")"; continue; fi
    log="$(sh "$suite/tools/TextComparer.sh" "$d/$name" "$answer" 2>&1 | tr -d '\r' | head -1)"
    count="$(wc -l <"$d/$name")"
    if [ "$log" != "Comparison ended successfully" ]; then printf 'FAIL\t%s\t%s\n' "$folder/$name" "$log"
    elif ! diff -q --strip-trailing-cr "$d/$name" "$answer" >/dev/null; then printf 'FAIL\t%s\t空白和官方答案不同\n' "$folder/$name"
    else printf 'PASS\t%s\t%s 行，%s\n' "$folder/$name" "$count" "$log"; fi
  done
}

for t in ExpressionLessSquare Square ArrayTest; do official "$t" >"$work/$t.tsv" & done
for t in trees cli; do python3 "$root/tests/check_$t.py" "$analyzer" >"$work/$t.tsv" || echo "$t" >>"$work/broken" & done
python3 "$root/tests/check_programs.py" "$analyzer" "$suite" >"$work/programs.tsv" || echo programs >>"$work/broken" &
wait

pass=0; total=0
section() {
  local status name note; echo "== $1"; shift
  while IFS=$'\t' read -r status name note; do
    total=$((total+1)); [ "$status" = PASS ] && pass=$((pass+1)); printf '%-4s  %-36s %s\n' "$status" "$name" "$note"
  done < <(for t in "$@"; do cat "$work/$t.tsv"; done)
}
section "官方測試檔" ExpressionLessSquare Square ArrayTest
section "補測（非官方）：手寫的預期結果" trees
section "補測（非官方）：官方完整程式，還原後重新編譯" programs
section "補測（非官方）：命令列與錯誤訊息" cli
echo "-- $pass/$total 通過"
[ ! -f "$work/broken" ] || { echo "測試程式中途停掉：$(tr '\n' ' ' <"$work/broken")"; exit 1; }
[ "$total" -gt 0 ] && [ "$pass" -eq "$total" ]
