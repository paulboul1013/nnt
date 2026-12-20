#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版工具並截圖，存到 screenshots/。需要 Xvfb、xdotool、ImageMagick。約 30 秒。
# 用法：./capture_desktop.sh [編號]，例如 12 只拍 Pong，不給則全部。
# 比對：官方組譯器載入 Prog.asm 和自製組譯器翻出的 Prog_mine.hack，翻譯後由官方程式判定是否相同。
# 執行：把自製組譯器翻出的 .hack 放進官方 CPU 模擬器跑。
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; suite="$root/../p1_project/downloads/nand2tetris"
work="$(mktemp -d /tmp/p6_XXXX)"; trap 'rm -rf "$work"' EXIT
only="$1"
base=$((100 + $$ % 800))

open_tool() {   # 顯示編號 主程式 視窗名稱：每個截圖用自己的虛擬螢幕和工具副本，可以同時執行
  export DISPLAY=":$1"; dir="$work/$1"; pids=(); mkdir "$dir"; cp -r "$suite/tools" "$dir/"
  trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null' EXIT
  Xvfb "$DISPLAY" -screen 0 1024x744x24 >/dev/null 2>&1 & pids+=($!); sleep 1
  cd "$dir/tools" || exit 1
  java -Dswing.bufferPerWindow=false -cp "bin/classes:$(printf '%s:' bin/lib/*.jar)" "$2" >/dev/null 2>&1 & pids+=($!)
  timeout 40 xdotool search --sync --onlyvisible --name "$3" >/dev/null; sleep 3
}
click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
shot() { xdotool mousemove 900 300; sleep 0.3; import -window root "$root/screenshots/$1.png"; echo "screenshots/$1.png"; }

compare() (   # 檔名 程式 [sed 指令：故意改壞比對檔]
  open_tool "$3" HackAssemblerMain Assembler
  cp "$suite"/projects/6/*/"$2.asm" "$dir/"
  python3 "$root/assembler/HackAssembler.py" "$dir/$2.asm" && mv "$dir/$2.hack" "$dir/$2_mine.hack"
  [ -n "$4" ] && sed -i "$4" "$dir/$2_mine.hack"
  click 24 46 1.5;  click 560 441; xdotool type "$dir/$2.asm";       click 527 509 4    # 載入原始檔
  click 336 46 1.5; click 560 441; xdotool type "$dir/$2_mine.hack"; click 527 509 4    # 按 = 載入比對檔
  click 288 46 8                                                                        # 立即翻譯並比對
  shot "$1"
)
run() (   # 檔名 程式 顯示編號 指令數 執行前的設定
  open_tool "$3" CPUEmulatorMain 'CPU Emulator'
  cp "$suite"/projects/6/*/"$2.asm" "$dir/"
  python3 "$root/assembler/HackAssembler.py" "$dir/$2.asm"; rm "$dir/$2.asm"            # 只留自製的 .hack
  printf 'load %s.hack,\n%s\nrepeat %s { ticktock; }\n' "$2" "$5" "$4" >"$dir/$2.tst"
  click 246 46 1.5; click 560 441; xdotool type "$dir/$2.tst"; click 582 509 3
  click 541 55; click 480 110; click 113 46 5                                   # 關動畫、執行
  shot "$1"
)

pong() (  # 檔名 顯示編號：載入自製的 Pong.hack，用方向鍵玩 10 秒再截圖
  open_tool "$2" CPUEmulatorMain 'CPU Emulator'
  cp "$suite/projects/6/pong/Pong.asm" "$dir/"
  python3 "$root/assembler/HackAssembler.py" "$dir/Pong.asm"; rm "$dir/Pong.asm"
  click 24 46 1.5; click 280 419; xdotool type "$dir/Pong.hack"; click 344 488 4
  click 541 55; click 480 110; click 113 46 4; click 605 375 .5
  python3 "$root/../p4_project/play_pong.py" 10
  shot "$1"
)

jobs=(
  "compare 01_Add_比對 Add"     "compare 02_MaxL_比對 MaxL" "compare 03_RectL_比對 RectL" "compare 04_PongL_比對 PongL"
  "compare 05_Max_比對 Max"     "compare 06_Rect_比對 Rect" "compare 07_Pong_比對 Pong"
  "compare 08_對照組_故意改錯一個位元 Rect"
  "run 09_Add_執行 Add"         "run 10_Max_執行 Max"       "run 11_Rect_執行 Rect"       "pong 12_Pong_執行")
n=0
for job in "${jobs[@]}"; do
  set -- $job; [[ "$2" == ${only:-}* ]] || continue
  d=$((base + n)); n=$((n+1))
  case $2 in
    08_*) compare "$2" "$3" $d '17s/0$/1/' & ;;       # D=D+A 的最後一個位元
    09_*) run "$2" "$3" $d 6 '' & ;;
    10_*) run "$2" "$3" $d 20 'set RAM[0] 12, set RAM[1] 34;' & ;;
    11_*) run "$2" "$3" $d 1000 'set RAM[0] 50;' & ;;
    12_*) pong "$2" $d & ;;
    *)    compare "$2" "$3" $d & ;;
  esac
done
wait
