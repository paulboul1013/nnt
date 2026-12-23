#!/usr/bin/env bash
# 在虛擬螢幕開真的終端機和瀏覽器，實際打指令執行，把畫面存到 screenshots/。畫面沒有後製。
# 需要 Xvfb、xdotool、ImageMagick、xterm、google-chrome，以及 DejaVu Sans Mono 和 Noto Sans Mono CJK 字型。用法：./capture_screenshots.sh
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
suite="$(cd "$root/../p1_project/downloads/nand2tetris" && pwd)" || exit 1
export PYTHONDONTWRITEBYTECODE=1

begin() {   # 開工作資料夾和虛擬螢幕：編號、寬、高。三個連結指向分析器、官方答案、官方工具
  work="$(mktemp -d /tmp/p10_XXXX)" || exit 1
  pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "${work:?}"' EXIT
  mkdir "$work/w"; cd "$work/w" || exit 1
  ln -s "$root/analyzer" analyzer; ln -s "$suite/projects/10" official; ln -s "$suite/tools" tools
  export DISPLAY=":$1"; Xvfb "$DISPLAY" -screen 0 "$2x$3x24" >/dev/null 2>&1 & pids+=($!); sleep 1
}

terminal() {   # 字的大小、視窗幾欄 x 幾列、工作目錄。每次出現提示符號，就把上一個指令的結束碼寫進 codes
  printf 'PS1="\\[\\e[1;34m\\]\\$\\[\\e[0m\\] "; PROMPT_COMMAND="echo \\$? >>%s/codes"\n' "$work" >"$work/rc"
  xterm -u8 -fa 'DejaVu Sans Mono' -fd 'Noto Sans Mono CJK TC' -fs "$1" -bg white -fg black -b 10 -bw 0 +sb -geometry "$2+0+0" \
    -e bash -c "cd '$3' && exec bash --rcfile '$work/rc' --noprofile" & pids+=($!)
  prompts 1; xdotool mousemove 300 300; sleep 0.5
}
prompts() { for ((i = 0; i < 600; i++)); do [ "$(cat "$work/codes" 2>/dev/null | wc -l)" -ge "$1" ] && return; sleep 0.1; done; echo "等不到指令結束"; exit 1; }
enter() {   # 打一行指令，等它做完
  local n; n=$(wc -l <"$work/codes"); xdotool type --delay 8 -- "$1"; xdotool key Return; prompts $((n + 1))
}
save() { sleep 0.6; import -window "${2:-$(xdotool search --onlyvisible --class xterm | tail -1)}" "$root/screenshots/$1.png"; echo "$1（$SECONDS 秒）"; }
code() { tail -1 "$work/codes"; }

official() (
  begin "$1" 1800 1400; terminal 13 125x36 "$work/w"
  enter 'date; ls -l | cut -d" " -f9-'
  enter 'mkdir out; cp -r official/* out; rm out/*/*.xml; ls out/*'
  enter 'for d in out/*; do python3 analyzer/JackAnalyzer.py --tokens $d; python3 analyzer/JackAnalyzer.py $d; done'
  enter 'for f in out/*/*.xml; do echo "$f  $(sh tools/TextComparer.sh $f official/${f#out/})"; done'
  save 01_官方比對_14份答案全部成功
)

all_tests() (
  begin "$1" 1800 1700; terminal 11 108x67 "$root"
  enter './run_tests.sh'
  [ "$(code)" = 0 ] || { echo "測試沒有通過"; exit 1; }
  save 02_全部測試_60項通過
)

browser() (   # 左邊是分析器產生的，右邊是官方答案
  begin "$1" 1500 1000
  mkdir -p out/ArrayTest; cp official/ArrayTest/Main.jack out/ArrayTest; python3 analyzer/JackAnalyzer.py out/ArrayTest || exit 1
  x=0
  for side in out official; do
    google-chrome --user-data-dir="$work/$side" --no-first-run --no-default-browser-check --disable-gpu --disable-sync \
      --password-store=basic --window-position=$x,0 --window-size=750,1000 "file://$work/w/$side/ArrayTest/Main.xml" >/dev/null 2>&1 & pids+=($!)
    x=750
  done
  for ((i = 0; i < 40; i++)); do [ "$(xdotool search --onlyvisible --name 'Main.xml' 2>/dev/null | wc -l)" -ge 2 ] && break; sleep 0.5; done
  sleep 3
  for x in 600 1350; do xdotool mousemove $x 700 click 1; sleep 0.3; for n in 1 2 3; do xdotool key Page_Down; sleep 0.4; done; done
  save 03_瀏覽器並排_我的輸出與官方答案 root
)

broken() (
  begin "$1" 1800 1400; terminal 13 125x20 "$work/w"
  enter 'cp official/ArrayTest/Main.jack .; cp -rL analyzer broken'
  enter "sed -i 's/escape(str(value))/str(value)/' broken/CompilationEngine.py; diff analyzer broken"
  enter 'python3 analyzer/JackAnalyzer.py Main.jack; sh tools/TextComparer.sh Main.xml official/ArrayTest/Main.xml'
  [ "$(code)" = 0 ] || { echo "沒改壞的版本應該成功"; exit 1; }
  enter 'python3 broken/JackAnalyzer.py Main.jack; sh tools/TextComparer.sh Main.xml official/ArrayTest/Main.xml'
  [ "$(code)" != 0 ] || { echo "改壞的版本應該失敗"; exit 1; }
  save 04_對照組_故意改壞就會失敗
)

fail=0; jobs=(); screen=$((100 + $$ % 800))
for shot in official all_tests browser broken; do screen=$((screen + 1)); "$shot" "$screen" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || fail=1; done
exit $fail
