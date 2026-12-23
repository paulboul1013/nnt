#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版 CPU 模擬器，把官方測試的過程錄成 gifs/*.gif。各測試同時進行，約 4 分鐘。
# 每個 GIF：官方腳本 → 執行（加速播放）→ 官方答案 .cmp → 實際輸出 .out 和狀態列的判定。
# Broken 是對照組：用改壞的翻譯器跑 StaticsTest，比對應該失敗。
# 需要 Xvfb、xdotool、ffmpeg、ImageMagick、bc 和 Noto Sans CJK 字型。用法：./capture_desktop.sh [BasicLoop|FibonacciSeries|...|Broken ...]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; suite="$root/../p1_project/downloads/nand2tetris"
[ $# -eq 0 ] && set -- BasicLoop FibonacciSeries SimpleFunction NestedCall FibonacciElement StaticsTest Broken
declare -A name=([BasicLoop]=01_BasicLoop_迴圈 [FibonacciSeries]=02_FibonacciSeries_費氏數列 [SimpleFunction]=03_SimpleFunction_函式與返回
                 [NestedCall]=04_NestedCall_巢狀呼叫 [FibonacciElement]=05_FibonacciElement_遞迴 [StaticsTest]=06_StaticsTest_多檔案靜態變數
                 [Broken]=07_對照組_改壞的翻譯器會失敗)
font="$(fc-match -f '%{file}' 'Noto Sans CJK TC:bold')"
play=18   # 執行過程最多播放幾秒，超過就加速

one() (   # 一個測試：自己的工作目錄、虛擬螢幕、模擬器
  id="$1"; t="$1"; translator="$root/translator"; who="自製翻譯器"
  work="$(mktemp -d /tmp/p8_XXXX)" || exit 1
  pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "${work:?}"' EXIT
  if [ "$id" = Broken ]; then
    t=StaticsTest; translator="$work/broken"; who="故意改壞的翻譯器（static 不分檔案）"
    mkdir "$translator"; python3 "$root/tests/mutants.py" static-shared "$translator" || exit 1
  fi
  cp -r "$suite/tools" "$work/"; cp -r "$suite"/projects/8/*/"$t" "$work/$t"; d="$work/$t"; out="$d/$t.out"
  : >"$out"   # 官方套件附了空的 BasicLoop.out；一律從空檔開始，才知道這次有沒有寫入
  input="$d"; [ -f "$d/$t.vm" ] && input="$d/$t.vm"
  python3 "$translator/VMTranslator.py" "$input" || exit 1
  want=$(wc -l <"$d/$t.cmp"); size="$(grep -vcE '^(//|\()' "$d/$t.asm")"

  export DISPLAY=":$2"
  Xvfb "$DISPLAY" -screen 0 1024x720x24 >/dev/null 2>&1 & pids+=($!); sleep 1
  cd "$work/tools" || exit 1
  # 關掉視窗緩衝：模擬器從別的執行緒重繪畫面，會和它衝突而停住
  java -Dswing.bufferPerWindow=false -cp "bin/classes:$(printf '%s:' bin/lib/*.jar)" CPUEmulatorMain >/dev/null 2>&1 & pids+=($!)
  timeout 30 xdotool search --sync --onlyvisible --name 'CPU Emulator' >/dev/null

  painted() {   # 等到指定範圍畫出超過一種顏色，表示畫面就緒；機器忙的時候可能要 20 秒以上
    for ((n = 0; n < 60; n++)); do [ "$(import -window root -crop "$1" -format %k info: 2>/dev/null)" -gt "$2" ] && return; sleep 1; done
    echo "$id: 等不到模擬器的畫面（$1）"; exit 1
  }
  click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
  view() { click 623 55; click 580 "$1" 0; }                                          # 右上角的 View 選單
  now() { echo "$(date +%s.%N) - $begin" | bc; }
  painted 180x400+265+130 5; sleep 1                                                  # RAM 表格畫好了
  click 246 46 3; click 560 441; xdotool type "$d/$t.tst"; click 582 509 1.5           # 載入腳本
  painted 600x18+4+692 1                                                              # 狀態列出現 New script loaded
  xdotool mousemove 365 32 mousedown 1 mousemove 394 32 mouseup 1                      # 速度調到最快
  click 74 46 1; view 93; view 76; xdotool mousemove 500 640; sleep 0.5                 # 單步一次以載入 .asm；切換 View，腳本窗格才會重繪
  ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 10 -video_size 1024x720 -i "$DISPLAY" "$work/a.mkv" & rec=$!; pids+=($rec)
  begin=$(date +%s.%N); sleep 4                                                       # 停在官方腳本
  t0=$(now); click 113 46                                                             # 執行
  for ((i = 0; i < 4200; i++)); do [ "$(wc -l <"$out")" -ge "$want" ] && break; sleep 0.1; done
  sleep 1; t1=$(now); view 110; sleep 4                                               # 官方答案
  t2=$(now); view 93; sleep 5                                                         # 實際輸出
  kill -INT $rec; wait $rec
  diff -q --strip-trailing-cr "$d/$t.cmp" "$out" >/dev/null; same=$?
  [ -s "$out" ] || { echo "$id: 沒有跑完"; exit 1; }
  if [ "$id" = Broken ]; then expect=1; verdict="和官方答案不同，比對失敗"; else expect=0; verdict="和官方答案相同，比對成功"; fi
  [ "$same" -eq "$expect" ] || { echo "$id: 比對結果不如預期（圖形介面）"; exit 1; }

  k=$(echo "k=($t1-$t0)/$play; if (k<1) 1 else k" | bc -l); k=$(printf '%.1f' "$k")
  caption() { printf '%s' "$3" >"$work/$1.txt"; echo "drawtext=fontfile='$font':textfile='$work/$1.txt':x=14:y=731:fontsize=22:fontcolor=white:enable='$2'"; }
  c0="$(caption c0 "lt(t,$t0)" "① 載入官方腳本 $t.tst，執行${who}產生的 $t.asm")"
  c1="$(caption c1 "between(t,$t0,$t1)" "② 執行中：$size 條組合語言（播放速度 ×$k）")"
  c2="$(caption c2 "between(t,$t1,$t2)" "③ 官方答案 $t.cmp")"
  c3="$(caption c3 "gt(t,$t2)" "④ 實際輸出 $t.out：$verdict")"
  speed="setpts='(min(T,$t0)+clip(T-$t0,0,$t1-$t0)/$k+max(T-$t1,0))/TB'"
  ffmpeg -loglevel error -y -i "$work/a.mkv" -vf "pad=1024:768:0:0:0x1f2937,$c0,$c1,$c2,$c3,$speed,fps=8,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none" "$root/gifs/${name[$id]}.gif" || exit 1
  echo "$id: $verdict（圖形介面），執行約 $((i / 10)) 秒"
)

fail=0; jobs=(); screen=$((100 + $$ % 800))   # 每次、每個測試都不同，可以同時執行
for t in "$@"; do screen=$((screen + 1)); one "$t" "$screen" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || fail=1; done
exit $fail
