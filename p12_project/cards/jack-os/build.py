#!/usr/bin/env python3
"""產生「Jack 作業系統」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from math import isqrt
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440

# 生活類比貫穿全系列：大樓管理處。OS = 管理處，應用程式 = 住戶，硬體 = 水電管線，
#   記憶體 = 倉庫，螢幕 = 大廳燈牆（一個像素 = 一顆燈），鍵盤 = 門鈴
# 固定配色：藍 = Math、薄荷 = Memory/Array、杏 = Screen、紫 = Output/Keyboard/String、黃 = 重點
# 固定數值：27 × 9、175 / 3、poke(5000, 17)、drawPixel(450, 200)、K = 75 都是投影片的例子；
#   6 * 7 = 42 印到螢幕的 RAM 值用官方 VM 模擬器實際跑過


def T(x, y, s, cls="", size=26, a="start"):
    if size < 26 and "sm" not in cls:
        cls = f"{cls} sm".strip()
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}" xml:space="preserve">{escape(str(s))}</text>'


def R(x, y, w, h, fill="white", rx=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill}"/>'


def box(x, y, w, h, s, fill="white", cls="mono b", size=26, rx=8):
    return R(x, y, w, h, fill, rx) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def line(x1, y1, x2, y2, cls="thin"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}"/>'


def path(d, cls="", end=True):
    return f'<path d="{d}" class="line {cls}"' + (' marker-end="url(#arrow)"' if end else "") + "/>"


def px(x, y, s, on, fill="ink"):
    """一個像素：亮的填色，暗的留白。"""
    c = f"f-{fill}" if on else "f-white"
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" class="line thin {c}"/>'


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "Jack 作業系統", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 OS 是什麼 ----------
p = [T(8, 38, "你的程式", "b"), box(136, 8, 484, 50, "do Output.printInt(6 * 7);", "cream"),
     arrow(378, 62, 378, 98), T(394, 90, "拜託一聲", "muted", 24),
     R(8, 106, 612, 150, "yellow"), T(28, 146, "Jack OS（p12 要寫的）", "b"),
     box(28, 172, 220, 58, "Math.multiply", "blue", size=24), arrow(254, 201, 340, 201), T(296, 186, "42", "mono b", 26, "middle"),
     box(350, 172, 252, 58, "Output.printInt", "purple", size=24),
     arrow(143, 262, 143, 304), arrow(491, 262, 491, 304), T(159, 294, "只用加法", "muted", 24), T(475, 294, "只寫 RAM", "muted", 24, "end"),
     R(8, 312, 612, 120, "white"), T(28, 350, "硬體只會", "b"),
     box(28, 368, 180, 50, "加法、邏輯", "white", ""), box(224, 368, 180, 50, "讀寫 RAM", "white", ""), box(420, 368, 182, 50, "跳躍", "white", "")]
svg("01", p)
card("01-os", stage="直覺", title="作業系統：補上中間的落差", highlight="補上", subtitle="像大樓管理處：住戶說一聲，管線的事它來處理",
     life={"emoji": "🏢🛎️", "lines": ["住戶：「我要熱水」", "管理處去開鍋爐", "住戶不用懂管線"],
           "lookup": {"title": "管理處", "rows": ["就是作業系統"]}},
     tech="01.svg",
     body=["硬體不會乘法，也不會印數字。**OS 就是一組現成函式**，把落差補起來。",
           "p11 的編譯器一直在呼叫它，這次換你把**被呼叫的那一邊**寫出來。"],
     example=["`6 * 7` 會被編譯成 `call Math.multiply 2`，跑的就是你寫的乘法",
              "Jack OS 本身也是用 Jack 寫的，就像 Unix 是用 C 寫的"])

# ---------- 02 八個類別 ----------
cls8 = [("Math", "乘、除、開根號", "blue"), ("Memory", "借和還記憶體", "mint"), ("Screen", "點、線、方、圓", "apricot"), ("Output", "在螢幕上印字", "purple"),
        ("Keyboard", "讀使用者按的鍵", "purple"), ("String", "字串、轉數字", "purple"), ("Array", "建立、歸還陣列", "mint"), ("Sys", "開機、停機、等待", "yellow")]
p = []
for i, (n, d, f) in enumerate(cls8):
    x, y = 8 + (i % 2) * 312, 4 + (i // 2) * 110
    p += [R(x, y, 300, 98, f), T(x + 20, y + 40, n, "mono b", 28), T(x + 20, y + 78, d)]
svg("02", p)
card("02-eight", stage="直覺", title="八個類別，各管一件事", highlight="各管一件事", subtitle="像管理處的八個窗口：每個窗口只辦一種業務",
     life={"emoji": "🗂️🧑‍💼", "lines": ["搬家找倉庫窗口", "佈告找公告窗口", "窗口之間也會互相", "幫忙"],
           "lookup": {"title": "p12 的作業", "rows": ["補滿八個窗口"]}},
     tech="02.svg",
     body=["一個類別就是一個 `.jack` 檔。官方給好了名字和參數，**裡面是空的，等你填**。",
           "它們會互相幫忙，例如 `Array.new` 其實是去找 `Memory.alloc`。"],
     example=["同色的關係比較近：`Output`、`Keyboard`、`String` 都在處理文字",
              "官方說八個類別可以照**任何順序**寫，每個都能單獨測"])

# ---------- 03 效率 ----------
CW, CH = 460, 147
bits = f"{10000:016b}"
svg("03a", [box(4, 8, 74, 50, "+3", "blue"), box(88, 8, 74, 50, "+3", "blue"), box(172, 8, 74, 50, "+3", "blue"), box(256, 8, 74, 50, "+3", "blue"), T(346, 42, "……", "b"),
            T(4, 98, "10000 圈", "b", 30), T(4, 136, "y 變大兩倍，圈數也變兩倍", "muted", 24)], CW, CH)
svg("03b", [box(4 + i * 28, 8, 28, 50, b, "yellow" if b == "1" else "white", "mono b", 22, 0) for i, b in enumerate(bits)]
    + [T(4, 98, "16 圈", "b", 30), T(4, 136, "y 再大也是 16 圈，遇到 1 才加", "muted", 24)], CW, CH)
card("03-efficiency", type="compare", stage="直覺", title="圈數看位數，不看大小", highlight="看位數", subtitle="同樣算 3 × 10000，兩種做法差了六百多倍",
     life={"items": [{"emoji": "🐢", "name": "一次加一個", "color": "apricot", "line": "數一萬次才數完"},
                     {"emoji": "🚀", "name": "一次看一位", "color": "blue", "line": "只看 16 個位置"}]},
     rows=[{"name": "加 y 次", "color": "apricot", "tech": "03a.svg"}, {"name": "看位元", "color": "blue", "tech": "03b.svg"}],
     body=["OS 的函式會被呼叫無數次，它一慢，整台電腦就慢，所以重點是**演算法**。",
           "乘、除、開根號用的是同一招：**一個位元一個位元處理**，圈數固定。"],
     example=["10000 寫成 16 位元是 `0010011100010000`，裡面只有 5 個 1",
              "數字變大一倍，位元只多一個，這就是 log₂ 的意思"])
assert bits == "0010011100010000" and bits.count("1") == 5

# ---------- 04 乘法 ----------
p = [T(8, 40, "9 =", "b")]
for i, b in enumerate("1001"):
    p.append(box(72 + i * 52, 8, 46, 46, b, "yellow" if b == "1" else "white"))
p += [arrow(420, 31, 290, 31), T(432, 40, "從右邊看起", "muted")]
for x, s in ((44, "圈"), (166, "y 的位元"), (326, "這圈的 x"), (520, "sum")):
    p.append(T(x, 100, s, "b", 26, "middle"))
xs, sm, y = 27, 0, 116
for i, b in enumerate([1, 0, 0, 1]):
    sm += xs * b
    p += [T(44, y + 40, i, "mono b", 28, "middle"), box(136, y + 4, 60, 52, b, "yellow" if b else "white"), box(270, y + 4, 112, 52, xs, "blue" if b else "white", "mono b" if b else "mono faint"),
          box(464, y + 4, 112, 52, sm, "mint")]
    p.append(arrow(388, y + 30, 456, y + 30) if b else line(388, y + 30, 458, y + 30, "thin dash"))
    p.append(T(422, y + 20, "加", "b", 22, "middle") if b else T(422, y + 20, "不加", "muted", 22, "middle"))
    xs += xs
    y += 66
assert sm == 243
p += [line(8, 390, 620, 390, "thin dash"), T(8, 426, "第 4–15 圈的位元都是 0，sum 停在 243", "muted")]
svg("04", p)
card("04-multiply", stage="機制", title="乘法：遇到 1 才加", highlight="遇到 1 才加", subtitle="像小學的直式乘法，只是每一位不是 0 就是 1",
     life={"emoji": "📝➕", "lines": ["管理處的計算員", "只會加法", "用直式，一排一排加"],
           "lookup": {"title": "每排往左一格", "rows": ["等於乘 2"]}},
     tech="04.svg",
     body=["`27 × 9` 就是 `27 + 216`：y 的哪一位是 1，就加上那一圈的 x。",
           "x 每圈都**自己加自己**變成兩倍，所以整個乘法只用到加法。"],
     example=["要看第 i 位是不是 1：`y & twoToThe[i]`，不等於 0 就是 1",
              "`twoToThe` 是先算好的陣列：1、2、4、8 …… 一直到第 15 格"])

# ---------- 05 除法 ----------
def div(x, y):
    r = []
    while y <= x:
        r.append(y)
        y += y
    r.append(y)
    q, out = 0, [(r[-1], None, 0)]
    for y in reversed(r[:-1]):
        left = x - 2 * q * y
        q = 2 * q + (left >= y)
        out.append((y, left, q))
    return out[::-1]


rows = div(175, 3)
assert rows[0][2] == 58
p = [T(63, 30, "↓ y 加倍", "b", 26, "middle"), T(290, 30, "還剩多少", "b", 26, "middle"), T(530, 30, "↑ 商", "b", 26, "middle")]
for i, (yy, left, q) in enumerate(rows):
    y = 46 + i * 57
    last = left is None
    p.append(box(8, y, 110, 42, yy, "white" if last else "blue"))
    if last:
        p += [T(290, y + 30, "比 175 大，回頭", "b", 26, "middle"), box(450, y, 160, 42, 0, "white")]
    else:
        prev = rows[i + 1][2]
        ok = left >= yy
        p += [T(290, y + 30, f"剩 {left}，{'夠' if ok else '不夠'}扣 {yy}", "b" if ok else "muted", 26, "middle"),
              box(450, y, 160, 42, f"{prev}*2{'+1' if ok else ''}={q}", "yellow" if i == 0 else ("mint" if ok else "white"), size=24)]
    if i:
        p += [line(63, y - 13, 63, y - 2), line(530, y - 13, 530, y - 2)]
svg("05", p)
card("05-divide", stage="機制", title="除法：加倍到太大，再回頭", highlight="再回頭", subtitle="像量水：先用最大的杓子舀，剩下的再換小杓",
     life={"emoji": "🪣🥄", "lines": ["175 公升的水", "先用大杓子舀", "舀不滿就換小一號"],
           "lookup": {"title": "剩 1 公升", "rows": ["就是餘數"]}},
     tech="05.svg",
     body=["左邊往下：y 一直加倍，直到比 175 大。右邊往上：商**乘 2**，夠扣再**加 1**。",
           "一層一層呼叫自己（遞迴），最上面那層得到答案 **58**。"],
     example=["驗算：58 × 3 = 174，剩下 1，比 3 小，所以商就是 58",
              "y 加倍可能溢位變成負數，所以 `y < 0` 也要當成太大，不然停不下來"])

# ---------- 06 開根號 ----------
p = [T(8, 32, "√30 是多少？", "b"), T(620, 32, "從大的位元開始試", "muted", 26, "end")]
for x, s in ((90, "試試看"), (290, "平方"), (450, "≤ 30？"), (570, "y")):
    p.append(T(x, 84, s, "b", 26, "middle"))
yv, y = 0, 98
for j in (3, 2, 1, 0):
    t = yv + 2 ** j
    ok = t * t <= 30
    p += [box(10, y + 6, 160, 54, f"{yv} + {2 ** j} = {t}", "white", size=24), arrow(176, y + 33, 226, y + 33, "thin"), box(234, y + 6, 112, 54, t * t, "blue" if ok else "white"),
          T(450, y + 42, "✓ 留下" if ok else "✗ 太大", "b" if ok else "muted", 26, "middle")]
    yv = t if ok else yv
    p.append(box(534, y + 6, 72, 54, yv, "yellow" if j == 0 else "mint" if ok else "white"))
    y += 72
assert yv == isqrt(30) == 5
p += [line(8, 392, 620, 392, "thin dash"), T(8, 428, "前面還試過 128、64、32、16，都太大", "muted")]
svg("06", p)
card("06-sqrt", stage="機制", title="開根號：猜一個，平方看看", highlight="平方看看", subtitle="像猜數字：先猜大的，太大就放棄，剛好就留著",
     life={"emoji": "🎯🤔", "lines": ["「是 8 嗎？」太大", "「是 4 嗎？」可以", "「4 再加 2？」太大", "「4 再加 1？」可以"],
           "lookup": {"title": "答案", "rows": ["5（只要整數）"]}},
     tech="06.svg",
     body=["沒有直接的公式，但**平方很好算**。所以反過來：猜一個數，平方後比大小。",
           "答案最多 8 個位元，由大到小各試一次，**8 圈就結束**。"],
     example=["`Math.sqrt(30)` 得到 5，因為 5 × 5 = 25，6 × 6 = 36",
              "`sqrt(32767)` 會試到 192，平方溢位成負數，所以還要檢查 **> 0**"])

# ---------- 07 peek / poke ----------
p = [T(436, 30, "整個 RAM", "b", 26, "middle")]
cells = [("0", "", "white"), ("1", "", "white"), ("…", None, None), ("5000", "17", "yellow"), ("…", None, None), ("16384", "螢幕", "apricot"), ("24576", "鍵盤", "purple")]
y = 44
for a, v, f in cells:
    if f is None:
        p.append(T(436, y + 26, "⋮", "b", 26, "middle"))
        y += 38
        continue
    p += [box(356, y, 160, 54, v, f, "mono b" if v.isdigit() else ""), T(530, y + 37, a, "mono muted")]
    y += 58
p += [T(8, 68, "static Array", "muted", 24), box(8, 80, 150, 54, "ram = 0", "mint"), arrow(164, 100, 348, 72), T(256, 64, "起點是 0", "muted", 24, "middle"),
      T(8, 208, "ram[5000]", "mono b"), T(8, 246, "= 起點 + 5000", ""), T(8, 284, "= 0 + 5000", ""), path("M 200 238 L 348 232"),
      box(8, 318, 316, 48, "peek(5000) → 17", "mint", "b"), box(8, 378, 316, 48, "poke(5000, 17)", "mint")]
svg("07", p)
card("07-peek-poke", stage="細節", title="把整個 RAM 當成一個陣列", highlight="一個陣列", subtitle="像管理處的萬能鑰匙：整棟樓的櫃子都從 0 號數起",
     life={"emoji": "🗝️🗄️", "lines": ["整棟樓排成一排", "從 0 號開始數", "「幫我開 5000 號」"],
           "lookup": {"title": "櫃號", "rows": ["就是記憶體地址"]}},
     tech="07.svg",
     body=["陣列變數裡裝的就是起點的地址。把它設成 **0**，`ram[i]` 就剛好是第 i 格。",
           "Jack 的編譯器不檢查型別，所以 `let ram = 0;` 不會報錯。"],
     example=["`peek` 只有一行：回傳 `ram[address]`；`poke` 也只有一行",
              "有了它，寫 16384 之後的格子就是畫圖，讀 24576 就是讀鍵盤"])


# ---------- 08 alloc ----------
C = 44


def free(x, y, nxt, size, w, hl=False):
    """空的一塊：next、size、剩下的空間。"""
    n = 86 if len(nxt) > 1 else C
    return [box(x, y, n, 50, nxt, "yellow" if hl else "white", rx=0, size=22), box(x + n, y, 88, 50, size, "cream", rx=0, size=22),
            box(x + n + 88, y, w - n - 88, 50, "空", "white", "muted", 22, 0)]


def used(x, y, n, fill="mint", nxt="–"):
    """借出去的一塊：next、size、n 格資料。"""
    return [box(x, y, C, 50, nxt, "white", "mono faint" if nxt == "–" else "mono b", rx=0, size=24), box(x + C, y, C, 50, n, "cream", rx=0, size=24)] + [
        f'<rect x="{x + (2 + i) * C}" y="{y}" width="{C}" height="50" class="box f-{fill}"/>' for i in range(n)]


p = [T(8, 26, "開機後", "b"), T(100, 26, "整個 heap 是一大塊空地", "muted")]
p += free(8, 38, "0", "14334", 612)
p += [T(8, 112, "next", "muted", 22), T(76, 112, "size", "muted", 22), T(620, 112, "從 2048 開始", "muted", 22, "end")]
p += [T(8, 172, "alloc(3)", "mono b"), T(144, 172, "從尾巴切 3 + 2 = 5 格", "muted")]
p += free(8, 184, "0", "14329", 392) + used(400, 184, 3)
p += [T(488, 258, "16381", "mono b", 22), T(562, 258, "回傳", "b", 22)]
p += [T(8, 318, "alloc(2)", "mono b"), T(144, 318, "再切 2 + 2 = 4 格", "muted")]
p += free(8, 330, "0", "14325", 216) + used(224, 330, 2) + used(400, 330, 3)
p += [T(312, 404, "16377", "mono b", 22), T(386, 404, "回傳", "b", 22), T(488, 404, "16381", "mono faint", 22)]
svg("08", p)
card("08-alloc", stage="細節", title="alloc：切一塊，貼上標籤", highlight="貼上標籤", subtitle="像租倉庫：從大空地隔出一間，門口寫上有幾格",
     life={"emoji": "📦🏷️", "lines": ["「我要 3 格」", "隔出 5 格：", "2 格放標籤", "3 格給你用"],
           "lookup": {"title": "給住戶的號碼", "rows": ["標籤後面那格"]}},
     tech="08.svg",
     body=["每一塊前面都多兩格：**next**（下一塊空地在哪）和 **size**（有幾格能用）。",
           "回傳的是**資料的第一格**，不是標籤，所以住戶不會知道標籤存在。"],
     example=["`16381 − 1` 那格寫著 3：歸還的時候，靠它知道要還幾格",
              "空地夠大才切：`size` 要 **≥ 想要的格數 + 2**，找到第一塊就用"])

# ---------- 09 deAlloc ----------
p = [T(8, 26, "歸還前", "b"), T(100, 26, "空地只有一塊", "muted")]
p += free(8, 40, "0", "14325", 216) + used(224, 40, 2) + used(400, 40, 3)
p += [T(312, 114, "使用中", "muted", 22), T(488, 114, "使用中", "muted", 22)]
p += [line(8, 136, 620, 136, "thin dash"), T(8, 178, "deAlloc(16381)", "mono b"), T(236, 178, "16381 − 2 = 16379，標籤在這", "muted")]
p += free(8, 246, "16379", "14325", 216, True) + used(224, 246, 2) + used(400, 246, 3, "white", "0")
p += [path("M 47 240 L 47 208 L 422 208 L 422 238"), T(400, 320, "16379", "mono b", 22), T(488, 320, "變回空地", "b", 22), T(312, 320, "使用中", "muted", 22),
      T(8, 372, "① 自己的 next 寫 0：我是最後一塊", ""), T(8, 412, "② 原本最後一塊的 next 改成 16379", "")]
svg("09", p)
card("09-dealloc", stage="細節", title="deAlloc：掛回空地名單", highlight="空地名單", subtitle="像退租：不必打掃，只要把號碼寫回空房名單",
     life={"emoji": "🔑📋", "lines": ["「16381 退租」", "名單最後加上", "這一間"],
           "lookup": {"title": "空房名單", "rows": ["一間寫著下一間"]}},
     tech="09.svg",
     body=["所有空地用 next 串成一條，叫做 **freeList**。歸還就是把這一塊**接到最後面**。",
           "格子裡的舊資料**沒有清掉**，所以歸還以後，千萬不要再用那個變數。"],
     example=["下次 `alloc` 會從 2048 開始，沿著 next 一塊一塊找",
              "把 freeList 想成尋寶紙條：每一站都寫著下一站在哪，0 代表結束"])

# ---------- 10 碎片 ----------
u = 27
p = [T(17, 30, "四塊空地，加起來有 14 格可以用", "b")]
x, y = 17, 76
for n in (4, 2, 5, 3):
    p += [box(x, y, 2 * u, 46, n, "yellow", rx=0)] + [f'<rect x="{x + (2 + i) * u}" y="{y}" width="{u}" height="46" class="box f-white"/>' for i in range(n)]
    p += [T(x + (2 + n) * u / 2, 64, f"{n} 格", "muted", 24, "middle"), T(x + (2 + n) * u / 2, 150, "✗", "b", 26, "middle")]
    x += (2 + n) * u
p += [box(17, 164, 146, 48, "alloc(6)", "mint", size=24), T(180, 197, "要連續 6 + 2 = 8 格，每塊都不夠")]
p += [line(8, 232, 620, 232, "thin dash"), T(17, 274, "把相鄰的空地合併（defrag）", "b")]
p += [box(17, 290, 2 * u, 46, 20, "yellow", rx=0), R(17 + 2 * u, 290, 20 * u, 46, "white", 0), T(341, 322, "變成 20 格，標籤只剩一份", "b", 26, "middle")]
p += [box(17, 358, 146, 48, "alloc(6)", "mint", size=24), T(180, 391, "✓ 夠了", "b")]
svg("10", p, W, 422)
card("10-fragment", stage="陷阱", title="碎片：總數夠，卻借不到", highlight="借不到", subtitle="像停車場：空位很多但都分散，遊覽車停不進去",
     life={"emoji": "🚌🅿️", "lines": ["空位有 14 格", "但東一格西一格", "遊覽車要連續 6 格"],
           "lookup": {"title": "解法", "rows": ["請車子挪在一起"]}},
     tech="10.svg",
     body=["借借還還以後，空地越切越小。`alloc` 要**連續**的格子，加起來夠沒有用。",
           "併起相鄰的空地叫 **defrag**。投影片說是額外功能，**不做也能過測試**。"],
     example=["黃色是標籤，每塊佔 2 格；4 + 2 + 5 + 3 = 14 格才是能用的",
              "找不到夠大的空地時，要呼叫 `Sys.error(6)`，意思是 heap 用完了"])

# ---------- 11 像素 ----------
assert 16384 + 200 * 32 + 450 // 16 == 22812 and 450 % 16 == 2
p = [R(8, 8, 236, 128, "apricot", 6), T(24, 40, "512 × 256", "muted", 22), '<circle cx="216" cy="106" r="7" class="f-ink"/>', T(202, 114, "(450, 200)", "mono b", 22, "end"),
     T(268, 38, "第幾列", "muted"), T(362, 38, "200 × 32", "mono"), T(510, 38, "= 6400", "mono b"),
     T(268, 82, "第幾塊", "muted"), T(362, 82, "450 / 16", "mono"), T(510, 82, "= 28", "mono b"),
     T(268, 126, "第幾顆", "muted"), T(362, 126, "剩下的餘數", ""), T(510, 126, "= 2", "mono b"),
     T(8, 190, "16384 + 6400 + 28 =", "mono"), box(326, 160, 116, 46, "22812", "yellow"),
     line(8, 226, 620, 226, "thin dash"), T(8, 262, "螢幕上看：第 0 顆在最左邊", "b")]
for i in range(16):
    p.append(px(10 + i * 38, 276, 38, i == 2))
p += [arrow(105, 344, 105, 322, "thin"), T(122, 344, "第 2 顆", "muted", 24), T(8, 388, "RAM 裡看：第 0 位在最右邊", "b"), T(8, 428, "0000000000000", "mono faint", 28), T(231, 428, "1", "mono b", 28), T(248, 428, "00", "mono faint", 28), T(300, 428, "= 4", "mono b", 28)]
svg("11", p)
card("11-pixel", stage="機制", title="畫一個點：算出是哪一顆燈", highlight="哪一顆燈", subtitle="像大廳的燈牆：一塊燈板有 16 顆燈，一排有 32 塊",
     life={"emoji": "💡🧱", "lines": ["「點亮第 200 排，", "第 450 顆」", "先找燈板", "再找是第幾顆"],
           "lookup": {"title": "一塊燈板", "rows": ["記憶體的一格"]}},
     tech="11.svg",
     body=["螢幕從 16384 開始，一列 32 格，一格 16 點。**商**選格子，**餘數**選位元。",
           "只能改那一位：先讀出整格，改好再寫回去，否則旁邊 15 顆會一起不見。"],
     example=["畫黑：`值 | 4`，把那一位變成 1；畫白：`值 & ~4`，把那一位變成 0",
              "投影片的例子 `drawPixel(450, 200)`，改到的就是 `RAM[22812]`"])


# ---------- 12 畫線 ----------
def walk(dx, dy):
    a = b = diff = 0
    r = []
    while a <= dx and b <= dy:
        r.append((a, b, diff))
        if diff < 0:
            a, diff = a + 1, diff + dy
        else:
            b, diff = b + 1, diff - dx
    return r


steps = walk(5, 3)
s = 60
p = [T(8, 30, "往右 5、往下 3", "b")]
on = {(a, b): i + 1 for i, (a, b, _) in enumerate(steps)}
for b in range(4):
    for a in range(6):
        k = on.get((a, b))
        p.append(f'<rect x="{8 + a * s}" y="{46 + b * s}" width="{s}" height="{s}" class="line thin f-{"apricot" if k else "white"}"/>')
        if k:
            p.append(T(8 + a * s + s / 2, 46 + b * s + 39, k, "mono b", 26, "middle"))
p += [T(392, 76, "diff < 0", "mono b"), box(392, 92, 228, 48, "→ 往右，加 3", "blue", "b"),
      T(392, 192, "否則", "b"), box(392, 208, 228, 48, "↓ 往下，減 5", "yellow", "b"),
      T(8, 334, "每一步的 diff：", "b")]
for i, (a, b, d) in enumerate(steps):
    x = 8 + i * 68
    last = i == len(steps) - 1
    p += [box(x, 350, 62, 48, d, "white" if last else "blue" if d < 0 else "yellow", size=24, rx=4), T(x + 31, 428, "完" if last else "→" if d < 0 else "↓", "b", 26, "middle")]
svg("12", p)
card("12-line", stage="機制", title="畫線：不是往右，就是往下", highlight="不是往右，就是往下", subtitle="像走樓梯：每一步都看自己偏到哪邊，再決定怎麼走",
     life={"emoji": "🪜🧭", "lines": ["偏低了就往右走", "偏高了就往下走", "一路貼著斜線"],
           "lookup": {"title": "指南針", "rows": ["就是 diff 這個數"]}},
     tech="12.svg",
     body=["螢幕只有格子，斜線其實是**一格一格的階梯**。每一步只問：現在偏哪一邊？",
           "本來要用除法比斜率，改成記住 **diff** 之後，每步只剩一次加法或減法。"],
     example=["第 1 格 `diff = 0`，往下走；變成 −5，小於 0，所以接著往右",
              "**水平線要另外處理**：dy = 0 時照這套走，只會畫出第一個點"])

# ---------- 13 畫圓 ----------
r, s = 5, 36
p = []
for dy in range(-r, r + 1):
    w = isqrt(r * r - dy * dy)
    for dx in range(-r, r + 1):
        p.append(px(8 + (dx + r) * s, 8 + (dy + r) * s, s, abs(dx) <= w, "yellow" if dy == -3 else "apricot"))
p += [T(206, 434, "半徑 5，共 11 條橫線", "b", 26, "middle"), arrow(440, 98, 412, 98), T(448, 90, "dy = −3", "mono b"), T(448, 134, "25 − 9 = 16", "mono", 24), T(448, 172, "√16 = 4", "mono", 24),
      T(448, 210, "左右各 4 格", "b"), line(440, 236, 620, 236, "thin dash"), T(448, 276, "dy = ±1", "mono b", 24), T(448, 310, "√24 → 4", "mono", 24), T(448, 352, "dy = 0", "mono b", 24), T(448, 386, "√25 → 5", "mono", 24)]
svg("13", p)
card("13-circle", stage="機制", title="畫圓：疊起來的橫線", highlight="橫線", subtitle="像用長短不一的紙條，一條一條排出一個圓",
     life={"emoji": "✂️⭕", "lines": ["中間的紙條最長", "越往上下越短", "排好就是圓"],
           "lookup": {"title": "紙條多長", "rows": ["畢氏定理算得出來"]}},
     tech="13.svg",
     body=["由上到下，每一列畫一條橫線。一半的長度是 **√(r² − dy²)**，用畢氏定理算。",
           "所以畫圓不需要新招：**開根號**加上**畫橫線**，前面都寫好了。"],
     example=["半徑最大 181：181 × 181 = 32761 還裝得下，182 × 182 就溢位了",
              "半徑很小時看起來方方的，這是正常的，格子太粗而已"])

# ---------- 14 字型 ----------
FONT = {"a": (0, 0, 0, 14, 24, 30, 27, 27, 54, 0, 0), "4": (16, 24, 28, 26, 25, 63, 24, 24, 60, 0, 0), "2": (30, 51, 48, 24, 12, 6, 3, 51, 63, 0, 0)}
s = 36
p = []
for j, v in enumerate(FONT["a"]):
    for i in range(8):
        p.append(px(8 + i * s, 8 + j * s, s, v >> i & 1))
    p.append(T(350, 8 + j * s + 27, v, "mono b" if v else "mono faint", 26, "end"))
p += [T(152, 434, "8 格寬、11 格高", "b", 26, "middle"), path("M 362 134 L 392 134"), box(400, 108, 64, 50, 14, "yellow"), T(478, 142, "= 2+4+8", "mono b", 22),
      T(400, 200, "第 1、2、3 格"), T(400, 236, "（從 0 數起）", "muted", 24),
      line(400, 262, 620, 262, "thin dash"), T(400, 302, "右邊 2 欄、", "muted"), T(400, 338, "最下面 1 列", "muted"), T(400, 374, "固定留白當間隔", "muted")]
svg("14", p)
card("14-font", stage="細節", title="字型：一個字就是 11 個數字", highlight="11 個數字", subtitle="像排字用的模板：哪幾顆燈要亮，事先記好",
     life={"emoji": "🔤🧩", "lines": ["每個字一張模板", "11 排、每排 8 顆", "照著模板點燈"],
           "lookup": {"title": "模板櫃", "rows": ["charMaps 陣列"]}},
     tech="14.svg",
     body=["螢幕只懂像素，不懂文字。所以每個字要事先存成一張小圖，**一列一個數字**。",
           "官方骨架已經給好整套字型，只有大寫 **A** 故意留空，要你自己畫。"],
     example=["`a` 的編號是 97，它的模板是 `0,0,0,14,24,30,27,27,54,0,0`",
              "自己畫 A 時，由左到右每格代表 1、2、4、8、16、32，黑的加起來"])

# ---------- 15 半個 word ----------
s = 26
p = [T(112, 28, "第 0 欄：4", "b", 26, "middle"), T(320, 28, "第 1 欄：2", "b", 26, "middle")]
for j in range(11):
    for i in range(16):
        g = FONT["4"][j] if i < 8 else FONT["2"][j]
        p.append(px(8 + i * s, 42 + j * s, s, g >> (i % 8) & 1, "ink"))
p += [line(216, 36, 216, 336, ""), f'<rect x="8" y="42" width="{16 * s}" height="{s}" class="line" stroke-width="5"/>',
      arrow(470, 55, 432, 55), T(480, 63, "同一格 RAM", "b", 22), T(440, 122, "左半：低 8 位", "", 24), T(440, 156, "值是 16", "muted", 24), T(440, 212, "右半：高 8 位", "", 24), T(440, 246, "值是 30", "muted", 24),
      T(8, 374, "第一列合起來", "muted"), box(180, 344, 330, 46, "16 + 30 × 256 = 7696", "yellow", size=24),
      T(8, 426, "右半邊要先乘 256，才會移到高 8 位", "b")]
assert 16 + 30 * 256 == 7696
svg("15", p)
card("15-half-word", stage="細節", title="兩個字擠在同一格 RAM", highlight="同一格", subtitle="像一塊 16 顆燈的燈板，左右各住一個字",
     life={"emoji": "💡👥", "lines": ["一塊燈板 16 顆", "一個字只要 8 顆", "所以兩個字共用"],
           "lookup": {"title": "換右邊的字", "rows": ["左邊不能碰到"]}},
     tech="15.svg",
     body=["字寬 8、一格 RAM 有 16 位，所以**偶數欄放低 8 位，奇數欄放高 8 位**。",
           "印右邊的字時，左半邊要原樣保留，不然前一個字會被擦掉。"],
     example=["第 col 欄在哪一格：`col / 2`；左半還是右半：看 col 是不是偶數",
              "一個字有 11 列，每往下一列，地址就加 32"])

# ---------- 16 鍵盤 ----------
p = [T(8, 32, "RAM[24576]", "mono b"), T(186, 32, "隨時間的變化（由左到右）", "muted")]
for i, v in enumerate((0, 0, 75, 75, 75, 0)):
    p.append(box(8 + i * 103, 48, 97, 60, v, "yellow" if v else "white", size=28))
p += [T(108, 146, "沒人按", "muted", 24, "middle"), T(365, 146, "K 一直按著", "b", 24, "middle"), T(571, 146, "放開", "muted", 24, "middle")]
for i, (n, a, d, f) in enumerate((("①", "等到不是 0", "有人按了", "blue"), ("②", "記住 c = 75", "是 K", "yellow"), ("③", "等到變回 0", "放開才算數", "blue"), ("④", "印出 c，回傳", "游標往右一格", "mint"))):
    x, y = 8 + (i % 2) * 312, 172 + (i // 2) * 94
    p += [R(x, y, 300, 82, f), T(x + 14, y + 34, f"{n} {a}", "b"), T(x + 46, y + 68, d, "muted", 24)]
p += [T(8, 388, "readLine", "mono b"), T(146, 388, "一直 readChar，直到按 Enter（128）"), T(8, 426, "readInt", "mono b"), T(146, 426, "readLine 之後，再轉成數字")]
svg("16", p)
card("16-readchar", stage="機制", title="讀一個字：等按下，再等放開", highlight="再等放開", subtitle="像門鈴：按一次只能算一次，手放開才結束",
     life={"emoji": "🔔👆", "lines": ["「叮——」還按著", "不能算好幾次", "放開了，記一次"],
           "lookup": {"title": "為什麼要等", "rows": ["電腦比手指快太多"]}},
     tech="16.svg",
     body=["鍵盤就是一格 RAM：按著是代碼，放開是 0。`keyPressed` 只**看一眼**。",
           "`readChar` 多了**兩段等待**，少了第二段，按一下 K 就會讀到一長串 K。"],
     example=["一層疊一層：`keyPressed` → `readChar` → `readLine` → `readInt`",
              "倒退鍵是 129：字串刪掉最後一個字，螢幕上的游標也退一格"])

# ---------- 17 數字與字串 ----------
p = [T(8, 32, "數字 → 字串", "b"), T(166, 32, "先處理前面，最後一位最後才接", "muted"),
     box(8, 48, 80, 50, 314, "blue"), arrow(92, 73, 128, 73, "thin"), box(136, 48, 64, 50, 31, "blue"), arrow(204, 73, 240, 73, "thin"), box(248, 48, 48, 50, 3, "blue"), T(312, 82, "每次 / 10，剩一位就停", "muted", 24)]
for i, (a, b) in enumerate((('"3"', "3"), ('"31"', "接 1"), ('"314"', "接 4"))):
    x = 8 + i * 176
    p += [box(x, 130, 110, 50, a, "purple"), T(x + 55, 208, b, "muted", 24, "middle")]
    if i < 2:
        p.append(arrow(x + 116, 155, x + 168, 155))
p += [line(8, 230, 620, 230, "thin dash"), T(8, 274, "字串 → 數字", "b"), T(166, 274, "每讀一個字，舊的乘 10 再加", "muted")]
v = 0
for i, c in enumerate("314"):
    y = 290 + i * 50
    p += [box(8, y, 60, 42, c, "purple"), T(84, y + 30, f"{ord(c)} - 48 = {c}", "mono muted", 24), arrow(262, y + 21, 304, y + 21, "thin"), T(318, y + 30, f"{v} × 10 + {c} =", "mono", 24)]
    v = v * 10 + int(c)
    p.append(box(530, y, 80, 42, v, "yellow" if i == 2 else "blue"))
svg("17", p)
card("17-int-string", stage="機制", title="數字和字串，互相轉換", highlight="互相轉換", subtitle="像門牌：314 是一個數，也可以是 3、1、4 三塊字牌",
     life={"emoji": "🔢🪧", "lines": ["做門牌：拆成", "3、1、4 三塊", "讀門牌：一塊一塊", "合回 314"],
           "lookup": {"title": "字牌的編號", "rows": ["0 是 48，1 是 49"]}},
     tech="17.svg",
     body=["數字 `3` 和字元 `3` 不一樣：字元其實是代碼 **51**。兩者差 **48**，加減就能換。",
           "除以 10 拆開、乘以 10 合起來，用的都是前面寫好的 `Math`。"],
     example=["`printInt(314)` 要先轉成字串才能印；`readInt` 則是反過來",
              "投影片的演算法只處理 0 以上的數，負號要自己加"])

# ---------- 18 開機 ----------
p = [box(8, 8, 180, 50, "按下重開機", "white", "b"), arrow(194, 33, 226, 33), box(234, 8, 130, 50, "ROM[0]", "white"), arrow(370, 33, 402, 33), box(410, 8, 210, 50, "SP = 256", "white"),
     arrow(515, 62, 515, 88), R(8, 96, 612, 250, "yellow"), T(28, 134, "Sys.init", "mono b"), T(168, 134, "一個一個叫醒", "")]
for i, (n, d, f) in enumerate((("Memory.init", "倉庫先開", "mint"), ("Math.init", "要用陣列", "blue"), ("Screen.init", "", "apricot"), ("Output.init", "字型也是陣列", "purple"), ("Keyboard.init", "", "purple"))):
    x, y = 28 + (i % 2) * 298, 152 + (i // 2) * 64
    p.append(box(x, y, 280, 50, f"{i + 1} {n}", f))
p += [T(330, 312, "最後才輪到你的程式：", "muted", 24),
      arrow(190, 352, 190, 380), box(60, 388, 260, 48, "Main.main", "white"), arrow(326, 412, 362, 412), box(370, 388, 250, 48, "Sys.halt", "white")]
svg("18", p)
card("18-boot", stage="機制", title="開機：倉庫第一個開門", highlight="第一個開門", subtitle="像管理處早上開門：倉庫先開，其他窗口才能領東西",
     life={"emoji": "🌅🔓", "lines": ["先開倉庫", "再開其他窗口", "都好了", "才讓住戶進來"],
           "lookup": {"title": "晚上", "rows": ["停在門口不再動"]}},
     tech="18.svg",
     body=["一開機，硬體只會執行 ROM 第 0 行。那裡寫著：設好堆疊，**呼叫 `Sys.init`**。",
           "**Memory 一定要最先**，因為後面的 Math、Output 一開門就要借陣列。"],
     example=["`String` 和 `Array` 沒有 `init`：它們沒有共用的東西要先準備",
              "`Sys.halt` 是無窮迴圈：硬體不會停，只好讓它原地打轉"])

# ---------- 19 一次換一個 ----------
p = [R(8, 8, 270, 176, "cream"), T(24, 44, "MathTest 資料夾", "b"), box(24, 60, 238, 48, "Main.vm", "white"), box(24, 120, 238, 48, "Math.vm", "blue"),
     R(350, 8, 270, 176, "white"), T(366, 44, "模擬器內建的 OS", "b"), T(366, 84, "Math（這次用不到）", "faint", 24), T(366, 120, "Memory、Output …", "", 24), T(366, 156, "全部都有", "muted", 24),
     T(143, 214, "你寫的", "b", 24, "middle"), T(485, 214, "保證正確", "b", 24, "middle"),
     line(8, 232, 620, 232, "thin dash")]
for i, (c, q, a, f) in enumerate((("Math.multiply", "資料夾裡有", "用你的", "blue"), ("Output.printInt", "資料夾裡沒有", "用內建的", "white"))):
    y = 252 + i * 76
    p += [box(8, y, 256, 54, c, "white", size=24), arrow(270, y + 27, 304, y + 27, "thin"), T(384, y + 36, q, "b", 22, "middle"), arrow(462, y + 27, 492, y + 27, "thin"), box(500, y, 120, 54, a, f, "b", 24)]
p.append(T(8, 426, "結果不對，問題一定在你剛寫的那一個", "b"))
svg("19", p)
card("19-replace-one", stage="實戰", title="一次只換一個零件", highlight="只換一個", subtitle="像修車：一次換一個零件，壞了就知道是誰",
     life={"emoji": "🔧🚗", "lines": ["原廠車跑得好好的", "只換上你做的輪胎", "會晃？就是輪胎"],
           "lookup": {"title": "全部換掉再試", "rows": ["不知道該怪誰"]}},
     tech="19.svg",
     body=["八個類別互相依賴，怎麼單獨測？**模擬器內建一套正確的 OS** 來墊底。",
           "資料夾裡有你的版本就用你的，**沒有才用內建的**。所以寫好一個就能測一個。"],
     example=["以**整個類別**為單位：`Math.vm` 少一個函式也不會補，載入就失敗",
              "內建 OS 只有開視窗時才有；不開視窗，要自己補齊其他 7 個 `.vm`"])

# ---------- 20 四個陷阱 ----------
PW, PH = 437, 139
svg("20a", [box(10, 10, 230, 50, "multiply(x, y)", "blue", size=24), path("M 246 24 L 300 24 L 300 100 L 252 100"), box(10, 78, 230, 50, "let x = x * 2;", "white", size=24), path("M 60 74 L 60 66", "", True), T(316, 54, "又叫到", "b", 24), T(316, 88, "自己", "b", 24)], PW, PH)
svg("20b", [box(10, 10, 150, 50, "182 × 182", "white", size=24), arrow(168, 35, 210, 35), box(218, 10, 209, 50, "33124 太大", "white", "b", 24), arrow(322, 64, 322, 76, "thin"), box(218, 80, 209, 50, "-32412", "yellow"), T(10, 114, "裝不下就變負", "b", 24)], PW, PH)
svg("20c", [box(10, 10, 130, 50, "-32768", "white"), arrow(148, 35, 226, 35), T(187, 24, "abs", "mono b", 22, "middle"), box(234, 10, 130, 50, "-32768", "yellow"), T(10, 112, "正的最多到 32767", "b", 26)], PW, PH)
svg("20d", [box(10, 10, 200, 50, "Array.new(3)", "mint", size=24), arrow(216, 35, 242, 35), box(248, 10, 180, 50, "alloc(3)", "mint", size=24), T(10, 112, "陣列沒有 field，大小由參數決定", "b", 26)], PW, PH)
card("20-pitfalls", type="points", stage="陷阱", title="四個自己寫 OS 才會踩的坑", highlight="才會踩的坑", subtitle="以前寫程式不用管，因為 OS 幫你擋掉了",
     points=[{"icon": "🔁", "heading": "乘法裡不能寫 *", "color": "blue", "tech": "20a.svg",
              "lines": ["`*` 會變成呼叫 `Math.multiply`，", "要寫 `x + x`；除法也一樣。"]},
             {"icon": "💥", "heading": "平方會溢位", "color": "apricot", "tech": "20b.svg",
              "lines": ["一格最多 32767。", "開根號、畫圓都要先防這件事。"]},
             {"icon": "➖", "heading": "-32768 沒有正的版本", "color": "purple", "tech": "20c.svg",
              "lines": ["取絕對值以後還是負的，", "負數乘除時要特別小心。"]},
             {"icon": "📦", "heading": "Array.new 是 function", "color": "mint", "tech": "20d.svg",
              "lines": ["寫成 constructor 會先多借一次，", "所以骨架故意寫 `function`。"]}],
     body=["就算出現錯誤，**訊息也不會告訴你原因**，只會看到答案怪怪的，或一直跑不完。",
           "共同的原因：你現在就是最底層，**下面沒有人幫你處理例外**了。"])

# ---------- 21 一句話的旅程 ----------
p = []
trip = [("Math.multiply", "6、7", "42", "blue"), ("String.setInt", "42", "代碼 52、50", "purple"), ("Output.printChar", "52、50", "16 和 30（第一列）", "purple"), ("Memory.poke", "7696", "寫進螢幕的 RAM", "mint")]
p += [box(8, 4, 440, 48, "do Output.printInt(6 * 7);", "cream"), arrow(134, 56, 134, 76)]
for i, (c, a, b, f) in enumerate(trip):
    y = 84 + i * 72
    p += [box(8, y, 252, 50, c, f, size=24), T(276, y + 34, a, "mono" if i != 3 else "mono b", 24), arrow(368, y + 26, 400, y + 26, "thin"), T(410, y + 34, b, "b", 24)]
    if i < 3:
        p.append(arrow(134, y + 54, 134, y + 68, "thin"))
p += [arrow(134, 354, 134, 378), T(8, 412, "螢幕亮起來", "b")]
s = 7
for j in range(9):
    for i in range(16):
        g = FONT["4"][j] if i < 8 else FONT["2"][j]
        if g >> (i % 8) & 1:
            p.append(f'<rect x="{180 + i * s}" y="{374 + j * s}" width="{s}" height="{s}" class="f-ink"/>')
p.append(T(316, 412, "每個字寫 11 次，一列一次", "muted", 24))
svg("21", p)
card("21-one-line-trip", stage="實戰", title="一句話，走過半個 OS", highlight="走過半個 OS", subtitle="像一張申請單：在各個窗口之間傳，最後燈牆亮起來",
     life={"emoji": "📨🏃", "lines": ["計算窗口：是 42", "字牌窗口：4 和 2", "公告窗口：拿模板", "倉庫窗口：寫進去"],
           "lookup": {"title": "住戶", "rows": ["只說了一句話"]}},
     tech="21.svg",
     body=["把前面的卡接起來：先**乘**，再**轉成字**，查**字型**，最後**寫 RAM**，螢幕就亮了。",
           "每一層只做一小步，再往下交代，這就是「分層」的意思。"],
     example=["用官方模擬器實際跑過，螢幕 RAM 裡真的出現了 `7696`",
              "官方版的字整體往下移 1 列，所以是在 16416，不是 16384"])

# ---------- 22 總覽 ----------
st = [("📦", "Memory", "腳本自動比對", "mint", None), ("🗃️", "Array", "腳本自動比對", "mint", None), ("🧮", "Math", "腳本自動比對", "blue", None), ("🔢", "String", "看 12 行字", "purple", None),
      ("🔤", "Output", "四角 A B C D", "purple", None), ("🏠", "Screen", "房子和太陽", "apricot", None), ("⌨️", "Keyboard", "四個 ok", "purple", None), ("🌅", "Sys", "等 2 秒", "yellow", None)]
card("22-overview", type="flow", stage="總覽", title="八個類別要怎麼一關一關過？", highlight="一關一關", subtitle="每一關只換一個類別，其他七個先用內建的",
     steps=[{k: v for k, v in zip(("icon", "action", "result", "color", "note"), x) if v} for x in st],
     body=["每一關都是四步：**看測試 → 放進你的類別 → 編譯資料夾 → 載入模擬器**。",
           "前三關最適合先做：有標準答案，而且後面的類別都會用到它們。"],
     example=["官方說順序隨意，這是由底層往上疊的建議；`Output` 要自己補上大寫 A",
              "最後把八個檔案一起放進 Pong，能玩，整台電腦就完成了"])
