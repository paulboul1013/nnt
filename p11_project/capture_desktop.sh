#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版 VM 模擬器，執行自製編譯器編出來的程式，錄成 gifs/*.gif。各程式同時進行，約 1 分鐘。
# 按鍵是真的鍵盤事件。最後從截圖認出畫面上的字，和預期不同就算失敗。
# Broken 是對照組：用改壞的編譯器編譯 ComplexArrays，模擬器應該報錯。
# 需要 Xvfb、xdotool、ffmpeg、ImageMagick、bc 和 Noto Sans CJK 字型。用法：./capture_desktop.sh [Seven|ConvertToBin|...|Broken ...]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; suite="$root/../p1_project/downloads/nand2tetris"
export PYTHONDONTWRITEBYTECODE=1 MAGICK_THREAD_LIMIT=1
[ $# -eq 0 ] && set -- Seven ConvertToBin Square Average Pong ComplexArrays Snake Broken
declare -A name=([Seven]=01_Seven_運算式 [ConvertToBin]=02_ConvertToBin_十進位轉二進位 [Square]=03_Square_用鍵盤移動方塊
                 [Average]=04_Average_輸入數字算平均 [Pong]=05_Pong_打球得分 [ComplexArrays]=06_ComplexArrays_陣列
                 [Snake]=07_自動駕駛貪食蛇_p9自己寫的程式 [Broken]=08_對照組_改壞的編譯器會失敗)
font="$(fc-match -f '%{file}' 'Noto Sans CJK TC:bold')"
play=14   # 執行過程最多播放幾秒，超過就加速

one() (   # 一個程式：自己的工作目錄、虛擬螢幕、模擬器
  id="$1"; source="$suite/projects/11/$1"; compiler="$root/compiler"; who="自製編譯器"
  work="$(mktemp -d /tmp/p11_XXXX)" || exit 1
  pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "${work:?}"' EXIT
  [ "$id" = Snake ] && source="$root/../p9_project/snake_auto"
  if [ "$id" = Broken ]; then
    source="$suite/projects/11/ComplexArrays"; compiler="$work/broken"; who="故意改壞的編譯器（太早設定 THAT）"
    mkdir "$compiler"; python3 "$root/tests/mutants.py" "$compiler" || exit 1
  fi
  d="$work/$id"; mkdir "$d"; cp "$source"/*.jack "$d"; cp -r "$suite/tools" "$work/"
  python3 "$compiler/JackCompiler.py" "$d" || exit 1
  files="$(ls "$d"/*.vm | wc -l)"; size="$(cat "$d"/*.vm | wc -l)"

  export DISPLAY=":$2"
  Xvfb "$DISPLAY" -screen 0 1024x741x24 >/dev/null 2>&1 & pids+=($!); sleep 1
  cd "$work/tools" || exit 1
  # 關掉視窗緩衝：模擬器從別的執行緒重繪畫面，會和它衝突而停住
  java -Dswing.bufferPerWindow=false -cp "bin/classes:$(printf '%s:' bin/lib/*.jar)" VMEmulatorMain >/dev/null 2>&1 & pids+=($!)
  window() {   # 等到標題含有指定文字的視窗出現；第二個參數是 gone 就等它消失
    local want=0; [ "$2" = gone ] && want=1
    for ((n = 0; n < 150; n++)); do xdotool search --onlyvisible --name "$1" >/dev/null 2>&1; [ $? -eq "$want" ] && { sleep 0.4; return; }; sleep 0.2; done
    echo "$id: 等不到視窗「$1」$2"; exit 1
  }
  window 'Virtual Machine Emulator'

  painted() {   # 等到指定範圍畫出超過幾種顏色，表示畫面就緒
    for ((n = 0; n < 80; n++)); do [ "$(import -window root -crop "$1" -format %k info: 2>/dev/null)" -gt "$2" ] && return; sleep 0.5; done
    echo "$id: 等不到模擬器的畫面（$1）"; exit 1
  }
  click() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-0.5}"; }
  hold() { xdotool keydown "$1"; sleep "$2"; xdotool keyup "$1"; sleep "${3:-0.3}"; }
  now() { echo "$(date +%s.%N) - $begin" | bc; }
  text() { python3 "$root/tests/gui.py" text; }
  wait_text() { for ((n = 0; n < 60; n++)); do text | grep -q "$1" && return; sleep 0.3; done; echo "$id: 等不到畫面出現「$1」"; exit 1; }
  ram() { click 979 417; window '^Go to$'; xdotool key ctrl+a; xdotool type "$1"; xdotool key Return; window '^Go to$' gone; sleep 0.3; }   # RAM 表格捲動：往下跳會停在第 8 列（y=550），往回跳會停在第 9 列
  bits() {   # RAM 表格 15 列的數值：和最後一列長得一樣印 0，不一樣印 1
    local rows=() i; import -window root "$work/ram.png"
    for ((i = 0; i < 15; i++)); do rows+=("$(convert "$work/ram.png" -crop "60x14+920+$((432 + 16 * i))" +repage -threshold 45% gray:- | md5sum)"); done
    for i in "${rows[@]}"; do [ "$i" = "${rows[14]}" ] && printf 0 || printf 1; done
  }

  painted 220x200+770+430 5; sleep 1.5                                             # RAM 表格畫好了
  click 24 46; window 'Load Program'; click 310 292; xdotool type "$d"; click 300 360   # 載入整個資料夾
  window 'Confirmation Message'; xdotool key Return; window 'Confirmation Message' gone   # 問要不要用內建的 OS：Yes
  window "$d"                                                                      # 載入成功，標題才會有路徑
  if [ "$id" = ConvertToBin ]; then   # 要在切到 No animation 之前填，之後 RAM 就不能改了
    ram 8000; click 930 550 0.7; xdotool key F2; sleep 0.3; xdotool type --delay 60 13; xdotool key Return; sleep 0.5
    ram 9000; ram 8008   # 讓 RAM[8000] 在第一列，輸入和結果可以一起看到
  fi
  click 482 55; click 460 110                                                      # No animation
  xdotool mousemove 365 32 mousedown 1 mousemove 394 32 mouseup 1; sleep 0.3        # 速度調到最快
  ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 10 -video_size 1024x740 -i "$DISPLAY" "$work/a.mkv" & rec=$!; pids+=($rec)
  begin=$(date +%s.%N); sleep 3
  t0=$(now); click 113 46 0.3; click 620 360 0.3                                    # 執行，再點鍵盤讓它接收按鍵

  case "$id" in
    Seven) window 'Information Message'; result="螢幕左上角顯示 7"; want='^7$' ;;
    ConvertToBin) window 'Information Message'; sleep 1; xdotool key Return; sleep 0.5; click 156 46 1; click 482 55; click 460 75; sleep 0.5   # 按停止、切回 Program flow，RAM 表格才會更新
                  got="$(bits)"; [ "$got" = 110110000000000 ] || { echo "ConvertToBin: RAM[8000] 起是 $got"; [ -z "$SHOTS" ] || import -window root "$SHOTS/failed.png"; exit 1; }
                  result="RAM[8000] 是輸入 13，下面依序是 1 0 1 1 0 …，最低位在前，就是二進位 1101"; want='' ;;
    Square) sleep 1; hold Right 1; hold Down 0.5; hold Left 0.7; for n in 1 2 3 4 5 6 7 8; do hold x 0.12 0.1; done
            hold Up 0.4; hold Right 0.5; for n in 1 2 3 4 5 6; do hold z 0.12 0.1; done; sleep 0.5; result="方塊跟著方向鍵移動，x 變大、z 變小"; want='' ;;
    Average) wait_text 'How many'
             for word in 3 10 20 33; do
               for ((i = 0; i < ${#word}; i++)); do hold "${word:i:1}" 0.15 0.35; done; hold Return 0.15 0.7
             done
             wait_text 'average is 21'; result="（10 + 20 + 33）÷ 3，畫面顯示 The average is 21"; want='^The average is 21$' ;;
    Pong) python3 "$root/tests/gui.py" pong 4; window 'Information Message'; sleep 1; xdotool key Return; sleep 0.5   # 「執行完畢」會蓋住分數
          score="$(text | grep -oE 'Score: [0-9]+')"; [ "${score#* }" -gt 3 ] || { echo "Pong: 分數太低：$score"; exit 1; }
          result="球碰到球拍就得分，漏接後結束，$score"; want='Game Over' ;;
    ComplexArrays) window 'Information Message'; result="五項的實際值都等於預期值"; want='^Test 5: expected result: 110; actual result: 110$' ;;
    Snake) sleep 26; result="p9 寫的程式，用自己的編譯器編譯後照樣能跑"; want='' ;;
    Broken) for ((n = 0; n < 50; n++)); do failed="$(python3 "$root/tests/gui.py" error)"; [ -n "$failed" ] && break; sleep 0.2; done
            [ -n "$failed" ] || { echo "Broken: 應該要報錯"; exit 1; }
            result="左下角的紅字：模擬器報錯停下，一項都沒印出來"; want='' ;;
  esac
  t1=$(now); sleep 4
  kill -INT $rec; wait $rec
  text >"$work/text"; import -window root "$work/last.png"
  if [ -n "$want" ] && ! grep -qE "$want" "$work/text"; then echo "$id: 畫面上沒有「$want」："; cat "$work/text"; exit 1; fi

  k=$(echo "k=($t1-$t0)/$play; if (k<1) 1 else k" | bc -l); k=$(printf '%.1f' "$k")
  caption() { printf '%s' "$3" >"$work/$1.txt"; echo "drawtext=fontfile='$font':textfile='$work/$1.txt':x=14:y=750:fontsize=22:fontcolor=white:enable='$2'"; }
  c0="$(caption c0 "lt(t,$t0)" "① ${who}編出 $files 個 .vm，共 $size 條指令，載入官方 VM 模擬器")"
  c1="$(caption c1 "between(t,$t0,$t1)" "② 執行中（播放速度 ×$k）")"
  c2="$(caption c2 "gt(t,$t1)" "③ $result")"
  speed="setpts='(min(T,$t0)+clip(T-$t0,0,$t1-$t0)/$k+max(T-$t1,0))/TB'"
  ffmpeg -loglevel error -y -i "$work/a.mkv" -vf "pad=1024:788:0:0:0x1f2937,$c0,$c1,$c2,$speed,fps=8,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none" "$root/gifs/${name[$id]}.gif" || exit 1
  [ -z "$SHOTS" ] || cp "$work/last.png" "$SHOTS/$id.png"
  echo "$id: $result"
)

fail=0; jobs=(); screen=$((100 + $$ % 800))   # 每次、每個程式都不同，可以同時執行
for t in "$@"; do screen=$((screen + 1)); one "$t" "$screen" & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || fail=1; done
exit $fail
