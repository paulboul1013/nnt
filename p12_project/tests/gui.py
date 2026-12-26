"""看虛擬螢幕上官方 VM 模擬器的畫面。錄影腳本 capture_desktop.sh 用。

用法：python3 gui.py text          印出模擬器螢幕上的字
      python3 gui.py error         狀態列有沒有紅字，模擬器用紅字報錯。有就印 yes
      python3 gui.py pong 分數     看著畫面、按真的左右鍵打 Pong，得到這個分數就放手
"""
import re
import subprocess
import sys
import time

from emulator import screen_text

LEFT, TOP = 494, 88   # 模擬器視窗裡，512 x 256 的螢幕從哪個像素開始
BLACK = bytes(value < 128 for value in range(256))


def capture(area, form):
    for _ in range(5):   # 視窗正在開關時，偶爾會抓不到
        done = subprocess.run(["import", "-window", "root", "-crop", area, "-depth", "8", f"{form}:-"], capture_output=True)
        if done.returncode == 0:
            return done.stdout
        time.sleep(0.2)
    sys.exit("抓不到畫面")


def grab():
    """回傳 256 列，每列 512 個位元組，黑色是 1，其他是 0。"""
    data = capture(f"512x256+{LEFT}+{TOP}", "gray").translate(BLACK)
    return [data[y * 512:y * 512 + 512] for y in range(256)]


def to_cells(rows):
    """像素 → 螢幕記憶體的 8192 格。"""
    return [sum(row[x + i] << i for i in range(16)) for row in rows for x in range(0, 512, 16)]


def text():
    return "\n".join(screen_text(to_cells(grab())))


def error():
    data = capture("600x22+2+690", "rgb")
    return any(data[i] > 200 and data[i + 1] < 60 and data[i + 2] < 60 for i in range(0, len(data), 3))


def play_pong(points, limit=45):
    """球拍自己會一直走，按鍵只是改方向。方向不對就按，下一輪再看它有沒有真的轉向。"""
    end, last = time.time() + limit, None
    while time.time() < end:
        rows = grab()
        ball_rows = [y for y in range(228) if 1 in rows[y]]
        if not ball_rows or 1 not in rows[234]:
            continue
        if ball_rows[0] < 100:   # 球還很遠，有空看分數
            score = re.search(r"Score: (\d+)", "\n".join(screen_text(to_cells(rows))))
            if score and int(score[1]) >= points:
                return
        ball = rows[ball_rows[0]].index(1) + 3
        center = (rows[234].index(1) + rows[234].rindex(1)) / 2
        moving = 0 if last is None else center - last
        last = center
        if abs(ball - center) > 10 and (ball - center) * moving <= 0:
            key = "Right" if ball > center else "Left"
            subprocess.run(["xdotool", "keydown", key])
            time.sleep(0.1)   # 遊戲每格畫面才看一次鍵盤，按太快會漏掉
            subprocess.run(["xdotool", "keyup", key])


if __name__ == "__main__":
    if sys.argv[1] == "pong":
        play_pong(int(sys.argv[2]))
    else:
        print(text() if sys.argv[1] == "text" else "yes" if error() else "")
