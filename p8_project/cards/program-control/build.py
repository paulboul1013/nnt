#!/usr/bin/env python3
"""產生「程式控制」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440


def T(x, y, s, cls="", size=26, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}">{escape(str(s))}</text>'


def R(x, y, w, h, fill="white", rx=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill}"/>'


def box(x, y, w, h, s, fill="white", cls="mono", size=26, rx=10):
    return R(x, y, w, h, fill, rx) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def path(d, cls=""):
    return f'<path d="{d}" class="line {cls}" marker-end="url(#arrow)"/>'


def ram(x, y, rows, w=96, h=44):
    """一段 RAM：rows = [(位址, 值, 顏色)]，位址往下遞增；位址寫在左邊。"""
    p = []
    for i, (ad, v, c) in enumerate(rows):
        yy = y + i * h
        p += [box(x, yy, w, h, v, c, "mono b" if c != "white" else "mono", rx=0),
              T(x - 10, yy + h / 2 + 9, ad, "mono muted", 26, "end")]
    return p


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "VM 程式控制", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# 全系列固定配色：藍 = 呼叫者的值、杏 = 引數、紫 = 交接單（frame）、薄荷 = local、黃 = 重點或回傳值
# 全系列沿用同一個例子：Foo.bar 計算 3 + 8 * 5，呼叫 Foo.mult 2。
# 位址以 bootstrap → Sys.init → Foo.bar 的呼叫順序推算，並用 VM 模擬程式跑過。

# ---------- 01 goto ----------
p = [T(20, 34, "VM 程式", "b"), T(404, 34, "執行順序", "b")]
for i, (s, c) in enumerate([("label LOOP", "yellow"), ("累加到 local 0", "white"), ("local 1 加 1", "white"), ("goto LOOP", "purple"), ("push local 0", "white")]):
    p.append(box(70, 56 + i * 68, 230, 44, s, c, "mono b" if c != "white" else ""))
for i in range(3):
    p.append(arrow(185, 100 + i * 68, 185, 122 + i * 68, "thin"))
p += [path("M 70 282 H 30 V 78 H 66"), T(404, 92, "1 路牌，只標位置"), T(404, 160, "2 做事"), T(404, 228, "3 做事"),
      T(404, 296, "4 跳回路牌", "b"), T(404, 364, "永遠走不到", "muted"), T(20, 428, "沒有離開的條件，就會一直繞圈", "muted")]
svg("01", p)
card("01-goto", stage="直覺", title="分支：label 和 goto", highlight="分支", subtitle="像在路邊插一塊路牌，走到別處再折回來",
     life={"emoji": "🪧🚶", "lines": ["路邊插牌「LOOP」", "走到岔路看到指示", "折回牌子再走一次"],
           "lookup": {"title": "路牌本身", "rows": ["只標位置", "不做任何事"]}},
     tech="01.svg",
     body=["**`label`** 替程式裡的一個位置取名字，**`goto`** 直接跳到那裡繼續執行。",
           "p7 的程式只能從頭走到尾；有了跳躍，才做得出迴圈和 if。"],
     example=["`label LOOP` 翻成 Hack 的 `(LOOP)`，本身不佔任何一條指令",
              "`goto LOOP` 翻成 `@LOOP` 和 `0;JMP` 兩行（投影片 p10）"])

# ---------- 02 if-goto ----------
def ifg(name, v, sp2, res, c):
    svg(name, [T(8, 32, "堆疊頂端", "b"), box(8, 48, 120, 50, v, "yellow", "mono b"), arrow(134, 73, 166, 73),
               box(174, 48, 110, 50, "pop", "purple", "mono b"), arrow(290, 73, 322, 73), T(336, 82, res, "b"),
               T(8, 144, f"SP：259 → 258，{sp2}", "muted")], 482, 154)
ifg("02a", "-1", "值已經拿走", "跳到 END", "mint")
ifg("02b", "0", "值一樣拿走", "往下一行走", "apricot")
card("02-if-goto", type="compare", stage="機制", title="if-goto：先拿走，再決定", highlight="if-goto",
     subtitle="同一條 if-goto END，頂端的值不同，去向就不同",
     life={"items": [{"emoji": "🟢", "name": "票有效", "color": "mint", "line": "收票，走快速門"},
                     {"emoji": "🔴", "name": "票無效", "color": "apricot", "line": "收票，走原路"}]},
     rows=[{"name": "不是 0", "color": "mint", "tech": "02a.svg"}, {"name": "是 0", "color": "apricot", "tech": "02b.svg"}],
     body=["**`if-goto`** 一定先彈出頂端的值：不是 0 就跳，是 0 就繼續往下。",
           "所以比較指令要寫在它前面，由 `gt`、`lt`、`eq` 先留下 −1 或 0。"],
     example=["`push local 1`、`push argument 1`、`gt`、`if-goto END`",
              "意思是：如果 local 1 > argument 1，就跳到 END 離開迴圈"])

# ---------- 03 標籤命名 ----------
p = [T(8, 34, "VM 指令", "b"), T(318, 34, "翻成的 Hack 標籤", "b")]
for y, f, c in [(54, "Foo.bar", "blue"), (236, "Foo.mult", "mint")]:
    p += [R(8, y, 234, 150, c), T(125, y + 36, f, "mono b", 26, "middle"), box(24, y + 58, 202, 62, "label LOOP", "white", "mono b"),
          arrow(246, y + 89, 306, y + 89), box(314, y + 58, 306, 62, f"({f}$LOOP)", "yellow", "mono b")]
p.append(T(8, 424, "VM 裡同名沒關係，到了 .asm 必須各自不同", "muted"))
svg("03", p)
card("03-label-scope", stage="細節", title="標籤要加上函式名", highlight="函式名", subtitle="像兩棟大樓都有 3 樓，寄信時要連大樓名一起寫",
     life={"emoji": "🏢🏢", "lines": ["兩棟樓都有 3 樓", "只寫「3 樓」會送錯", "補上大樓名就清楚"],
           "lookup": {"title": "完整地址", "rows": ["bar 棟 3 樓", "mult 棟 3 樓"]}},
     tech="03.svg",
     body=["每個函式都能有自己的 LOOP，但所有函式最後都翻進**同一個 .asm 檔**。",
           "所以標籤要寫成 **`函式名$標籤`**，`goto` 和 `if-goto` 也用同一個全名。"],
     example=["在 `Foo.mult` 裡的 `goto LOOP` 翻成 `@Foo.mult$LOOP`、`0;JMP`",
              "翻譯器要記住「現在在哪個函式」，讀到 `function` 時更新"])

# ---------- 04 函式呼叫的抽象 ----------
def stk(x, rows, w=96, h=50, by=330):
    """由下往上疊的堆疊（抽象視角），rows 由底到頂。"""
    return [box(x, by - (i + 1) * h, w, h, v, c, "mono b", rx=0) for i, (v, c) in enumerate(rows)]
p = [T(88, 40, "呼叫前", "b", a="middle"), T(540, 40, "返回後", "b", a="middle")]
p += stk(40, [("3", "blue"), ("8", "apricot"), ("5", "apricot")]) + stk(492, [("3", "blue"), ("40", "yellow")])
p += [arrow(146, 250, 196, 250), box(206, 196, 220, 108, "", "mint"), T(316, 240, "Foo.mult", "mono b", 26, "middle"), T(316, 282, "算 8 × 5", "", 26, "middle"),
      arrow(434, 250, 484, 250), T(316, 178, "call Foo.mult 2", "mono b", 26, "middle"),
      T(88, 372, "8 和 5 是引數", "", 26, "middle"), T(540, 372, "引數換成 40", "", 26, "middle"), T(20, 424, "3 從頭到尾都沒被動到", "muted")]
svg("04", p)
card("04-function-call", stage="直覺", title="函式呼叫：引數換成答案", highlight="引數換成答案", subtitle="像把兩張紙交給幫手，拿回一張寫好答案的紙",
     life={"emoji": "🧑‍💼🧑‍🔧", "lines": ["你：「幫我乘 8 和 5」", "幫手拿走兩張紙", "放回一張：40"],
           "lookup": {"title": "角色", "rows": ["你 = caller", "幫手 = callee"]}},
     tech="04.svg",
     body=["**`call 函式名 nArgs`** 呼叫函式；nArgs 說明堆疊頂端有幾個值是**引數**。",
           "對呼叫者來說，`call Foo.mult 2` 就像 `add`：吃掉兩個值，留下一個結果。"],
     example=["計算 3 + 8 * 5：`push` 3、8、5，`call Foo.mult 2`，再 `add`",
              "堆疊變化：3 8 5 → 3 40 → 43"])

# ---------- 05 call 存 frame ----------
p = [T(196, 32, "呼叫後的堆疊", "b", a="middle")]
p += ram(130, 46, [("270", "3", "blue"), ("271", "8", "apricot"), ("272", "5", "apricot"), ("273", "ret.1", "purple"), ("274", "266", "purple"),
                  ("275", "261", "purple"), ("276", "0", "purple"), ("277", "0", "purple"), ("278", "", "white")], 130, 40)
for i, s in enumerate(["Foo.bar 自己的值", "引數 0", "引數 1", "返回位址", "舊的 LCL", "舊的 ARG", "舊的 THIS", "舊的 THAT"]):
    p.append(T(280, 46 + i * 40 + 29, s))
p += [f'<path d="M 440 170 H 456 V 362 H 440" class="line"/>', T(472, 258, "交接單", "b"), T(472, 292, "共 5 格"),
      arrow(330, 386, 268, 386), T(342, 395, "SP = 278", "b"), T(20, 432, "ret.1 是 Foo.bar$ret.1 的簡寫", "muted sm", 24)]
svg("05", p)
card("05-frame", stage="機制", title="call 先留一張交接單", highlight="交接單", subtitle="像讓出座位前，先記下你做到哪、東西放在哪",
     life={"emoji": "📋🪑", "lines": ["幫手要用你的桌子", "先寫下做到第幾步", "還有四樣東西的位置"],
           "lookup": {"title": "交接單五欄", "rows": ["回來從哪繼續", "四個指標的舊值"]}},
     tech="05.svg",
     body=["這 5 格叫 **frame**：一個返回位址，加上 LCL、ARG、THIS、THAT 的舊值。",
           "RAM 裡只有一組指標，幫手會改用；先存好，回來才能還原。"],
     example=["呼叫前 SP = 273；推入 5 格之後 SP = 278",
              "順序固定：返回位址、LCL、ARG、THIS、THAT（投影片 p55）"])

# ---------- 06 ARG / LCL ----------
p = []
cells = [("3", "blue"), ("8", "apricot"), ("5", "apricot"), ("ret", "purple"), ("266", "purple"), ("261", "purple"), ("0", "purple"), ("0", "purple"), ("", "white")]
x0, w = 8, 68
for i, (v, c) in enumerate(cells):
    p += [box(x0 + i * w, 170, w, 56, v, c, "mono b", 26, 0), T(x0 + i * w + w / 2, 254, 270 + i, "mono muted sm", 24, "middle")]
def brk(i, j, s):
    a, b = x0 + i * w + 4, x0 + j * w - 4
    return f'<path d="M {a} 160 V 144 H {b} V 160" class="line thin"/>' + T((a + b) / 2, 130, s, "b", 26, "middle")
p += [brk(1, 3, "引數 2 格"), brk(3, 8, "交接單 5 格"), T(586, 130, "空位", "b", 26, "middle"),
      arrow(x0 + 1.5 * w, 320, x0 + 1.5 * w, 268), T(x0 + 1.5 * w, 350, "新 ARG", "b", 26, "middle"),
      arrow(x0 + 8.5 * w, 320, x0 + 8.5 * w, 268), T(618, 350, "SP = 新 LCL", "b", 26, "end"),
      box(8, 20, 612, 60, "ARG = SP - 5 - nArgs", "yellow", "mono b", 28), T(314, 412, "278 − 5 − 2 = 271", "b", 30, "middle")]
svg("06", p)
card("06-arg-lcl", stage="細節", title="ARG 為什麼要減 5？", highlight="減 5", subtitle="像從桌尾往回數：先跨過交接單，再跨過你交出的紙",
     life={"emoji": "👈📏", "lines": ["站在第一個空位", "往回跨 5 格交接單", "再跨 2 張引數"],
           "lookup": {"title": "停下來的地方", "rows": ["就是第 0 個引數"]}},
     tech="06.svg",
     body=["交接單壓在引數上面，所以要**往回退 5 格，再退 nArgs 格**，才到引數 0。",
           "**LCL 就設成現在的 SP**，因為幫手的 local 從下一個空位開始放。"],
     example=["幫手讀 `argument 0` → `RAM[271+0]` = 8，`argument 1` → 5",
              "沒有引數時（nArgs = 0），ARG 會剛好指到返回位址那一格"])

# ---------- 07 function ----------
def col(x, title, rows):
    return [T(x + 48, 34, title, "b", a="middle")] + ram(x, 52, rows, 96, 46)
p = col(72, "進入時", [("276", "0", "purple"), ("277", "0", "purple"), ("278", "", "white"), ("279", "", "white"), ("280", "", "white")])
p += col(424, "清零後", [("276", "0", "purple"), ("277", "0", "purple"), ("278", "0", "mint"), ("279", "0", "mint"), ("280", "", "white")])
p += [arrow(212, 167, 176, 167), T(226, 176, "SP、LCL", "b"), arrow(556, 167, 528, 167), T(566, 176, "LCL", "b"), arrow(556, 259, 528, 259), T(566, 268, "SP", "b"),
      T(218, 216, "推入", ""), T(218, 250, "兩個 0", "b"),
      box(20, 316, 250, 52, "Foo.mult 2", "yellow", "mono b"), T(288, 351, "2 = 有兩個 local 變數"),
      T(20, 414, "278 是 local 0，279 是 local 1；工作區從 280 開始", "muted")]
svg("07", p)
card("07-function", stage="機制", title="function：替 local 清出位置", highlight="清出位置", subtitle="像幫手坐下來，先擺兩張寫著 0 的空白計算紙",
     life={"emoji": "🧑‍🔧📄", "lines": ["幫手走到位子上", "擺好兩張計算紙", "每張先寫 0"],
           "lookup": {"title": "為什麼寫 0", "rows": ["桌上可能留著", "別人的舊數字"]}},
     tech="07.svg",
     body=["**`function 函式名 nVars`** 做兩件事：立一個入口標籤，再推入 nVars 個 0。",
           "推入後 SP 自然往前移，local 區就留在堆疊裡，不會被計算蓋掉。"],
     example=["`call Foo.mult 2` 的 2 是引數個數，`function` 後面的 2 是 local 個數",
              "兩個數字各管各的：`Main.fibonacci` 有 1 個引數、0 個 local"])

# ---------- 08 return ----------
p = [T(128, 32, "return 前", "b", a="middle"), T(552, 32, "return 後", "b", a="middle")]
p += ram(80, 46, [("270", "3", "blue"), ("271", "8", "apricot"), ("272", "5", "apricot"), ("273", "5 格", "purple"), ("278", "40", "mint"), ("279", "6", "mint"), ("280", "40", "yellow")], 96, 44)
p += ram(526, 46, [("270", "3", "blue"), ("271", "40", "yellow"), ("272", "", "white")], 96, 44)
p += [path("M 180 332 H 206 V 112 H 462", "")]
for y, a, b in [(150, "1 答案放到 ARG", "RAM[271] ← 40"), (236, "2 SP = ARG + 1", "SP = 272"), (322, "3 還原四個指標", "再跳回 ret.1")]:
    p += [box(222, y, 230, 44, a, "purple", "b", 26), T(337, y + 74, b, "", 26, "middle")]
p += [T(480, 236, "LCL → 266"), T(480, 272, "ARG → 261"), T(20, 428, "272 以後的舊值還留在 RAM，但已不算堆疊內容", "muted")]
svg("08", p)
card("08-return", stage="機制", title="return：放答案、收桌子", highlight="return", subtitle="像幫手把答案放在你交出第一張紙的位置，再照交接單復原",
     life={"emoji": "🧹✅", "lines": ["答案蓋在第一張紙上", "其他紙全部不要了", "照交接單復原桌面"],
           "lookup": {"title": "你看到的", "rows": ["兩張紙變成", {"text": "一張 40", "highlight": True}]}},
     tech="08.svg",
     body=["**`return`** 把頂端的值搬到 ARG 指的格子，SP 移到它後面，等於**一次丟掉**整段。",
           "接著從交接單取回四個舊指標，最後跳到返回位址。"],
     example=["交接單從 LCL 往回找：−1 THAT、−2 THIS、−3 ARG、−4 LCL、−5 返回位址",
              "這裡 LCL = 278，所以返回位址在 `RAM[273]`"])

# ---------- 09 陷阱：nArgs = 0 ----------
def trap(name, s, c1, txt, ok):
    q = []
    for i, (t, c) in enumerate(s):
        q += [box(4, 4 + i * 70, 296, 44, t, c, "b", 26)]
    q += [arrow(150, 50, 150, 72, "thin"), T(318, 35, txt[0], "", 26), T(318, 105, txt[1], "b", 26),
          T(4, 158, txt[2], "muted")]
    svg(name, q, 482, 170)
trap("09a", [("先寫答案到 *ARG", "apricot"), ("再讀返回位址", "white")], "", ["蓋掉 ret", "讀到 43", "接著跳到 ROM[43]，程式亂跑"], False)
trap("09b", [("先抄返回位址到 R14", "mint"), ("再寫答案到 *ARG", "white")], "", ["抄好了", "蓋掉沒差", "最後照 R14 跳，回到正確的地方"], True)
card("09-retaddr-trap", type="compare", stage="陷阱", title="返回位址要先抄下來", highlight="先抄下來", subtitle="沒有引數時，答案會剛好蓋在返回位址上",
     life={"items": [{"emoji": "😵", "name": "先蓋答案", "color": "apricot", "line": "回家地址不見了"},
                     {"emoji": "📝", "name": "先抄地址", "color": "mint", "line": "抄在手上再蓋"}]},
     rows=[{"name": "錯的", "color": "apricot", "tech": "09a.svg"}, {"name": "對的", "color": "mint", "tech": "09b.svg"}],
     body=["nArgs = 0 時，ARG = SP − 5，**指的正是存返回位址的那一格**。",
           "所以 return 要先把返回位址存進暫存（例如 R14），再寫回傳值。"],
     example=["`call Foo.bar 0` 回傳 43：ARG = 261，`RAM[261]` 原本放返回位址",
              "FibonacciElement 抓不到這個錯，NestedCall 和 StaticsTest 才會（實測）"])

# ---------- 10 遞迴 ----------
p = [T(20, 34, "最深的時候，堆疊裡有 5 層", "b")]
tb = [("Sys.init", "256–260", "blue", "—"), ("fibonacci", "262–266", "apricot", "4"), ("fibonacci", "269–273", "mint", "3"),
      ("fibonacci", "276–280", "purple", "2"), ("fibonacci", "283–287", "yellow", "1")]
p += [T(150, 78, "哪一次呼叫", "b", a="middle"), T(346, 78, "n", "b", a="middle"), T(500, 78, "交接單位址", "b", a="middle")]
for i, (n, a, c, v) in enumerate(tb):
    y = 94 + i * 58
    p += [box(30, y, 240, 48, n, c, "mono b"), T(346, y + 33, v, "mono b", 26, "middle"), T(500, y + 33, a, "mono", 26, "middle")]
p += [arrow(606, 100, 606, 376), T(20, 424, "往下越疊越深；n = 1 直接回傳，再一層一層收回", "muted")]
svg("10", p)
card("10-recursion", stage="細節", title="遞迴：每次呼叫各有一份", highlight="遞迴", subtitle="像幫手又找幫手，每個人都留下自己的交接單",
     life={"emoji": "🪆📋", "lines": ["幫手再找幫手幫忙", "交接單一張疊一張", "後來的人先收工"],
           "lookup": {"title": "收工順序", "rows": ["最後來的最先走", "所以用堆疊剛好"]}},
     tech="10.svg",
     body=["**遞迴**是函式呼叫自己。每次呼叫都有自己的引數和交接單，n 不會互相蓋掉。",
           "翻譯器不用特別處理，照同一套 call／return 做就對了。"],
     example=["FibonacciElement 算第 4 項：`Main.fibonacci` 共被呼叫 9 次",
              "結束時 `RAM[261]` = 3、SP = 262，和官方比對檔一致"])

# ---------- 11 bootstrap ----------
p = [T(20, 34, "SP = 256，再 call Sys.init 0", "b")]
p += ram(84, 52, [("256", "ret", "purple"), ("257", "LCL", "purple"), ("258", "ARG", "purple"), ("259", "THIS", "purple"), ("260", "THAT", "purple"), ("261", "", "white")], 104, 46)
p += [arrow(232, 305, 194, 305), T(242, 314, "SP = 261", "b")]
for y, a, c, b in [(58, "電腦開機", "white", "從 ROM[0] 開始"), (140, "bootstrap", "yellow", "設 SP、呼叫"), (222, "Sys.init", "mint", "負責叫主程式"), (304, "你的程式", "blue", "開始做事")]:
    p += [box(400, y, 200, 46, a, c, "b" if c in ("white", "blue") else "mono b")]
    if y < 300: p.append(arrow(500, y + 48, 500, y + 78))
p += [T(490, 384, "啟動順序", "muted", 26, "middle"), T(20, 384, "這 5 格沒人會來領", "muted"), T(20, 424, "但格式要和其他呼叫一樣，位址才對得上", "muted")]
svg("11", p)
card("11-bootstrap", stage="機制", title="bootstrap：開機的第一段", highlight="bootstrap", subtitle="像開店前先把桌子擺好，再請第一位同事上工",
     life={"emoji": "🔌🏪", "lines": ["開燈、擺好桌子", "決定紙從哪裡疊起", "請店長開始工作"],
           "lookup": {"title": "店長", "rows": ["就是 Sys.init"]}},
     tech="11.svg",
     body=["**bootstrap** 是 .asm 最前面的啟動碼：設 SP = 256，再呼叫 Sys.init。",
           "要用**完整的 call**，不能只跳過去；否則 SP 會停在 256，少了 5 格。"],
     example=["翻一個資料夾（多個 .vm）→ 要寫 bootstrap",
              "翻單一 .vm 檔 → 不寫，由測試腳本代為設定"])

# ---------- 12 多檔案與 static ----------
p = [T(98, 34, "輸入：資料夾", "b", a="middle"), T(326, 34, "翻成的符號", "b", a="middle"), T(552, 34, "RAM", "b", a="middle")]
for y, f, c, r in [(56, "Class1.vm", "mint", [("Class1.0", "16", "6"), ("Class1.1", "17", "8")]), (204, "Class2.vm", "apricot", [("Class2.0", "18", "23"), ("Class2.1", "19", "15")])]:
    p += [R(8, y, 180, 120, c), T(98, y + 44, f, "mono b", 26, "middle"), T(98, y + 90, "static 0、1", "", 26, "middle")]
    for j, (s, a, v) in enumerate(r):
        yy = y + 6 + j * 58
        p += [arrow(194, yy + 24, 238, yy + 24, "thin"), box(246, yy, 160, 48, s, c, "mono b"), arrow(412, yy + 24, 456, yy + 24, "thin"),
              T(500, yy + 33, a, "mono muted", 26, "end"), box(512, yy, 80, 48, v, "yellow", "mono b", rx=0)]
p += [box(8, 346, 180, 48, "Sys.vm", "white", "mono b"), T(206, 379, "三個檔案合成一個 StaticsTest.asm"), T(8, 430, "右欄是官方測試結束時的值", "muted")]
svg("12", p)
card("12-multi-file", stage="細節", title="多個檔案，合成一個 .asm", highlight="合成一個", subtitle="像兩個部門都有「0 號櫃」，標籤要連部門名一起寫",
     life={"emoji": "📁📄", "lines": ["每個部門自帶櫃子", "搬進同一間倉庫", "標籤補上部門名"],
           "lookup": {"title": "櫃子標籤", "rows": ["Class1 的 0 號", "Class2 的 0 號"]}},
     tech="12.svg",
     body=["**static** 變數由同一個 .vm 檔裡的函式共用，不同檔案之間互不相干。",
           "符號要用**目前這個 .vm 檔**的名字，不能用資料夾或輸出檔的名字。"],
     example=["若都寫成 `StaticsTest.0`，Class2 的 23 會蓋掉 Class1 的 6",
              "正確結果：6 − 8 = −2，23 − 15 = 8（官方比對檔的兩個值）"])

# ---------- 13 測試順序 ----------
card("13-test-order", type="flow", stage="實戰", title="六支測試，照這個順序過", highlight="這個順序", subtitle="每一支只多考一件事，壞了就知道往哪裡找",
     flow_label="測試",
     steps=[{"icon": "🔁", "action": "迴圈", "result": "BasicLoop", "color": "blue"},
            {"icon": "🐇", "action": "goto 與陣列", "result": "FibonacciSeries", "color": "blue"},
            {"icon": "📦", "action": "進出函式", "result": "SimpleFunction", "color": "mint"},
            {"icon": "🪆", "action": "巢狀呼叫", "result": "NestedCall（選做）", "color": "mint"},
            {"icon": "🚀", "action": "遞迴、多檔案", "result": "FibonacciElement", "color": "apricot"},
            {"icon": "🏷️", "action": "各檔 static", "result": "StaticsTest", "color": "apricot"}],
     body=["前三支是單一檔案，**不寫 bootstrap**；最後兩支是資料夾，**一定要寫**。",
           "NestedCall 是選做，但它有**零引數的呼叫**，能抓到別支漏掉的錯。"],
     example=["FibonacciElement 通過：SP = 262，`RAM[261]` = 3",
              "StaticsTest 通過：SP = 263，`RAM[261]` = −2，`RAM[262]` = 8"])

# ---------- 14 總覽 ----------
card("14-overview", type="flow", stage="總覽", title="一次函式呼叫怎麼走完？", highlight="怎麼走完", subtitle="Foo.bar 計算 3 + 8 * 5，呼叫 Foo.mult 2",
     steps=[{"icon": "📄", "action": "推入引數", "result": "8 和 5", "color": "apricot"},
            {"icon": "📋", "action": "寫交接單", "result": "273–277 五格", "color": "purple"},
            {"icon": "📏", "action": "移指標", "result": "ARG、LCL", "color": "white"},
            {"icon": "🚪", "action": "跳進函式", "result": "goto Foo.mult", "color": "white"},
            {"icon": "🧮", "action": "清零、計算", "result": "頂端得到 40", "color": "mint"},
            {"icon": "✅", "action": "放答案", "result": "RAM[271] = 40", "color": "yellow"},
            {"icon": "🧹", "action": "收桌子", "result": "四個指標還原", "color": "purple"},
            {"icon": "🏠", "action": "跳回來", "result": "接著做 add", "color": "blue"}],
     body=["1 由呼叫者推入；2–4 是 **call**，5 是 **function** 和計算，6–8 是 **return**。",
           "三條 VM 指令合作，讓呼叫者覺得只是「兩個值換成一個值」。"],
     example=["開始：堆疊是 3、8、5，SP = 273；結束：3、40，SP = 272",
              "LCL 和 ARG 也回到呼叫前的 266 和 261"])
