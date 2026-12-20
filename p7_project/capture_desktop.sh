#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版 CPU 模擬器，把五支官方測試的過程錄成 gifs/*.gif。各測試同時進行，約 1 分鐘。
# 需要 Xvfb、xdotool、ffmpeg。用法：./capture_desktop.sh [SimpleAdd|StackTest|BasicTest|PointerTest|StaticTest ...]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; suite="$root/../p1_project/downloads/nand2tetris"
[ $# -eq 0 ] && set -- SimpleAdd StackTest BasicTest PointerTest StaticTest
declare -A name=([SimpleAdd]=01_SimpleAdd_加法 [StackTest]=02_StackTest_九種運算 [BasicTest]=03_BasicTest_記憶體區段
                 [PointerTest]=04_PointerTest_指標 [StaticTest]=05_StaticTest_靜態變數)
declare -A speed=([SimpleAdd]=384)   # 速度滑桿的位置，預設最快（394）

one() (   # 一個測試：自己的工作目錄、虛擬螢幕、模擬器
  t="$1"; work="$(mktemp -d /tmp/p7_XXXX)"; pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "$work"' EXIT
  cp -r "$suite/tools" "$work/"; cp "$suite"/projects/7/*/"$t"/* "$work/"
  python3 "$root/translator/VMTranslator.py" "$work/$t.vm" || exit 1
  out="$work/$t.out"; want=$(wc -l <"$work/$t.cmp")

  export DISPLAY=":$2"
  Xvfb "$DISPLAY" -screen 0 1024x720x24 >/dev/null 2>&1 & pids+=($!); sleep 1
  cd "$work/tools" || exit 1
  # 關掉視窗緩衝：模擬器從別的執行緒重繪畫面，會和它衝突而停住
  java -Dswing.bufferPerWindow=false -cp "bin/classes:$(printf '%s:' bin/lib/*.jar)" CPUEmulatorMain >/dev/null 2>&1 & pids+=($!)
  timeout 30 xdotool search --sync --onlyvisible --name 'CPU Emulator' >/dev/null; sleep 3

  click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
  click 246 46 1.5; click 560 441; xdotool type "$work/$t.tst"; click 582 509 1.5     # 載入腳本
  xdotool mousemove 365 32 mousedown 1 mousemove "${speed[$t]:-394}" 32 mouseup 1
  ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 10 -video_size 1024x720 -i "$DISPLAY" "$work/a.mkv" & rec=$!; pids+=($rec); sleep 1
  click 113 46                                                                        # 執行
  for ((i = 0; i < 900; i++)); do [ -f "$out" ] && [ "$(wc -l <"$out")" -ge "$want" ] && break; sleep 0.1; done
  sleep 2; click 623 55; click 580 93; sleep 3                                        # 切到輸出表
  kill -INT $rec; wait $rec
  diff -q --strip-trailing-cr "$work/$t.cmp" "$out" >/dev/null || { echo "$t: 沒有跑完或與 .cmp 不符（圖形介面）"; exit 1; }
  ffmpeg -loglevel error -y -i "$work/a.mkv" -vf "fps=8,split[a][b];[a]palettegen=max_colors=48[p];[b][p]paletteuse=dither=none" "$root/gifs/${name[$t]}.gif" || exit 1
  echo "$t: Comparison ended successfully（圖形介面），執行約 $((i / 10)) 秒"
)

fail=0; jobs=(); screen=$((100 + $$ % 800))   # 每次、每個測試都不同，可以同時執行
for t in "$@"; do screen=$((screen + 1)); one "$t" "$screen" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || fail=1; done
exit $fail
