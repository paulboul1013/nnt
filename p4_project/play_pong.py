"""看畫面玩 Pong：找出球和球拍的位置，用左右鍵追球。由 capture_desktop.sh 呼叫。參數：秒數。"""
import os, subprocess, sys, time
from PIL import ImageGrab

end, held = time.time() + float(sys.argv[1]), None
while time.time() < end:
    im = ImageGrab.grab((477, 102, 989, 358), xdisplay=os.environ["DISPLAY"]).convert("L").point(lambda v: 255 if v < 128 else 0)
    bat, ball = im.crop((1, 230, 511, 235)).getbbox(), im.crop((1, 1, 511, 228)).getbbox()
    want = None
    if bat and ball and ball[2] - ball[0] < 12:   # 太寬代表是 Game Over 文字
        gap = (ball[0] + ball[2]) / 2 - (bat[0] + bat[2]) / 2
        want = "Right" if gap > 4 else "Left" if gap < -4 else held
    if want != held:
        if held: subprocess.run(["xdotool", "keyup", held])
        if want: subprocess.run(["xdotool", "keydown", want])
        held = want
    time.sleep(0.02)
if held: subprocess.run(["xdotool", "keyup", held])
