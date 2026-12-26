#!/usr/bin/env bash
# 在虛擬螢幕操作官方桌面版 VM 模擬器，執行自製的 Jack OS，錄成 gifs/*.gif。約 1 分鐘。
# 按鍵是真的鍵盤事件。最後從截圖認出畫面上的字，和預期不同就算失敗。八個 OS 類別都是自製的，沒有用到內建版。
# Broken 是對照組：印字時不保留同一格的另一個字，OutputTest 應該缺字。
# 需要 Xvfb、xdotool、ffmpeg、ImageMagick、bc 和 Noto Sans CJK 字型。用法：./capture_desktop.sh [String|Output|...|Broken ...]
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; suite="$root/../p1_project/downloads/nand2tetris"
export PYTHONDONTWRITEBYTECODE=1 MAGICK_THREAD_LIMIT=1
[ $# -eq 0 ] && set -- String Output Screen Keyboard Sys Pong Broken
declare -A name=([String]=01_StringTest_字串 [Output]=02_OutputTest_印字 [Screen]=03_ScreenTest_畫圖
                 [Keyboard]=04_KeyboardTest_用鍵盤輸入 [Sys]=05_SysTest_等待兩秒 [Pong]=06_Pong_八個類別一起上
                 [Broken]=07_對照組_改壞的Output會缺字)
font="$(fc-match -f '%{file}' 'Noto Sans CJK TC:bold')"
play=14   # 執行過程最多播放幾秒，超過就加速

one() (   # 一個程式：自己的工作目錄、虛擬螢幕、模擬器
  id="$1"; source="$suite/projects/12/$1Test"; os="$root/os"; who="自製 OS"
  work="$(mktemp -d /tmp/p12_XXXX)" || exit 1
  pids=(); trap 'kill "${pids[@]}" 2>/dev/null; wait 2>/dev/null; rm -rf "${work:?}"' EXIT
  [ "$id" = Pong ] && source="$suite/projects/11/Pong"
  if [ "$id" = Broken ]; then
    source="$suite/projects/12/OutputTest"; os="$work/broken"; who="故意改壞的 OS（印字時不保留另外半格）"
    mkdir "$os"; python3 "$root/tests/mutants.py" "$os" || exit 1
  fi
  d="$work/$id"; mkdir "$d"; cp "$source"/*.jack "$os"/*.jack "$d"; cp -r "$suite/tools" "$work/"
  if [ "$id" = Pong ]; then who="自製編譯器和自製 OS"; python3 "$root/../p11_project/compiler/JackCompiler.py" "$d" || exit 1
  else sh "$work/tools/JackCompiler.sh" "$d" >/dev/null || exit 1; fi
  size="$(cat "$d"/*.vm | wc -l)"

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
  type_keys() { for key in "$@"; do hold "$key" 0.12 0.18; done; }

  painted 220x200+770+430 5; sleep 1.5                                             # RAM 表格畫好了
  click 24 46; window 'Load Program'; click 310 292; xdotool type "$d"; click 300 360   # 載入整個資料夾。八個類別都有，所以不會問要不要用內建的 OS
  window "$d"                                                                      # 載入成功，標題才會有路徑
  click 482 55; click 460 110                                                      # No animation
  xdotool mousemove 365 32 mousedown 1 mousemove 394 32 mouseup 1; sleep 0.3        # 速度調到最快
  ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 10 -video_size 1024x740 -i "$DISPLAY" "$work/a.mkv" & rec=$!; pids+=($rec)
  begin=$(date +%s.%N); sleep 3
  t0=$(now); click 113 46 0.3; click 620 360 0.3                                    # 執行，再點鍵盤讓它接收按鍵

  case "$id" in
    String) wait_text 'newLine: 128'; sleep 1; result="12 行都和官方截圖相同"; want='^newLine: 128$' ;;
    Output) wait_text '^-12346789$'; sleep 1; result="四個角落是 A B C D，中間是全部的字"; want='^-12346789$' ;;
    Screen) painted 18x18+594+106 1; sleep 1;   # 最後畫的是左上角的光芒
            result="房子和太陽，8 條光芒都在"; want='' ;;
    Keyboard) wait_text "'space' key"; sleep 0.5; type_keys space; wait_text "number '3'"; type_keys 3
              wait_text "'JACK'"; type_keys J A X BackSpace C K Return; wait_text "'-32123'"; type_keys minus 3 2 9 BackSpace 1 2 3 Return
              wait_text 'completed'; result="四題都 ok，JAX 的 X 用倒退鍵改掉"; want='^Test completed successfully$' ;;
    Sys) wait_text 'Press any key'; sleep 1; xdotool keydown a; sleep 0.2; xdotool keyup a; from=$(now)
         for ((n = 0; n < 200; n++)); do [ "$(import -window root -crop 300x11+494+122 -format %k info:)" -gt 1 ] && break; done   # 第 2 行出現字
         took=$(printf '%.1f' "$(echo "$(now)-$from" | bc)"); sleep 0.5
         [ "$(echo "$took>1.4 && $took<2.8" | bc)" = 1 ] || { echo "Sys: 等了 $took 秒，差太多，調整 Sys.wait 的圈數"; exit 1; }
         result="放開按鍵後 $took 秒印出訊息"; want='^Time is up' ;;
    Pong) python3 "$root/tests/gui.py" pong 4; wait_text 'Game Over'; sleep 0.5
          score="$(text | grep -oE 'Score: [0-9]+')"; [ "${score#* }" -gt 3 ] || { echo "Pong: 分數太低：$score"; exit 1; }
          result="球碰到球拍就得分，漏接後結束，$score"; want='Game Over' ;;
    Broken) wait_text 'D$'; sleep 1; text | grep -q '0123456789' && { echo "Broken: 應該要缺字"; exit 1; }
            result="每兩個字就少一個：後印的字把同一格的另一個字擦掉了"; want='' ;;
  esac
  t1=$(now); sleep 4
  kill -INT $rec; wait $rec
  text >"$work/text"; import -window root "$work/last.png"
  if [ -n "$want" ] && ! grep -qE "$want" "$work/text"; then echo "$id: 畫面上沒有「$want」："; cat "$work/text"; exit 1; fi

  k=$(echo "k=($t1-$t0)/$play; if (k<1) 1 else k" | bc -l); k=$(printf '%.1f' "$k")
  caption() { printf '%s' "$3" >"$work/$1.txt"; echo "drawtext=fontfile='$font':textfile='$work/$1.txt':x=14:y=750:fontsize=22:fontcolor=white:enable='$2'"; }
  c0="$(caption c0 "lt(t,$t0)" "① 載入${who}，加上測試程式共 $size 條 VM 指令")"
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
