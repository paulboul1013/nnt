#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版 CPU 模擬器：測試截圖存到 screenshots/，Fill 與 Pong 操作存到 gifs/。
# 需要 Xvfb、xdotool、ImageMagick、ffmpeg。用法：./capture_desktop.sh [mult|hold|auto|fill|pong ...]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -eq 0 ] && set -- mult hold auto fill pong
work="$(mktemp -d /tmp/p4_XXXX)"; pids=()
cp -r "$root/../p1_project/downloads/nand2tetris/tools" "$root/programs" "$work/"
trap 'kill "${pids[@]}" 2>/dev/null; rm -rf "$work"' EXIT
export DISPLAY=:$((100 + $$ % 900))   # 每次不同，可以同時執行多個
Xvfb "$DISPLAY" -screen 0 1024x744x24 >/dev/null 2>&1 & pids+=($!); sleep 1

start() { cd "$work/tools"; java -cp "bin/classes:bin/lib/Hack.jar:bin/lib/HackGUI.jar:bin/lib/Simulators.jar:bin/lib/SimulatorsGUI.jar:bin/lib/Compilers.jar" CPUEmulatorMain >/dev/null 2>&1 & emu=$!; pids+=($emu)
  xdotool search --sync --onlyvisible --name 'CPU Emulator' >/dev/null; sleep 2.5; }
stop() { kill $emu; wait $emu 2>/dev/null; }
click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
load_script() { click 246 46 1.5; click 560 441; xdotool type "$1"; click 582 509 1.5; }
load_program() { click 24 46 1.5; click 280 419; xdotool type "$1"; click 344 488 "${2:-1.5}"; }   # 兩個對話框的位置不同
noanim() { click 541 55; click 480 110; }
view() { click 623 55; click 580 "$1"; }    # 93=輸出 127=螢幕
run() { click 113 46 "${1:-0.5}"; }
shot() { import -window root "$root/screenshots/$1.png"; echo "screenshots/$1.png"; }
record() { ffmpeg -loglevel error -y -f x11grab -framerate 10 -video_size 1024x744 -i "$DISPLAY" "$work/$1.mkv" & rec=$!; sleep 1; }
gif() { kill -INT $rec; wait $rec; ffmpeg -loglevel error -y -i "$work/$1.mkv" -vf "fps=10,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none" "$root/gifs/$1.gif"; echo "gifs/$1.gif"; }
script() { start; load_script "$work/programs/$1.tst"; noanim; run "$3"; view 93; shot "$2"; [ -n "$4" ] && { view 127; shot "$4"; }; stop; }

for what in "$@"; do case $what in
  mult) script mult/Mult 01_Mult_官方測試 3 ;;
  hold) script mult/Mult-hold 02_Mult-hold_補測 6 ;;
  auto) script fill/FillAutomatic 03_FillAutomatic_官方測試 8 ;;
  fill) start; load_program "$work/programs/fill/Fill.asm"; noanim
        record 05_Fill_鍵盤操作; run 1; click 605 375 1
        xdotool keydown k; sleep 3; shot 04_Fill_按住K全黑; xdotool keyup k; sleep 3; shot 05_Fill_放開全白
        xdotool keydown space; sleep 2.5; xdotool keyup space; sleep 2.5; gif 05_Fill_鍵盤操作; stop ;;
  pong) start; load_program "$work/programs/examples/Pong.asm" 4; noanim
        run 3; click 605 375 .5     # 等 Pong 畫好開場畫面再開始錄
        record 06_Pong_方向鍵操作; python3 "$root/play_pong.py" 14
        gif 06_Pong_方向鍵操作; stop ;;
esac; done
exit 0
