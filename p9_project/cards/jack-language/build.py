#!/usr/bin/env python3
"""產生「Jack 語言」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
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


def line(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}"/>'


def path(d, cls=""):
    return f'<path d="{d}" class="line {cls}" marker-end="url(#arrow)"/>'


def ram(x, y, rows, w=96, h=44):
    """一段 RAM：rows = [(位址, 值, 顏色)]，位址寫在左邊。"""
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
    d = {"type": "concept", "section": "Jack 語言", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# 固定配色：藍 = 物件 (1,2) 與變數裡的地址、杏 = 第二個物件、薄荷 = 結果或 OS、紫 = 程式碼、黃 = 重點
# 01–08 沿用投影片的 Point，09–10 沿用官方 List (2,3,5)，13–14 沿用官方 Square。
# 位址是官方編譯器 + tools/OS 的 .vm，在桌面版 VM 模擬器實測；換一套 OS 位址可能不同。

# ---------- 01 旅程 ----------
p = [box(8, 20, 180, 60, "Main.jack", "purple", "mono b"), T(98, 116, "你寫的", "muted", a="middle"),
     arrow(194, 50, 238, 50), box(246, 20, 136, 60, "編譯器", "yellow", "b"), T(314, 116, "先用官方的", "muted", a="middle"),
     arrow(388, 50, 432, 50), box(440, 20, 180, 60, "Main.vm", "blue", "mono b"), T(530, 116, "一個類別一個", "muted", a="middle"),
     arrow(530, 132, 530, 182), box(400, 190, 220, 60, "VM 模擬器", "mint", "b"),
     arrow(394, 220, 342, 220), box(104, 166, 230, 108, "", "white"),
     T(219, 212, "Hello world!", "mono b", 26, "middle"), T(219, 254, "畫面", "muted", a="middle"),
     line(8, 304, 620, 304, "thin dash"),
     T(8, 346, "接下來", "b"), T(110, 346, "p10、p11 自己寫這個編譯器"), T(110, 388, "p12 用 Jack 自己寫作業系統"),
     T(8, 430, "所以 p9 是先當使用者，之後才當作者", "muted")]
svg("01", p)
card("01-jack", stage="直覺", title="Jack：給人讀的程式語言", highlight="Jack", subtitle="像寫一張食譜，再交給翻譯換成廚房的操作單",
     life={"emoji": "📝👩‍🍳", "lines": ["你寫：「煮三碗麵」", "翻譯拆成小動作", "廚房照單一步步做"],
           "lookup": {"title": "寫食譜的人", "rows": ["不用管鍋子在哪"]}},
     tech="01.svg",
     body=["**Jack** 是長得像 Java 的簡單語言，編譯器把它翻成 p7、p8 的 VM 指令。",
           "p9 要用它寫一個小遊戲，先熟悉語言，之後才寫得出它的編譯器。"],
     example=["`do Output.printString(\"Hello world!\");` 一行就能印字",
              "整個程式從 `Main` 類別的 `main` 函式開始執行"])

# ---------- 02 類別與物件 ----------
p = [T(120, 32, "類別 Point", "b", a="middle"), R(8, 48, 224, 214, "purple"),
     T(26, 90, "x、y", "mono b"), T(170, 90, "資料", "muted"), T(26, 138, "new", "mono b"), T(26, 180, "plus", "mono b"), T(26, 222, "distance", "mono b"),
     T(170, 180, "動作", "muted"),
     T(120, 298, "只寫一次", "muted", a="middle"),
     T(490, 32, "物件", "b", a="middle")]
for i, (n, a, b, c) in enumerate([("p1", 1, 2, "blue"), ("p2", 3, 4, "apricot"), ("p3", 4, 6, "mint")]):
    y = 52 + i * 90
    p += [arrow(240, 155, 336, y + 32, "thin"), T(350, y + 41, n, "mono b"), box(400, y, 100, 60, f"x={a}", c, "mono b", rx=0), box(500, y, 100, 60, f"y={b}", c, "mono b", rx=0)]
p += [T(490, 346, "各有自己的 x 和 y", "muted", a="middle"),
      box(8, 336, 224, 48, "pointCount=3", "yellow", "mono b", 26), T(8, 424, "這是 static：全班共用一個，不跟著物件跑", "muted")]
svg("02", p)
card("02-class-object", stage="直覺", title="類別與物件", highlight=["類別", "物件"], subtitle="像一個雞蛋糕模具，壓出很多顆雞蛋糕",
     life={"emoji": "🧇🐻", "lines": ["模具只有一個", "壓出三顆雞蛋糕", "每顆夾的餡不同"],
           "lookup": {"title": "牆上的計數牌", "rows": ["已經做了 3 顆"]}},
     tech="02.svg",
     body=["**類別**寫明「有哪些資料、會做哪些事」；**物件**是照著做出來的實體。",
           "寫遊戲時，球、球拍各是一個類別；要十顆球，就建立十個物件。"],
     example=["`let p1 = Point.new(1, 2);` 做出第一個點",
              "`let p3 = p1.plus(p2);` 會再做一個新的點 (4, 6)"])

# ---------- 03 變數裝地址 ----------
p = [T(98, 32, "變數", "b", a="middle"), T(480, 32, "heap（物件住的地方）", "b", a="middle"),
     T(8, 100, "p1", "mono b"), box(50, 68, 110, 50, "4872", "blue", "mono b", rx=0),
     T(8, 250, "p2", "mono b"), box(50, 218, 110, 50, "4876", "apricot", "mono b", rx=0)]
p += ram(420, 70, [("4872", "1", "blue"), ("4873", "2", "blue")], h=50)
p += ram(420, 220, [("4876", "3", "apricot"), ("4877", "4", "apricot")], h=50)
p += [arrow(166, 93, 338, 93), arrow(166, 243, 338, 243)]
for y, s in [(104, "p1 的 x"), (154, "p1 的 y"), (254, "p2 的 x"), (304, "p2 的 y")]:
    p.append(T(530, y, s))
p += [T(8, 370, "let p1 = p2;", "mono b"), T(210, 370, "只抄地址：p1 也變成 4876"), T(8, 414, "之後兩個名字指著同一個物件，沒有多一份", "muted")]
svg("03", p)
card("03-reference", stage="機制", title="變數裡裝的是地址", highlight="地址", subtitle="像手上拿的是置物櫃號碼牌，東西在櫃子裡",
     life={"emoji": "🎫🗄️", "lines": ["手上：4872 號牌", "東西放在櫃子裡", "影印號碼牌，", "櫃子還是同一個"],
           "lookup": {"title": "號碼牌", "rows": ["不等於裡面的東西"]}},
     tech="03.svg",
     body=["`var Point p1;` 只準備一格，用來放物件的**起始位址**。",
           "真正的 x、y 在 heap 裡連續兩格，所以物件再大，變數也只佔一格。"],
     example=["實測：`p1` = 4872，`RAM[4872]` = 1，`RAM[4873]` = 2",
              "執行 `let p1 = p2;` 之後，`p1.getx()` 得到 3"])

# ---------- 04 new ----------
p = [box(8, 14, 330, 50, "Point.new(1, 2)", "purple", "mono b")]
for i, (s, d, c) in enumerate([("1 跟 OS 要 2 格", "Memory.alloc(2)", "mint"), ("2 記住起點", "this = 4872", "yellow"),
                               ("3 填入資料", "x = 1，y = 2", "blue"), ("4 交出地址", "return this", "yellow")]):
    y = 88 + i * 84
    p += [R(8, y, 330, 74, c), T(22, y + 32, s, "b"), T(50, y + 64, d, "mono" if i != 2 else "", 26)]
p += [T(520, 40, "heap", "b", a="middle")]
p += ram(470, 100, [("4872", "1", "blue"), ("4873", "2", "blue"), ("4874", "", "white")], h=56)
p += [path("M 344 292 H 364 V 128 H 386", "thin"), box(470, 344, 96, 56, "4872", "blue", "mono b", rx=0), T(460, 381, "p1", "mono b", a="end"),
      arrow(344, 377, 414, 377), T(518, 432, "收到地址", "muted", a="middle")]
svg("04", p)
card("04-new", stage="機制", title="new 背後做了四件事", highlight="四件事", subtitle="像租置物櫃：找空櫃、放東西、把號碼牌給你",
     life={"emoji": "🗄️🎫", "lines": ["櫃台找到兩格空櫃", "把東西放進去", "號碼牌交給你"],
           "lookup": {"title": "你只說一句", "rows": ["「寄放 1 和 2」"]}},
     tech="04.svg",
     body=["**constructor** 是專門建立物件的子程式，照慣例叫 `new`。",
           "1 和 2 由編譯器自動加上，你只要寫 3，最後一定要 `return this;`。"],
     example=["編譯結果：`push constant 2`、`call Memory.alloc 1`…",
              "2 是因為 Point 有兩個 field；接著 `pop pointer 0` 設定 this"])

# ---------- 05 點的前面 ----------
p = [T(130, 32, "你寫的呼叫", "b", a="middle"), T(470, 32, "看點的前面", "b", a="middle")]
for i, (code, who, what, c) in enumerate([("Point.new(1,2)", "類別名", "new 或 function", "purple"),
                                          ("p1.distance(p3)", "物件變數", "method，this = p1", "blue"),
                                          ("draw()", "沒有點", "method，對象是自己", "mint")]):
    y = 56 + i * 104
    p += [box(8, y + 12, 260, 56, code, c, "mono b"), arrow(274, y + 40, 312, y + 40), R(320, y, 300, 84, "white"),
          T(336, y + 34, who, "b"), T(336, y + 70, what)]
p += [T(8, 392, "p1.distance(p3)", "mono"), T(260, 392, "實際上傳了 2 個引數：p1、p3"), T(8, 430, "點前面的物件，被偷偷當成第 0 個引數", "muted")]
svg("05", p)
card("05-subroutines", stage="機制", title="三種子程式，看點的前面", highlight="點的前面", subtitle="像打電話：打給總機，還是打給某一位同事？",
     life={"emoji": "☎️🏢", "lines": ["打總機：問公司的事", "打分機：找某個人", "自言自語：找自己"],
           "lookup": {"title": "先看找誰", "rows": ["再看要做什麼"]}},
     tech="05.svg",
     body=["**constructor** 建立物件，**method** 對某個物件做事，**function** 不需要物件。",
           "所以 function 裡沒有 this，也碰不到 field；`main` 就是一個 function。"],
     example=["`p1.distance(p3)`：點 (1,2) 到 (4,6)，實測得到 5",
              "同類別的 function 也要寫全名，例如 `Fraction.gcd(4, 6)`"])

# ---------- 06 四種變數 ----------
PW, PH = 437, 142
svg("06a", [box(103, 8, 230, 48, "pointCount=3", "yellow", "mono b")] + [x for i in range(3) for x in (box(24 + i * 146, 88, 96, 48, f"p{i+1}", "blue", "mono b"), line(218, 58, 72 + i * 146, 86, "thin"))], PW, PH)
svg("06b", [x for i, (a, b) in enumerate([(1, 2), (3, 4), (4, 6)]) for x in (T(72 + i * 146, 34, f"p{i+1}", "mono b", 26, "middle"), box(14 + i * 146, 50, 116, 60, f"{a}, {b}", ["blue", "apricot", "mint"][i], "mono b"))], PW, PH)
svg("06c", [T(172, 32, "distance 執行中", "", 26, "middle"), box(4, 48, 110, 62, "進入", "white", "b"), arrow(118, 79, 150, 79), box(158, 48, 120, 62, "dx=-3", "mint", "mono b"), arrow(282, 79, 314, 79), box(322, 48, 110, 62, "丟掉", "white", "b")], PW, PH)
svg("06d", [T(8, 36, "Point.new(1, 2)", "mono b"), arrow(172, 48, 120, 80), arrow(214, 48, 270, 80), box(50, 86, 120, 50, "ax=1", "apricot", "mono b"), box(240, 86, 120, 50, "ay=2", "apricot", "mono b")], PW, PH)
card("06-variables", type="points", stage="細節", title="四種變數：誰能用、活多久", highlight="四種變數", subtitle="像公布欄、個人置物櫃、便條紙、別人遞來的紙條",
     points=[{"icon": "📌", "heading": "static：全班一份", "color": "yellow", "tech": "06a.svg", "lines": ["所有物件共用，", "程式結束才消失。"]},
             {"icon": "🗄️", "heading": "field：一個物件一份", "color": "blue", "tech": "06b.svg", "lines": ["跟著物件，dispose 前都在，", "function 裡不能用。"]},
             {"icon": "📝", "heading": "local：臨時便條", "color": "mint", "tech": "06c.svg", "lines": ["用 `var` 宣告，一開始是 0，", "子程式結束就丟掉。"]},
             {"icon": "📨", "heading": "parameter：遞進來的", "color": "apricot", "tech": "06d.svg", "lines": ["呼叫的人給初值，", "用起來和 local 一樣。"]}],
     body=["前兩種寫在**類別**最上面，整個類別都看得到；後兩種只屬於**一個子程式**。",
           "遊戲裡，球的位置要跨很多圈記住，用 field；迴圈計數 i 用 local。"])

# ---------- 07 dispose ----------
q = [T(8, 30, "每圈多佔 4 格", "b")]
for i in range(4):
    q.append(box(8 + i * 78, 44, 68, 50, "佔", "apricot", ""))
q += [box(324, 44, 110, 50, "滿了", "yellow", "b"), T(8, 134, "建立約 2,800 個就當掉", "muted")]
svg("07a", q, 460, 147)
q = [T(8, 30, "同一塊一直重用", "b"), box(8, 44, 110, 50, "4872", "mint", "mono b")]
for i in range(4):
    q.append(box(132 + i * 78, 44, 68, 50, "空", "white", ""))
q += [T(8, 134, "跑 6,000 圈以上仍正常", "muted")]
svg("07b", q, 460, 147)
card("07-dispose", type="compare", stage="陷阱", title="用完要還：dispose", highlight="dispose", subtitle="同樣在迴圈裡一直 new，差在有沒有歸還",
     life={"items": [{"emoji": "🗄️", "name": "不還", "color": "apricot", "line": "櫃子一個個被佔滿"},
                     {"emoji": "🔑", "name": "有還", "color": "mint", "line": "空出來給下一位"}]},
     rows=[{"name": "不還", "color": "apricot", "tech": "07a.svg"}, {"name": "有還", "color": "mint", "tech": "07b.svg"}],
     body=["Jack **不會自動回收**記憶體；寫了 constructor，就該一起寫 `dispose`。",
           "還掉之後變數裡仍是舊地址，但那格已經不歸你管，不能再用。"],
     example=["dispose 的主體只有兩句：`do Memory.deAlloc(this);`、`return;`",
              "實測條件：2 個 field 的物件，官方 .vm 版 OS，桌面版模擬器"])

# ---------- 08 優先順序 ----------
svg("08a", [box(8, 14, 210, 50, "5 + 3 * 2", "apricot", "mono b"), T(236, 48, "由左往右算", "muted"),
            box(8, 90, 110, 50, "5 + 3", "yellow", "mono b"), arrow(124, 115, 156, 115), box(164, 90, 110, 50, "8 * 2", "yellow", "mono b"), arrow(280, 115, 312, 115), box(320, 90, 80, 50, "16", "apricot", "mono b")], 482, 154)
svg("08b", [box(8, 14, 210, 50, "5 + (3 * 2)", "mint", "mono b"), T(236, 48, "括號先算", "muted"),
            box(8, 90, 110, 50, "3 * 2", "yellow", "mono b"), arrow(124, 115, 156, 115), box(164, 90, 110, 50, "5 + 6", "yellow", "mono b"), arrow(280, 115, 312, 115), box(320, 90, 80, 50, "11", "mint", "mono b")], 482, 154)
card("08-priority", type="compare", stage="陷阱", title="沒有先乘除後加減", highlight="沒有", subtitle="同一串數字，有沒有括號，答案就不同",
     life={"items": [{"emoji": "🧾", "name": "照念的順序", "color": "apricot", "line": "念到什麼就按什麼"},
                     {"emoji": "🧮", "name": "先圈起來", "color": "mint", "line": "圈起來的先算好"}]},
     rows=[{"name": "沒括號", "color": "apricot", "tech": "08a.svg"}, {"name": "有括號", "color": "mint", "tech": "08b.svg"}],
     body=["Jack 規格**不保證**運算子的優先順序，這是為了讓編譯器好寫。",
           "混用兩種以上的運算子時，**一律加括號**，不要靠記憶判斷。"],
     example=["實測官方編譯器：`5 + 3 * 2` → 16，`5 + (3 * 2)` → 11",
              "邊界檢查也一樣：`if ((x + size) < 510)`"])

# ---------- 09 List ----------
p = [T(8, 32, "看起來是一串", "b"), T(8, 92, "v", "mono b"), arrow(30, 83, 64, 83)]
for i, (v, c) in enumerate([(2, "blue"), (3, "apricot"), (5, "mint")]):
    x = 72 + i * 180
    p += [box(x, 56, 56, 54, v, c, "mono b", rx=0), box(x + 56, 56, 84, 54, "●" if i < 2 else "null", "white", "mono", rx=0)]
    if i < 2: p.append(arrow(x + 144, 83, x + 174, 83))
p += [line(8, 138, 620, 138, "thin dash"), T(8, 178, "RAM 裡其實是地址", "b"), T(360, 178, "v = 4880", "mono b")]
for i, (a, d, n, c) in enumerate([(4880, 2, 4876, "blue"), (4876, 3, 4872, "apricot"), (4872, 5, 0, "mint")]):
    x = 72 + i * 196
    p += [T(x + 55, 226, a, "mono muted", 26, "middle"), box(x, 238, 110, 50, d, c, "mono b", rx=0), box(x, 288, 110, 50, n, c, "mono b", rx=0)]
    if i < 2: p.append(path(f"M {x + 116} 313 H {x + 154} V 263 H {x + 188}"))
p += [T(6, 272, "data"), T(6, 322, "next"), T(8, 384, "next 存下一個物件的起點"), T(8, 424, "null 就是 0，代表到底了", "muted")]
svg("09", p)
card("09-list", stage="細節", title="串列：物件指著物件", highlight="指著", subtitle="像尋寶紙條，每張寫一個數字和下一張在哪",
     life={"emoji": "🗺️📜", "lines": ["第一張：2，去 A 櫃", "第二張：3，去 B 櫃", "第三張：5，沒有了"],
           "lookup": {"title": "你手上", "rows": ["只有第一張在哪"]}},
     tech="09.svg",
     body=["**串列**是 null，或「一個值，後面再接一個串列」。",
           "不必先決定長度：要加一個值，就多建一個物件接在最前面。"],
     example=["`let v = List.new(5, null);` 先蓋最後一個",
              "`let v = List.new(2, List.new(3, v));` 再往前接 3 和 2"])

# ---------- 10 遞迴 dispose ----------
p = [T(150, 32, "一路往後叫", "b", a="middle"), T(480, 32, "一路往回還", "b", a="middle")]
for i, (v, a, c) in enumerate([(2, 4880, "blue"), (3, 4876, "apricot"), (5, 4872, "mint")]):
    y = 54 + i * 104
    p += [box(20, y, 260, 60, f"{v} 的 dispose", c, "b"), box(350, y, 262, 60, f"還 {a}", c, "b"), T(298, y + 40, "", "")]
    if i < 2: p += [arrow(150, y + 64, 150, y + 98), arrow(480, y + 100, 480, y + 68)]
p += [T(166, 144, "next 不是 null", "sm", 24), T(166, 248, "next 不是 null", "sm", 24), T(496, 144, "第 3 個還", "sm", 24), T(496, 248, "第 2 個還", "sm", 24),
      arrow(286, 292, 342, 292), T(150, 354, "next 是 null，停", "sm", 24, "middle"), T(480, 354, "第 1 個還", "sm", 24, "middle"),
      T(8, 420, "等待中的 dispose，各自留在 p8 的呼叫堆疊上", "muted")]
svg("10", [s for s in p if '></text>' not in s])
card("10-list-dispose", stage="細節", title="釋放串列：先還後面，再還自己", highlight="先還後面", subtitle="像收尋寶紙條：看完下一張在哪，才能丟掉手上這張",
     life={"emoji": "📜🗑️", "lines": ["先丟掉第一張？", "就不知道第二張在哪", "所以從最後面收起"],
           "lookup": {"title": "收回順序", "rows": ["5 → 3 → 2"]}},
     tech="10.svg",
     body=["`dispose` 先呼叫 `next.dispose()`，等後面全部還完，才還掉自己。",
           "下一個物件的地址只寫在自己的 next 裡，先還自己就不保證讀得到了。"],
     example=["呼叫順序 2 → 3 → 5，歸還順序 5 → 3 → 2，正好相反",
              "實測：還完後 v 仍是 4880，所以不要再使用 v"])

# ---------- 11 OS ----------
p = [box(108, 8, 412, 52, "你的程式（.jack）", "purple", "b"), arrow(314, 64, 314, 92)]
tools = [("Math", "計算"), ("String", "文字"), ("Array", "陣列"), ("Output", "印字"), ("Screen", "畫圖"), ("Keyboard", "按鍵"), ("Memory", "記憶體"), ("Sys", "暫停")]
p.append(R(8, 98, 612, 232, "mint"))
for i, (n, d) in enumerate(tools):
    x, y = 20 + (i % 4) * 149, 112 + (i // 4) * 106
    p += [R(x, y, 141, 96, "white"), T(x + 70, y + 40, n, "b", 26, "middle"), T(x + 70, y + 78, d, "", 26, "middle")]
p += [arrow(314, 334, 314, 362), box(108, 368, 412, 52, "Hack 硬體：RAM、螢幕、鍵盤", "yellow", "b")]
svg("11", p)
card("11-os", stage="機制", title="Jack OS：八個工具箱", highlight="八個工具箱", subtitle="像租場地附的器材室，直接借來用",
     life={"emoji": "🧰🎬", "lines": ["要投影？借投影機", "要音響？借音響", "不用自己從頭做"],
           "lookup": {"title": "借用規則", "rows": ["自己帶的優先", "沒帶才用場地的"]}},
     tech="11.svg",
     body=["**Jack OS** 是八個現成的類別，替程式處理畫圖、按鍵、記憶體等雜事。",
           "模擬器先找你資料夾裡有沒有同名函式，沒有才用內建的那份。"],
     example=["`do Screen.drawCircle(256, 128, 20);` 在畫面中央畫實心圓",
              "寫 `x * y` 時，編譯器其實是呼叫 `Math.multiply(x, y)`"])

# ---------- 12 座標 ----------
def scr(parts, lab):
    return [R(8, 8, 200, 104, "white", 0)] + parts + lab
svg("12a", scr([line(78, 10, 78, 52, "thin dash"), line(10, 52, 78, 52, "thin dash"), '<circle cx="78" cy="52" r="8" class="box f-blue"/>'],
               [T(8, 142, "512 × 256 像素", "muted sm", 24), T(228, 40, "(x, y)", "mono b"), T(228, 80, "先往右 100"), T(228, 120, "再往下 50")]), 482, 154)
svg("12b", scr([line(60, 10, 60, 74, "thin dash"), line(10, 74, 60, 74, "thin dash"), box(60, 62, 24, 26, "", "apricot", rx=0)],
               [T(8, 142, "23 列 × 64 行", "muted sm", 24), T(228, 40, "(列, 行)", "b"), T(228, 80, "先往下 5 列"), T(228, 120, "再往右 10 個字")]), 482, 154)
card("12-coordinates", type="compare", stage="陷阱", title="兩套座標，順序相反", highlight="順序相反", subtitle="畫圖用像素，印字用格子，原點都在左上角",
     life={"items": [{"emoji": "📐", "name": "量尺寸", "color": "blue", "line": "先說左右，再說上下"},
                     {"emoji": "🎭", "name": "找座位", "color": "apricot", "line": "先說第幾排，再說幾號"}]},
     rows=[{"name": "Screen", "color": "blue", "tech": "12a.svg"}, {"name": "Output", "color": "apricot", "tech": "12b.svg"}],
     body=["**Screen** 的 y 往下變大，範圍是 x 0–511、y 0–255。",
           "**moveCursor** 先給列再給行；一個字佔寬 8、高 11 像素。"],
     example=["`Screen.drawPixel(100, 50)`、`Output.moveCursor(5, 10)`",
              "第 5 列、第 10 行的字，大約在像素 x = 80、y = 55"])

# ---------- 13 遊戲迴圈 ----------
p = [R(8, 48, 612, 300, "cream"), T(8, 32, "外圈：一次完整的按鍵", "b"),
     box(24, 72, 250, 100, "", "blue"), T(149, 112, "A 等按下", "b", a="middle"), T(149, 150, "方塊照走", "", a="middle"),
     box(354, 72, 250, 100, "", "yellow"), T(479, 112, "處理一次", "b", a="middle"), T(479, 150, "改方向或大小", "", a="middle"),
     box(354, 226, 250, 100, "", "mint"), T(479, 266, "B 等放開", "b", a="middle"), T(479, 304, "方塊照走", "", a="middle"),
     arrow(280, 122, 346, 122), arrow(479, 178, 479, 218), path("M 348 276 H 149 V 180"),
     T(170, 226, "key = 0", "mono"), T(8, 390, "A、B 每轉一次：讀鍵盤 → 走 2 像素 → 等 5 毫秒"), T(8, 430, "按 q 時，等放開後才離開外圈", "muted")]
svg("13", p)
card("13-game-loop", stage="實戰", title="遊戲迴圈：一直問，一直動", highlight="遊戲迴圈", subtitle="像便利商店店員：等人按鈴、服務一次、等手放開",
     life={"emoji": "🛎️🏪", "lines": ["一直看有沒有人按", "按了就服務一次", "手放開才算下一次"],
           "lookup": {"title": "等待的時候", "rows": ["手上的事照做"]}},
     tech="13.svg",
     body=["`Keyboard.keyPressed()` 不會等人，沒按鍵就回傳 0，所以要自己一直問。",
           "分成等按下、等放開兩段，按住 x 不放才不會一直變大。"],
     example=["官方 Square：左 130、上 131、右 132、下 133",
              "按一下右鍵後放開，`direction` 仍是 4，方塊會繼續往右走"])

# ---------- 14 擦一條畫一條 ----------
S = 14
x0 = 74
p = [T(8, 32, "往右走 2 像素（只畫出上面幾列）", "b"),
     T(8, 96, "之前", "b"), R(x0, 60, 31 * S, 60, "blue", 0), T(x0 + 217, 99, "x = 0 到 30", "", 26, "middle"),
     T(8, 206, "動作", "b"), R(x0, 170, 2 * S, 60, "white", 0), R(x0 + 2 * S, 170, 29 * S, 60, "cream", 0), R(x0 + 31 * S, 170, 2 * S, 60, "ink", 0),
     T(x0 + 230, 209, "中間 29 行不碰", "", 26, "middle"),
     T(x0, 266, "擦 0–1"), T(x0 + 33 * S, 266, "畫 31–32", a="end"),
     T(8, 336, "之後", "b"), R(x0 + 2 * S, 300, 31 * S, 60, "blue", 0), T(x0 + 245, 339, "x = 2 到 32", "", 26, "middle"),
     T(8, 410, "這一步改了 124 像素；整塊擦掉重畫要 1,922", "muted")]
svg("14", p)
card("14-animation", stage="實戰", title="動畫：擦一條，畫一條", highlight="擦一條，畫一條", subtitle="像毛毛蟲往前爬，尾巴收一點，頭伸一點",
     life={"emoji": "🐛🍃", "lines": ["尾巴收起一小段", "頭伸出一小段", "身體看起來就動了"],
           "lookup": {"title": "身體中間", "rows": ["完全沒有動"]}},
     tech="14.svg",
     body=["**moveRight** 用白色擦左邊兩行，x 加 2，再用黑色畫右邊兩行。",
           "要處理的像素比較少，也不會有「整塊消失再出現」的閃爍。"],
     example=["實測：同樣的指令數，走的步數約是整塊重畫的 1.5 倍",
              "size = 30 其實畫出 31 × 31，因為 `drawRectangle` 包含右下角"])

# ---------- 15 sprite ----------
c, x0 = 36, 44
p = [T(8, 30, "螢幕上的 16 個像素", "b")]
for i in range(16):
    p.append(R(x0 + i * c, 44, c, 42, "ink" if 5 <= i <= 11 else "white", 0))
    p.append(T(x0 + i * c + c / 2, 110, i, "mono sm muted", 22, "middle"))
p += [T(8, 288, "寫成二進位", "b")]
bits = format(4064, "016b")
for i in range(16):
    p.append(box(x0 + i * c, 212, c, 42, bits[i], "yellow" if bits[i] == "1" else "white", "mono b", 26, 0))
    p.append(T(x0 + i * c + c / 2, 204, 15 - i, "mono sm muted", 22, "middle"))
p += [line(x0 + 5.5 * c, 118, x0 + 10.5 * c, 184, "thin"), line(x0 + 11.5 * c, 118, x0 + 4.5 * c, 184, "thin"),
      T(180, 288, "左右相反：位元 0 改在最右邊"),
      box(8, 312, 612, 50, "Memory.poke(16384, 4064)", "purple", "mono b"),
      T(8, 400, "一次寫完 16 個像素"), T(8, 432, "照圖直抄會得到 2032，圖就左右翻了", "muted")]
svg("15", p)
card("15-sprite", stage="實戰", title="Sprite：一次蓋一排像素", highlight="一次蓋一排", subtitle="像用印章蓋圖案，不用一點一點描",
     life={"emoji": "🖋️📮", "lines": ["用筆點：76 下", "用印章：16 下", "圖案一模一樣"],
           "lookup": {"title": "印章的規矩", "rows": ["刻字要左右相反"]}},
     tech="15.svg",
     body=["**Sprite** 是會重複使用的小圖。把 16 個像素當成一個數，直接寫進 RAM。",
           "這個數由 Bitmap Editor 產生，不必自己換算；簡單圖形用 Screen 就夠了。"],
     example=["位址 = `16384 + (32 * y) + (x / 16)`；往下一排就加 32",
              "實測 16 × 16 小人：指令數約為逐點畫的 1/120（官方 .vm 版 OS）"])

# ---------- 16 總覽 ----------
card("16-overview", type="flow", stage="總覽", title="一個 Jack 小遊戲怎麼做出來？", highlight="怎麼做出來", subtitle="以官方範例 Square 為例，從想法走到收工",
     steps=[{"icon": "🧇", "action": "拆成類別", "result": "共三個類別", "color": "purple"},
            {"icon": "📝", "action": "寫 .jack", "result": "一類別一檔", "color": "purple"},
            {"icon": "🔄", "action": "編譯", "result": "得到同名 .vm", "color": "yellow", "note": "有錯 → 回到 2"},
            {"icon": "🎫", "action": "建立物件", "result": "new 給地址", "color": "blue"},
            {"icon": "🛎️", "action": "讀鍵盤", "result": "keyPressed", "color": "mint"},
            {"icon": "🐛", "action": "更新畫面", "result": "擦一條畫一條", "color": "mint"},
            {"icon": "⏱️", "action": "等一下", "result": "再回到 5", "color": "mint"},
            {"icon": "🔑", "action": "歸還記憶體", "result": "dispose", "color": "apricot"}],
     body=["1–3 是你坐在桌前做的事，4–8 是**程式執行時**發生的事。",
           "5–7 就是遊戲迴圈，一直轉到按下 q 為止；轉得夠快，看起來就像動畫。"],
     example=["官方 Square 共三個類別，204 行，含註解",
              "建議第一版只做「會動的方塊」，再慢慢加碰撞、計分和結束畫面"])
