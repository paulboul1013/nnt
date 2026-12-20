#!/usr/bin/env python3
"""產生「虛擬機與堆疊」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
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


def line(x1, y1, x2, y2, cls="thin"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}"/>'


def stack(x, y, vals, w=76, h=40, hl=None, sp=True, size=26):
    """由上往下長的堆疊：粗線是底部，最下面的虛線格是 SP 指的空位。"""
    p = [f'<line x1="{x-8}" y1="{y}" x2="{x+w+8}" y2="{y}" class="line" style="stroke-width:6"/>']
    for i, v in enumerate(vals):
        p.append(box(x, y + i * h, w, h, str(v), "yellow" if i == hl else "blue", "mono b", size, 0))
    ye = y + len(vals) * h
    p.append(R(x, ye, w, h, "white", 0, "thin dash"))
    if sp:
        p.append(box(x - 74, ye + (h - 32) / 2, 54, 32, "SP", "yellow", "b sm", 22, 6))
        p.append(f'<path d="M{x-17} {ye+h/2-9} L{x-3} {ye+h/2} L{x-17} {ye+h/2+9} Z" class="box f-ink" style="stroke-width:1"/>')
    return "".join(p)


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "虛擬機與堆疊", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 兩段式編譯 ----------
p = [T(60, 34, "高階語言", "b", a="middle"), T(274, 34, "VM 指令", "b", a="middle"), T(530, 34, "組合語言", "b", a="middle"),
     box(8, 160, 104, 56, "7 + 8", "white", "mono b"),
     arrow(116, 188, 140, 188), T(60, 258, "編譯器", "", a="middle"), T(60, 292, "p10、p11", "muted sm", 22, "middle")]
for i, (s, c) in enumerate([("push constant 7", "blue"), ("push constant 8", "white"), ("add", "white")]):
    p.append(box(146, 92 + i * 72, 258, 52, s, c, "mono b" if i == 0 else "mono"))
p += [arrow(408, 118, 446, 118), T(275, 346, "VM 翻譯器", "", a="middle"), T(275, 380, "p7、p8", "muted sm", 22, "middle"),
      R(454, 52, 152, 300, "purple")]
for i, s in enumerate(["@7", "D=A", "@SP", "A=M", "M=D", "@SP", "M=M+1"]):
    p.append(T(478, 90 + i * 40, s, "mono"))
p += [T(530, 388, "1 條變 7 條", "b", a="middle")]
svg("01", p, h=410)
card("01-two-tier", stage="直覺", title="虛擬機 VM：中間那一層", highlight="虛擬機 VM",
     subtitle="像菜單和廚房動作之間的口令",
     life={"emoji": "🧾👨‍🍳", "lines": ["客人點菜：高階語言", "口令單：VM 指令", "口譯員展開口令", "廚房動作：組合語言"],
           "lookup": {"title": "p7 要寫的是", "rows": ["口譯員"]}},
     tech="01.svg",
     body=["編譯器先產生 **VM 指令**，再由 **VM 翻譯器**展開成組合語言。",
           "分成兩段，每一段要跨越的落差就小很多。"],
     example=["`push constant 7` 展開後是 7 條 Hack 指令",
              "編譯器不必知道 Hack 的 A、D、M 怎麼用"])

# ---------- 02 m×n ----------
ys = [32, 80, 128]


def ends():
    q = []
    for i, y in enumerate(ys):
        q += [box(2, y - 19, 100, 38, "語言 " + "ABC"[i], "white", ""), box(368, y - 19, 100, 38, f"平台 {i+1}", "purple", "")]
    return q


svg("02a", ends() + [line(102, a, 368, b) for a in ys for b in ys], 470, 160)
svg("02b", ends() + [line(102, a, 188, 80) for a in ys] + [line(282, 80, 368, b) for b in ys]
    + [box(188, 54, 94, 52, "VM", "yellow", "b")], 470, 160)
card("02-m-by-n", type="compare", stage="機制", title="為什麼要多一層？", highlight="多一層",
     subtitle="3 種語言要在 3 種電腦上跑，要寫幾支翻譯程式？",
     life={"items": [
         {"emoji": "🕸️", "name": "兩兩互譯", "color": "apricot", "line": "每一對都要口譯"},
         {"emoji": "🤝", "name": "共同語言", "color": "mint", "line": "大家都先譯成它"}]},
     rows=[{"name": "一段式", "color": "apricot", "tech": "02a.svg"},
           {"name": "兩段式", "color": "mint", "tech": "02b.svg"}],
     body=["圖上一條線就是一支程式。**一段式要 3 × 3 = 9 支**；",
           "兩段式是 3 個編譯器加 3 個 VM 翻譯器，**共 6 支**。"],
     example=["新增第 4 種平台：一段式再寫 3 支，兩段式只再寫 1 支",
              "代價：多轉一手，產生的機器碼通常比較沒效率"])

# ---------- 03 三種實作 ----------
PW, PH = 268, 320
for n, en, f, t1, t2 in (("03a", "Native", "cream", "特製硬體", "內建堆疊與 SP"),
                         ("03b", "Emulation", "mint", "模擬器程式", "用陣列當堆疊"),
                         ("03c", "Translation", "purple", "一段 Hack 指令", "操作 RAM")):
    svg(n, [T(134, 34, en, "b muted", a="middle"), box(74, 62, 120, 50, "add", "blue", "mono b"), arrow(134, 116, 134, 168),
            R(16, 176, 236, 120, "apricot" if n == "03a" else f), T(134, 224, t1, "b", a="middle"), T(134, 270, t2, "", a="middle")], PW, PH)
card("03-implementations", type="points", stage="機制", title="VM 指令怎麼真的動起來？", highlight="真的動起來",
     subtitle="同一條 add，有三種實作方式",
     points=[
         {"icon": "🔩", "heading": "原生", "color": "apricot", "tech": "03a.svg", "lines": ["擴充硬體與指令集，", "硬體直接執行。"]},
         {"icon": "🖥️", "heading": "模擬", "color": "mint", "tech": "03b.svg", "lines": ["用高階語言寫程式，", "逐條執行 VM 指令。"]},
         {"icon": "🗣️", "heading": "翻譯", "color": "purple", "tech": "03c.svg", "lines": ["p7 用這種：產生", "目標電腦的指令。"]}],
     body=["三種做法算出的結果要一樣，差別在**誰負責把 add 做出來**。",
           "官方的 VM 模擬器屬於第二種，你要寫的 VM 翻譯器屬於第三種。"])

# ---------- 04 push / pop ----------
p = [T(80, 34, "原本", "b", a="middle"), stack(90, 60, [12, 3], hl=1), T(10, 224, "x = 7", "mono"), T(10, 260, "y = 12", "mono"),
     box(218, 44, 118, 48, "push x", "white", "mono b"), arrow(340, 68, 408, 68),
     stack(486, 24, [12, 3, 7], hl=2), T(224, 130, "7 放進空位", ""), T(224, 164, "SP 下移一格", "muted"),
     line(200, 212, 618, 212, "thin dash"),
     box(218, 256, 118, 48, "pop y", "white", "mono b"), arrow(340, 280, 408, 280),
     stack(486, 244, [12], hl=0), T(224, 342, "3 離開堆疊", ""), T(224, 376, "存進 y，y = 3", ""),
     T(486, 366, "頂端剩 12", ""),
     R(10, 320, 34, 28, "yellow", 4), T(54, 343, "頂端", "sm", 22)]
svg("04", p, h=400)
card("04-push-pop", stage="直覺", title="堆疊：只動頂端", highlight="堆疊",
     subtitle="像疊盤子，最後放上去的最先拿走",
     life={"emoji": "🍽️📌", "lines": ["push：疊上一個盤子", "pop：拿走最上面那個", "便條夾在下一個空位"],
           "lookup": {"title": "圖是倒著畫的", "rows": ["粗線是桌面", "頂端在最下方"]}},
     tech="04.svg",
     body=["**push** 把值推入頂端，**pop** 把頂端的值彈出並存到指定的地方。",
           "**SP 指向下一個空位**，頂端元素在它的前一格。"],
     example=["`push x` 是複製：推入之後 x 仍然是 7",
              "`pop y` 會覆寫 y：原本的 12 被 3 蓋掉"])

# ---------- 05 堆疊算術 ----------
p = [T(112, 34, "add 之前", "b", a="middle"), stack(90, 58, [12, 3, 7], hl=2, w=72),
     R(204, 58, 180, 150, "cream"), T(294, 94, "add", "mono b", a="middle"), T(294, 134, "彈出 7 和 3", "", a="middle"),
     T(294, 174, "3 + 7 = 10", "b", a="middle"), arrow(168, 130, 199, 130), arrow(388, 130, 438, 130),
     T(552, 34, "add 之後", "b", a="middle"), stack(530, 58, [12, 10], hl=1, w=72),
     line(10, 246, 618, 246, "thin dash"),
     stack(90, 276, [12, 10], hl=1, w=72),
     R(204, 270, 180, 126, "cream"), T(294, 306, "neg", "mono b", a="middle"), T(294, 344, "只彈出 10", "", a="middle"),
     T(294, 380, "變號 → -10", "b", a="middle"), arrow(168, 336, 199, 336), arrow(388, 336, 438, 336),
     stack(530, 276, [12, -10], hl=1, w=72)]
svg("05", p, h=410)
card("05-stack-arithmetic", stage="機制", title="堆疊算術：彈出、計算、推回", highlight="堆疊算術",
     subtitle="像從盤子頂端拿走材料，再放回一盤成品",
     life={"emoji": "🥣🍽️", "lines": ["拿走最上面兩盤", "混成一盤", "成品疊回最上面"],
           "lookup": {"title": "底下的盤子", "rows": ["12 完全沒被碰到"]}},
     tech="05.svg",
     body=["每條算術邏輯指令都是三步：**彈出需要的個數、計算、推回一個結果**。",
           "指令不必寫運算元在哪，因為一定在堆疊頂端。"],
     example=["`add` 用掉 2 個、推回 1 個，堆疊少一格",
              "`neg` 用掉 1 個、推回 1 個，高度不變"])


# ---------- 06 / 08 算式逐步 ----------
def trace(name, steps, extra=()):
    q = []
    for i, (c, v, hl) in enumerate(steps):
        x, y = (i % 4) * 157, 4 + (i // 4) * 240
        q += [box(x + 16, y, 130, 42, c, "white" if c.startswith("p") else "apricot", "mono b sm", 24),
              stack(x + 76, y + 60, v, w=72, hl=hl)]
    s = "".join(q).replace('font-size="26" class="mono b" text-anchor="middle">false', 'font-size="22" class="b sm" text-anchor="middle">false')
    s = s.replace('font-size="26" class="mono b" text-anchor="middle">true', 'font-size="22" class="b sm" text-anchor="middle">true')
    svg(name, [s, *extra], h=468)


trace("06", [("push 2", [2], 0), ("push x", [2, 7], 1), ("sub", [-5], 0), ("push y", [-5, 12], 1),
             ("push 9", [-5, 12, 9], 2), ("add", [-5, 21], 1), ("add", [16], 0), ("pop d", [], None)])
card("06-arithmetic-trace", stage="實戰", title="d = (2 - x) + (y + 9)", highlight="d",
     subtitle="x = 7、y = 12，每格是指令執行後的堆疊",
     life={"emoji": "🧮🍽️", "lines": ["先備好左邊半成品", "再備好右邊半成品", "最後兩盤合成一盤"],
           "lookup": {"title": "中間結果", "rows": ["2 - 7 = -5", "12 + 9 = 21", "-5 + 21 = 16"]}},
     tech="06.svg",
     body=["算右邊時，左邊的 **-5 留在堆疊裡等**，不必另外取暫存變數。",
           "兩個半成品都在頂端時，最後一個 `add` 才把它們合起來。"],
     example=["`pop d` 之後 d = 16，堆疊回到執行前的高度",
              "括號消失了：先後順序已經寫在指令順序裡"])

# ---------- 07 順序 ----------
for n, a, b, r in (("07a", 2, 7, -5), ("07b", 7, 2, 5)):
    svg(n, [stack(82, 18, [a, b], w=54, h=42, hl=1), T(146, 48, "x", "mono b"), T(146, 90, "y", "mono b"),
            arrow(172, 72, 214, 72), box(222, 46, 150, 52, f"{a} - {b}", "cream", "mono b"), arrow(376, 72, 402, 72),
            box(410, 46, 56, 52, str(r), "yellow", "mono b", 26, 6), T(222, 136, "x - y", "mono")], 470, 160)
card("07-operand-order", type="compare", stage="陷阱", title="sub 是誰減誰？", highlight="誰減誰",
     subtitle="先推入的是 x，後推入的在頂端，是 y",
     life={"items": [
         {"emoji": "💰", "name": "有 2 花 7", "color": "apricot", "line": "還欠 5"},
         {"emoji": "💵", "name": "有 7 花 2", "color": "mint", "line": "還剩 5"}]},
     rows=[{"name": "先推 2", "color": "apricot", "tech": "07a.svg"},
           {"name": "先推 7", "color": "mint", "tech": "07b.svg"}],
     body=["規則是 **x op y**，順序和你寫算式時一樣。但**頂端是 y，會先被彈出**，",
           "直覺寫成「先彈出的減後彈出的」就反了。"],
     example=["推入 2、7：`sub` 得 -5，`lt` 得 true，`gt` 得 false",
              "`add`、`eq`、`and`、`or` 對調也一樣，所以測不出這個錯"])

# ---------- 08 邏輯 ----------
trace("08", [("push x", [15], 0), ("push 7", [15, 7], 1), ("lt", ["false"], 0), ("push y", ["false", 8], 1),
             ("push 8", ["false", 8, 8], 2), ("eq", ["false", "true"], 1), ("or", ["true"], 0)],
      [T(492, 274, "算完了", "b"), T(492, 314, "true 留在"), T(492, 350, "堆疊頂端")])
card("08-logic-trace", stage="實戰", title="(x < 7) or (y == 8)", highlight="or",
     subtitle="x = 15、y = 8，條件判斷也是同一套做法",
     life={"emoji": "✅❌", "lines": ["第一題：15 小於 7 嗎？", "第二題：8 等於 8 嗎？", "有一題對就過關"],
           "lookup": {"title": "兩題答案", "rows": ["第一題 false", "第二題 true"]}},
     tech="08.svg",
     body=["`lt` 和 `eq` 各吃掉兩個**整數**，推回一個**布林值**。",
           "`or` 再吃掉兩個布林值，推回最後答案。"],
     example=["在 Hack 平台上 false 存成 0，true 存成 -1",
              "這裡沒有 `pop`，所以結果留在堆疊上給後面使用"])

# ---------- 09 變數對應區段 ----------
p = []
for k, (n, f, rows) in enumerate([("static", "apricot", [("s1", "30"), ("s2", "")]),
                                  ("argument", "mint", [("x", "7"), ("y", "12")]),
                                  ("local", "mint", [("a", ""), ("b", ""), ("c", "42")])]):
    x = 20 + k * 208
    p.append(T(x + 98, 32, n, "mono b", a="middle"))
    for i, (v, val) in enumerate(rows):
        hot = (n, i) in (("static", 0), ("argument", 1), ("local", 2))
        y = 46 + i * 44
        p += [T(x, y + 31, str(i), "mono muted"), box(x + 26, y, 82, 44, val, "yellow" if hot else f, "mono b", 26, 0) if val else R(x + 26, y, 82, 44, f, 0),
              T(x + 118, y + 31, v, "mono b" if hot else "mono")]
p += [line(10, 204, 618, 204, "thin dash")]
cmds = [("push static 0", "拿 s1", [30]), ("push argument 1", "拿 y", [30, 12]), ("add", "相加", [42]), ("pop local 2", "存回 c", [])]
for i, (c, d, v) in enumerate(cmds):
    y = 220 + i * 50
    p += [box(20, y, 262, 42, c, "white", "mono b"), T(298, y + 30, d, "")]
    xs = 420
    p += [T(xs, y + 30, "堆疊", "muted sm", 22)]
    p += [box(xs + 54 + j * 60, y, 60, 42, str(z), "blue", "mono b", 26, 0) for j, z in enumerate(v)]
    if not v:
        p.append(T(xs + 62, y + 30, "空", "muted"))
svg("09", p, h=424)
card("09-variables-to-segments", stage="機制", title="c = s1 + y 怎麼變成 VM？", highlight="c = s1 + y",
     subtitle="像置物櫃：變數名換成「哪一排、第幾格」",
     life={"emoji": "🗄️🔢", "lines": ["同類東西放同一排", "每一排都從 0 號起", "只報排名和格號"],
           "lookup": {"title": "編譯器排的位置", "rows": ["s1 → static 0", "y → argument 1", "c → local 2"]}},
     tech="09.svg",
     body=["編譯器依變數的**種類**選區段，依宣告順序給編號。",
           "所以 VM 指令裡看不到 `s1`、`y`、`c` 這些名字。"],
     example=["`bar(int x, int y)`：x 是 `argument 0`，y 是 `argument 1`",
              "設 s1 = 30、y = 12，執行後 c = 42"])

# ---------- 10 八個區段 ----------
p = []
g = [("constant", "常數 0、1、2…", "cream"), ("argument", "函式的參數", "mint"),
     ("local", "函式的區域變數", "mint"), ("static", "類別的靜態變數", "apricot"),
     ("this", "物件的欄位", "mint"), ("that", "陣列的元素", "mint"),
     ("pointer", "this、that 的起點", "apricot"), ("temp", "編譯器的暫存格", "apricot")]
for i, (n, d, f) in enumerate(g):
    x, y = 8 + (i % 2) * 312, 6 + (i // 2) * 94
    p += [R(x, y, 300, 84, f), T(x + 16, y + 34, n, "mono b"), T(x + 16, y + 70, d)]
p += [box(104, 406, 90, 48, "堆疊", "blue", "b"), arrow(500, 420, 202, 420), arrow(200, 442, 498, 442),
      box(506, 406, 90, 48, "區段", "white", "b"), T(350, 410, "push", "mono b", a="middle"), T(350, 472, "pop", "mono b", a="middle")]
svg("10", p, h=486)
card("10-eight-segments", stage="細節", title="8 個虛擬記憶體區段", highlight="8 個",
     subtitle="像 8 排置物櫃，各放一類東西",
     life={"emoji": "🗄️🏷️", "lines": ["每排有自己的用途", "開櫃的口令都一樣", "所有計算都經過盤子"],
           "lookup": {"title": "唯一的例外", "rows": ["constant 只能拿", "不能放"]}},
     tech="10.svg",
     body=["在 VM 眼中，每個區段的寫法都一樣：**`push` 或 `pop`，加區段名和編號**。",
           "分成 8 個，是因為高階語言的變數本來就有不同種類和壽命。"],
     example=["`temp` 固定 8 格（0–7），`pointer` 固定 2 格（0–1）",
              "這 8 排在 RAM 的哪裡，是下一章的主題"])

# ---------- 11 總覽 ----------
card("11-roadmap", type="flow", stage="總覽", title="程式怎麼走到硬體？", highlight="走到硬體",
     subtitle="以 c = s1 + y 為例，標出每一段由哪個專案完成",
     steps=[
         {"icon": "✍️", "action": "高階程式", "result": "`c = s1 + y`", "color": "white", "note": "p9 寫 Jack"},
         {"icon": "🧾", "action": "編譯器", "result": "名字換成區段", "color": "mint", "note": "p10、p11"},
         {"icon": "🍽️", "action": "VM 指令", "result": "4 條堆疊操作", "color": "blue"},
         {"icon": "🗣️", "action": "VM 翻譯器", "result": "展開每條指令", "color": "yellow", "note": "p7、p8"},
         {"icon": "📜", "action": "組合語言", "result": "操作 SP 和 RAM", "color": "purple"},
         {"icon": "🔤", "action": "組譯器", "result": "換成 0 和 1", "color": "white", "note": "p6 已完成"},
         {"icon": "💻", "action": "Hack 電腦", "result": "c 變成 42", "color": "white", "note": "p1–p5 已完成"}],
     body=["**p7 做第 4 步的前半**：push/pop 和 9 個算術邏輯指令。p8 補上分支與函式。",
           "p12 的作業系統提供畫面輸出、記憶體配置等服務，不在這條線上。"],
     example=["做 p7 時還沒有編譯器，所以官方直接給你 `.vm` 檔"])
