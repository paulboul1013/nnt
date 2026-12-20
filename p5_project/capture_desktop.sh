#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版硬體模擬器，把測試過程錄成 gifs/*.gif。各測試同時進行，約 1 分鐘。
# 需要 Xvfb、xdotool、xset、ffmpeg。用法：./capture_desktop.sh [Memory|CPU|ComputerAdd|ComputerMax|ComputerRect|ComputerHello ...]
# ./capture_desktop.sh --check：只跑 Memory 測試，不錄影（供 run_tests.sh 使用）。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
check=; [ "$1" = --check ] && { check=1; set -- Memory; }
[ $# -eq 0 ] && set -- Memory CPU ComputerAdd ComputerMax ComputerRect ComputerHello
declare -A name=([Memory]=01_Memory_按鍵與螢幕 [CPU]=02_CPU_官方測試 [ComputerAdd]=03_ComputerAdd_加法
                 [ComputerMax]=04_ComputerMax_取較大值 [ComputerRect]=05_ComputerRect_畫長方形
                 [ComputerHello]=06_ComputerHello_畫出大字)
declare -A speed=([ComputerAdd]=455 [ComputerMax]=470)   # 速度滑桿的位置，預設最快（484）

one() (   # 一個測試：自己的工作目錄、虛擬螢幕、模擬器
  t="$1"; work="$(mktemp -d /tmp/p5_XXXX)"; pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "$work"' EXIT
  cp -r "$root/../p1_project/downloads/nand2tetris/tools" "$work/"; mkdir "$work/chips"
  cp "$root"/../p1_project/chips/*.hdl "$root"/../p2_project/chips/*.hdl "${CHIPS:-$root/chips}"/* "$work/chips/"
  out="$work/chips/$t.out"; cmp="$work/chips/$t.cmp"; rm -f "$out"

  export DISPLAY=":$2"
  Xvfb "$DISPLAY" -screen 0 1024x720x24 >/dev/null 2>&1 & pids+=($!); sleep 1
  xset r off    # 按住鍵時不要自動重複：模擬器一邊收按鍵一邊計算會互相干擾，偶爾算出錯的值
  cd "$work/tools" || exit 1
  # 關掉視窗緩衝：模擬器從別的執行緒重繪畫面，會和它衝突而停住
  java -Dswing.bufferPerWindow=false -cp ".:bin/classes:BuiltIn:bin/lib/Hack.jar:bin/lib/HackGUI.jar:bin/lib/Simulators.jar:bin/lib/SimulatorsGUI.jar:bin/lib/Compilers.jar" \
    HardwareSimulatorMain >/dev/null 2>&1 & pids+=($!)
  timeout 30 xdotool search --sync --onlyvisible --name 'Hardware Simulator' >/dev/null; sleep 3

  click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
  view() { click 797 55; click 755 "$1"; }    # 93=輸出 127=螢幕
  wait_lines() {   # 等 .out 到第 N 行；8 秒沒有新的一行就放棄
    local n=0 last=-1 idle=0
    while [ $idle -lt 80 ]; do
      [ -f "$out" ] && n=$(wc -l < "$out"); [ "$n" -ge "$1" ] && return 0
      [ "$n" = "$last" ] && idle=$((idle + 1)) || idle=0; last=$n; sleep 0.1
    done; return 1; }
  hold() { xdotool keydown shift keydown "$1"; wait_lines "$2"; r=$?; sleep 1.5; xdotool keyup "$1" keyup shift; return $r; }

  click 336 46 1.5; click 560 441; xdotool type "$work/chips/$t.tst"; click 582 509 1.5    # 載入腳本
  xdotool mousemove 455 32 mousedown 1 mousemove "${speed[$t]:-484}" 32 mouseup 1
  view 127
  if [ -z "$check" ]; then
    ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 10 -video_size 1024x720 -i "$DISPLAY" "$work/a.mkv" & rec=$!; pids+=($rec); sleep 1
  fi
  click 113 46
  if [ "$t" = Memory ]; then      # 腳本停下來等按鍵時，.out 分別有 45 行和 67 行
    wait_lines 45 && sleep 1 && click 629 364 && hold k 67 && sleep 1 && hold y 68
  fi
  wait_lines "$(wc -l < "$cmp")"; sleep 2.5
  if [ -z "$check" ]; then
    view 93; sleep 3; kill -INT $rec; wait $rec
    ffmpeg -loglevel error -y -i "$work/a.mkv" -vf "fps=8,split[a][b];[a]palettegen=max_colors=48[p];[b][p]paletteuse=dither=none" "$root/gifs/${name[$t]}.gif"
  fi
  # 逐行比對；.cmp 的 * 是萬用字元。0=完全相符 1=有不符 2=目前都相符但沒跑完
  awk 'NR==FNR{c[FNR]=$0;n=FNR;next} {m++; if(length($0)!=length(c[FNR]))bad=1; for(i=1;i<=length($0);i++){x=substr(c[FNR],i,1); if(x!="*"&&x!=substr($0,i,1))bad=1}} END{exit bad?1:(m==n?0:2)}' "$cmp" "$out"
  case $? in
    0) echo "$t: Comparison ended successfully（圖形介面）" ;;
    1) echo "$t: Comparison failure at line $(wc -l < "$out")（圖形介面）"; exit 1 ;;
    *) exit 2 ;;
  esac
)

run() {   # 官方模擬器的介面偶爾會卡死；輸出都正確卻停住時才重開，比對不符不重試
  for i in 0 1 2; do one "$1" $(($2 + i * 10)); r=$?; [ $r -ne 2 ] && return $r; echo "$1: 模擬器停住，重開" >&2; done
  echo "$1: 連續三次沒有跑完"; return 1; }
fail=0; jobs=(); screen=$((100 + $$ % 800))   # 每次、每個測試都不同，可以同時執行
for t in "$@"; do screen=$((screen + 1)); run "$t" "$screen" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || fail=1; done
exit $fail
