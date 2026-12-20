#!/usr/bin/env python3
"""產生「算術邏輯指令」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440


def T(x, y, s, cls="", size=26, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}">{escape(s)}</text>'


def R(x, y, w, h, fill="white", rx=10, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill} {extra}"/>'


def box(x, y, w, h, s, fill="white", cls="mono", size=26, rx=10):
    return R(x, y, w, h, fill, rx) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def path(d, cls="", head=True):
    return f'<path d="{d}" class="line f-none {cls}"' + (' marker-end="url(#arrow)"' if head else "") + "/>"


def cell(x, y, w, h, s, kind="blue"):
    """堆疊的一格：blue = 有效元素，old = 殘留舊值，empty = 空位"""
    if kind == "old":
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="line dash f-white"/>'
                + T(x + w / 2, y + h / 2 + 9, s, "mono faint", 26, "middle"))
    return box(x, y, w, h, s, "white" if kind == "empty" else "blue", "mono b", 26, 0)


def stack(x, y, rows, sp, addr=True, w=74, h=46, aw=50):
    """rows = [(位址, 值, kind)]；SP 標在 sp 那一列右側，箭頭指向該格"""
    p = []
    cx = x + (aw if addr else 0)
    for i, (a, v, k) in enumerate(rows):
        if addr:
            p.append(T(cx - 10, y + i * h + h / 2 + 8, str(a), "mono muted sm", 22, "end"))
        p.append(cell(cx, y + i * h, w, h, v, k))
        if a == sp:
            m = y + i * h + h / 2
            p += [box(cx + w + 24, m - 18, 50, 36, "SP", "yellow", "b sm", 22, 8),
                  arrow(cx + w + 24, m, cx + w + 3, m, "thin")]
    return p


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "算術邏輯指令", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


CW, CH = 470, 190  # 比較卡一列

# ---------- 01 二元與一元 ----------
svg("01a", stack(0, 26, [(256, "7", "blue"), (257, "8", "blue"), (258, "", "empty")], 258)
    + [T(229, 82, "add", "mono b", a="middle"), arrow(208, 96, 250, 96)]
    + stack(266, 26, [(256, "15", "blue"), (257, "8", "old"), (258, "", "empty")], 257), CW, CH)
svg("01b", stack(0, 26, [(265, "57", "blue"), (266, "-28", "blue"), (267, "", "empty")], 267)
    + [T(229, 82, "neg", "mono b", a="middle"), arrow(208, 96, 250, 96)]
    + stack(266, 26, [(265, "57", "blue"), (266, "28", "blue"), (267, "", "empty")], 267), CW, CH)
card("01-binary-unary", type="compare", stage="直覺", title="二元少一格，一元不變", highlight=["二元", "一元"],
     subtitle="差別在這條指令要從堆疊拿走幾個數",
     life={"items": [
         {"emoji": "🍽️🍽️", "name": "拿兩個，放一個", "color": "yellow", "line": "疊盤子矮了一個"},
         {"emoji": "🍽️", "name": "拿一個，放一個", "color": "purple", "line": "高度沒有變"}]},
     rows=[{"name": "二元", "color": "yellow", "tech": "01a.svg"},
           {"name": "一元", "color": "purple", "tech": "01b.svg"}],
     body=["**二元**指令彈出兩個、推入一個，所以 SP 淨減 1。",
           "**一元**指令（`neg`、`not`）彈出一個、推入一個，SP 不變。"],
     example=["二元共七個：`add` `sub` `and` `or` `eq` `gt` `lt`",
              "虛線格的 8 是彈出後留下的舊值，已經不在堆疊裡"])

# ---------- 02 SimpleAdd ----------
cols = [("起點", "256", [("", "empty"), ("", "empty"), ("", "empty")], 256),
        ("推入 7", "257", [("7", "blue"), ("", "empty"), ("", "empty")], 257),
        ("推入 8", "258", [("7", "blue"), ("8", "blue"), ("", "empty")], 258),
        ("add", "257", [("15", "blue"), ("8", "old"), ("", "empty")], 257)]
p = [T(36, 91, "SP", "b sm", 22, "end")]
for i, a in enumerate((256, 257, 258)):
    p.append(T(46, 180 + i * 60, str(a), "mono muted sm", 22, "end"))
for c, (name, spv, vals, sp) in enumerate(cols):
    x = 56 + c * 143
    p += [T(x + 33, 36, name, "b" if c < 3 else "b mono", a="middle"), box(x - 4, 62, 74, 42, spv, "yellow", "mono b")]
    for i, (v, k) in enumerate(vals):
        y = 142 + i * 60
        p.append(cell(x, y, 66, 60, v, k))
        if 256 + i == sp:
            p += [box(x + 86, y + 12, 50, 36, "SP", "yellow", "b sm", 22, 8), arrow(x + 86, y + 30, x + 69, y + 30, "thin")]
p += [path("M518 360 V266", "thin dash"),
      T(612, 392, "8 還留在 RAM[257]，但 SP 指著這格", "b", a="end"),
      T(612, 428, "它已經是空位，下次推入就被蓋掉", "muted", a="end")]
svg("02", p)
card("02-simple-add", stage="機制", title="7 + 8 在 RAM 裡怎麼變", highlight="7 + 8",
     subtitle="像拿走盤子時只移動便條，舊盤子沒有特地清走",
     life={"emoji": "🍽️📝", "lines": ["便條夾在下一個空位", "便條上移，就算拿走了", "舊東西等著被蓋掉"],
           "lookup": {"title": "判斷的標準", "rows": ["便條之前才算數"]}},
     tech="02.svg",
     body=["`add` 取出 8 和 7，把 **15 寫回 RAM[256]**，再讓 SP 停在 257。",
           "彈出不會清除記憶體：某格算不算在堆疊裡，**只看 SP**。"],
     example=["SimpleAdd.vm：`push constant 7`、`push constant 8`、`add`",
              "結束時 RAM[0] = 257、RAM[256] = 15，RAM[257] 仍是 8（實測）"])

# ---------- 03 運算元順序 ----------
def order(name, expr, res, final, ok):
    svg(name, [T(30, 66, "x", "b", a="middle"), cell(52, 34, 80, 48, "84"), T(30, 114, "y", "b", a="middle"),
               cell(52, 82, 80, 48, "112"), T(92, 166, "先彈出 y", "sm muted", 22, "middle"),
               arrow(140, 82, 182, 82), box(190, 56, 152, 52, expr, "white", "mono b"),
               arrow(346, 82, 382, 82), box(390, 56, 76, 52, res, "yellow" if ok else "white", "mono b"),
               T(466, 160, final, "b", a="end")], CW, CH)

order("03a", "84 - 112", "-28", "最後得到 −91，正確", True)
order("03b", "112 - 84", "28", "最後得到 −115，錯了", False)
card("03-operand-order", type="compare", stage="細節", title="先彈出來的是 y", highlight="y",
     subtitle="後放的先拿到，所以 sub 要算「後拿到的減先拿到的」",
     life={"items": [
         {"emoji": "💸", "name": "84 − 112", "color": "yellow", "line": "有 84 付 112，欠 28"},
         {"emoji": "💰", "name": "112 − 84", "color": "white", "line": "有 112 付 84，剩 28"}]},
     rows=[{"name": "x − y", "color": "yellow", "tech": "03a.svg"},
           {"name": "y − x", "color": "white", "tech": "03b.svg"}],
     body=["x 先推入、y 後推入，所以**頂端是 y**。`sub` 要算 x − y，寫反時正負號顛倒。",
           "`gt` 和 `lt` 也看順序；`add`、`and`、`or`、`eq` 則不受影響。"],
     example=["取自 StackTest.vm 的 `push constant 112`、`sub`",
              "只把 `sub` 寫反，RAM[265] 變成 −115，測試失敗（實測）"])

# ---------- 04 真假值 ----------
def truth(name, val, bits, inv, res, concl, ok):
    svg(name, [T(0, 48, "true", "b"), box(70, 18, 282, 46, bits, "blue", "mono"), T(364, 50, "= " + val, "mono b"),
               T(0, 104, "每一位都反過來", "muted sm", 22), arrow(211, 68, 211, 114),
               T(0, 152, "not", "mono b"), box(70, 122, 282, 46, inv, "yellow" if ok else "white", "mono"),
               T(364, 154, "= " + res, "mono b"), T(238, 104, concl, "b sm", 22)], CW, CH)

truth("04a", "1", "0" * 15 + "1", "1" * 15 + "0", "-2", "不是 0，所以還算真", False)
truth("04b", "-1", "1" * 16, "0" * 16, "0", "剛好是 false", True)
card("04-true-minus-one", type="compare", stage="細節", title="為什麼 true 是 −1？", highlight="−1",
     subtitle="Hack 的 not 一次翻轉 16 個位元，不是只翻一個",
     life={"items": [
         {"emoji": "💡", "name": "16 盞只亮一盞", "color": "white", "line": "全部切換，剩 15 盞亮"},
         {"emoji": "🌞", "name": "16 盞全亮", "color": "yellow", "line": "全部切換，就全暗"}]},
     rows=[{"name": "用 1", "color": "white", "tech": "04a.svg"},
           {"name": "用 −1", "color": "yellow", "tech": "04b.svg"}],
     body=["官方規定 **true = −1、false = 0**。−1 的 16 個位元全是 1，0 的全是 0，",
           "所以同一個按位元的 `not`，對真假值也剛好成立。"],
     example=["`and`：−1 & 0 = 0；`or`：−1 | 0 = −1；`not`：!(−1) = 0",
              "比較結果寫成 1：RAM[256] 應為 −1 卻是 1，測試失敗（實測）"])

# ---------- 05 比較流程 ----------
p = [box(20, 6, 270, 50, "算出 d = x − y", "blue", "b"), T(306, 40, "17 和 16：d = 1", "muted"),
     arrow(155, 58, 155, 88),
     '<path d="M155 92 L290 147 L155 202 L20 147 Z" class="box f-yellow"/>',
     T(155, 156, "條件成立？", "b", a="middle"),
     path("M292 147 H360 V238"), T(376, 212, "成立，跳走", "b"),
     arrow(155, 204, 155, 238),
     box(40, 244, 230, 52, "不跳：寫入 0", "white", "b"), box(330, 244, 230, 52, "寫入 −1", "white", "b"),
     path("M155 298 V338"), path("M445 298 V369 H278"),
     box(40, 344, 230, 50, "會合，繼續", "purple", "b"),
     T(40, 438, "兩條路都要把 SP 停在同一格", "muted")]
for i, (c, d) in enumerate((("eq", "d = 0"), ("gt", "d > 0"), ("lt", "d < 0"))):
    p += [T(440, 88 + i * 36, c, "mono b"), T(490, 88 + i * 36, d)]
svg("05", p)
card("05-compare-flow", stage="機制", title="比較：先相減，再跳躍", highlight=["相減", "跳躍"],
     subtitle="像用天平比重量：看往哪邊斜，再寫下答案",
     life={"emoji": "⚖️📝", "lines": ["天平不會說「是」", "只會往一邊傾斜", "人看完再寫下答案"],
           "lookup": {"title": "紙條只寫兩種", "rows": ["成立 → −1", "不成立 → 0"]}},
     tech="05.svg",
     body=["Hack 沒有「等於」「大於」這種運算，只有**條件跳躍**會看正負。",
           "所以 `eq`、`gt`、`lt` 都先相減，再分兩條路寫出 −1 或 0。"],
     example=["`17 16 eq`：d = 1，不是 0 → 寫入 0（false）",
              "`891 892 lt`：d = −1，小於 0 → 寫入 −1（true）"])

# ---------- 06 標籤不重複 ----------
def label(name, good):
    names = [("第 1 個", "eq"), ("第 2–9 個", "比較"), ("其餘", "算術")]
    xs = [(3, 110), (150, 150), (338, 128)]
    p = []
    for i, ((x, w), (a, b)) in enumerate(zip(xs, names)):
        p += [R(x, 74, w, 68, "purple" if i != 1 or good else "white", 8, "" if i != 1 or good else "dash"),
              T(x + w / 2, 102, a, "b" if i != 1 or good else "faint", 26, "middle"),
              T(x + w / 2, 132, b, "" if i != 1 or good else "faint", 26, "middle")]
    if good:
        p += [path("M56 72 V48 H170 V68"), T(184, 46, "@EQ$0 只有一個 (EQ$0)"),
              arrow(302, 108, 332, 108), T(0, 180, "SP = 266，十個結果都在", "b")]
    else:
        p += [path("M56 72 V48 H400 V68"), T(70, 36, "@EQ 跳到最後一個 (EQ)"),
              T(0, 180, "SP = 258，只剩兩個結果", "b")]
    svg(name, p, CW, CH)

label("06a", False)
label("06b", True)
card("06-unique-labels", type="compare", stage="陷阱", title="每次比較都要新標籤", highlight="新標籤",
     subtitle="StackTest 有 9 個比較，共用一個名字就會跳錯地方",
     life={"items": [
         {"emoji": "🚪", "name": "九扇門同名", "color": "white", "line": "送貨員全跑到最後一扇"},
         {"emoji": "🔢", "name": "門牌各有編號", "color": "yellow", "line": "每次都送對地方"}]},
     rows=[{"name": "同名", "color": "white", "tech": "06a.svg"},
           {"name": "編號", "color": "yellow", "tech": "06b.svg"}],
     body=["翻譯器每翻一個比較就輸出一組標籤，名字後面要接**遞增的流水號**。",
           "桌面版組譯器遇到重複標籤不會報錯，只會採用**最後一個**的位址。"],
     example=["同名時第 1 個 `eq` 成立就跳走，第 2–9 個比較沒執行（實測）",
              "`EQ$0` 只是示範名稱；不要取成 `StackTest.0`，那是 static 變數"])

# ---------- 07 溢位 ----------
p = [box(14, 14, 290, 52, "32767 - (-1)", "blue", "mono b"), arrow(308, 40, 350, 40), T(362, 49, "應該是 32768", "b"),
     # 數線
     '<line x1="40" y1="200" x2="540" y2="200" class="line"/>']
for x, s in ((40, "-32768"), (290, "0"), (540, "32767")):
    p += [f'<line x1="{x}" y1="188" x2="{x}" y2="212" class="line"/>',
          T(x if x != 40 else 14, 244, s, "mono b", a="start" if x == 40 else "middle")]
p += [f'<circle cx="590" cy="200" r="13" class="line dash f-white"/>', T(570, 166, "放不下", "b", a="end"),
      path("M590 184 V112 H40 V180"), T(290, 102, "多出的 1 繞回最左邊", "b", a="middle"),
      '<circle cx="40" cy="200" r="13" class="box f-yellow"/>',
      box(14, 284, 270, 52, "得到 -32768", "yellow", "b"), arrow(288, 310, 330, 310), T(342, 319, "看起來小於 0", "b"),
      T(14, 384, "於是判定「32767 > −1 不成立」", "b"), T(14, 424, "VM 模擬器的 gt 卻回答 −1（成立）", "muted")]
svg("07", p)
card("07-overflow", stage="陷阱", title="差太大時，比較會說反", highlight="說反",
     subtitle="像三位數的里程表：999 再加 1，顯示 000",
     life={"emoji": "🚗🔢", "lines": ["里程表只有三位數", "999 再走 1 公里", "看起來反而變少了"],
           "lookup": {"title": "Hack 的一格", "rows": ["−32768 到 32767"]}},
     tech="07.svg",
     body=["若只看 x − y 的正負，**真正的差超出 −32768 到 32767** 時，`gt`、`lt` 會答反。",
           "`eq` 不受影響：16 位元的差是 0，兩數就一定相等。"],
     example=["相減再跳：`32767 -1 gt` 得到 0；桌面版 VM 模擬器得到 −1（實測）",
              "StackTest 只比較非負數，差不會超界，所以測不到這個問題"])

# ---------- 08 -91 ----------
p = [T(168, 36, "十進位", "b", a="end"), T(204, 36, "16 個位元", "b")]
rows = [("x", "57", 57, "blue"), ("y", "28", 28, "blue"), ("and", "24", 24, "yellow"),
        ("82", "82", 82, "blue"), ("or", "90", 90, "yellow"), ("not", "-91", -91, "yellow")]
notes = ["", "", "都是 1", "", "有 1 就好", "全部翻轉"]
for i, ((op, d, v, f), n) in enumerate(zip(rows, notes)):
    y = 52 + i * 62
    op = {"x": "", "y": "", "82": "推入"}.get(op, op)
    p += [T(14, y + 33, op, "mono b" if op != "推入" else ""), T(168, y + 33, d, "mono b", a="end"),
          box(194, y, 288, 46, f"{v & 0xffff:016b}", f, "mono"), T(496, y + 32, n, "")]
svg("08", p)
card("08-minus-91", stage="實戰", title="StackTest 最後的 −91", highlight="−91",
     subtitle="把前面算出的 57 和 28，一個位元一個位元往下算",
     life={"emoji": "🚦✍️", "lines": ["and：兩邊都亮才亮", "or：有一邊亮就亮", "not：亮暗全部對調"],
           "lookup": {"title": "前半段算術", "rows": ["31 + 53 = 84", "84 − 112 = −28", "neg → 28"]}},
     tech="08.svg",
     body=["這裡的 `and`、`or`、`not` 處理的是**一般整數**，不是真假值，",
           "所以翻譯時要對 16 個位元逐一運算，不能先轉成真或假。"],
     example=["`24 = 16 + 8`，`90 = 64 + 16 + 8 + 2`，`!90 = −90 − 1 = −91`",
              "StackTest.cmp 的 RAM[265] 就是 −91，SP 是 266"])

# ---------- 09 總覽 ----------
card("09-overview", type="flow", stage="總覽", title="一條算術指令怎麼翻？", highlight="怎麼翻",
     subtitle="以 7 + 8 的 add 為例，起點是 SP = 258",
     steps=[
         {"icon": "📖", "action": "認出指令", "result": "add：二元", "color": "purple", "note": "一元跳過 2"},
         {"icon": "🍽️", "action": "彈出 y", "result": "拿到 8，SP 變 257", "color": "yellow"},
         {"icon": "👆", "action": "找到 x", "result": "SP 上一格的 7", "color": "blue"},
         {"icon": "🧮", "action": "計算", "result": "7 + 8 = 15", "color": "white", "note": "比較要跳躍"},
         {"icon": "✍️", "action": "原地寫回", "result": "RAM[256] = 15", "color": "blue"},
         {"icon": "📝", "action": "SP 已就位", "result": "停在 257", "color": "yellow"}],
     body=["九個指令的**取值和寫回大同小異，主要差在第 4 步**，片段可以共用。",
           "直接改寫頂端那格，就不必再彈出一次、推入一次。"],
     example=["照定義做：SP 258 → 257 → 256 → 257；原地改：258 → 257",
              "兩種做法結束時，SP 和頂端的值完全相同"])
