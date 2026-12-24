#!/usr/bin/env python3
"""產生「程式碼產生」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440

# 生活類比貫穿全系列：旅館。編譯器 = 櫃台，VM = 只照工作單做事的服務生，符號表 = 登記簿，
#   堆疊 = 托盤，物件 = 客房，THIS = 手上的房卡，THAT = 指著信箱的手指
# 固定配色（field、local、參數跟 p9 一致）：藍 = this（field、物件）、薄荷 = local、杏 = argument、
#   紫 = static、黃 = that 或這張的重點
# 固定數值：p1 = 9543（2, 3）、p2 = 6012（5, 7）、陣列 a = 8054，都是投影片用的例子
SEG = {"local": "mint", "argument": "apricot", "this": "blue", "static": "purple", "that": "yellow"}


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


def mw(s):
    """等寬字色塊的寬度。"""
    return max(44, round(len(s) * 15.7 + 24))


def cmd(x, y, s, fill=None, h=46):
    """一條 VM 指令，依記憶體區段上色。"""
    if fill is None:
        fill = next((c for k, c in SEG.items() if f" {k} " in s), "white")
    return box(x, y, mw(s), h, s, fill)


def stack(x, y, vals, w=70, h=46, fill="cream"):
    """堆疊：左邊是底，右邊是頂。"""
    p = [line(x - 6, y - 2, x - 6, y + h + 2, "")]
    for i, v in enumerate(vals):
        p.append(box(x + i * (w + 4), y, w, h, v, fill if i < len(vals) - 1 else "yellow", rx=4))
    return p


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "程式碼產生", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 編譯器全貌 ----------
p = [box(134, 0, 360, 50, "let v = g + r2;", "cream"),
     arrow(314, 54, 314, 84),
     R(8, 90, 612, 104, "cream"), box(28, 112, 236, 60, "看懂結構", "white", "b"), arrow(270, 142, 352, 142),
     box(360, 112, 240, 60, "寫成指令", "yellow", "b"),
     T(146, 226, "p10 已經做好", "muted", a="middle"), T(480, 226, "p11 要寫的", "b", a="middle"),
     arrow(146, 240, 146, 272, "dash"), arrow(480, 240, 480, 272),
     R(8, 280, 276, 156, "white"), T(24, 316, "<letStatement>", "mono faint"), T(24, 352, "  <keyword> let", "mono faint"),
     T(24, 388, "  …", "mono faint"), T(24, 424, "XML：不再輸出", "muted"),
     R(344, 280, 276, 156, "white"), T(364, 314, "push local 1", "mono b"), T(364, 350, "push local 2", "mono b"),
     T(364, 386, "add", "mono b"), T(364, 422, "pop local 0", "mono b")]
svg("01", p)
card("01-compiler", stage="直覺", title="編譯器：看懂之後，寫成指令", highlight="寫成指令", subtitle="像旅館櫃台：把客人的一句話，寫成一張工作單",
     life={"emoji": "🛎️📋", "lines": ["客人：「把 g 和 r2", "加起來放進 v」", "櫃台拆成四個步驟"],
           "lookup": {"title": "服務生", "rows": ["只照單子做事"]}},
     tech="01.svg",
     body=["p10 已經看懂句子結構。p11 留下這部分，把「印 XML」換成**印 VM 指令**。",
           "VM 只會搬東西、加減、跳躍和呼叫，所以一句 Jack 常要拆成好幾行。"],
     example=["`Main.jack` 進去，`Main.vm` 出來，再用 VM 模擬器執行",
              "圖中假設 `v`、`g`、`r2` 依序是第 0、1、2 個區域變數"])

# ---------- 02 符號表 ----------
rows = [("h", "類別表", "整個類別共用"), ("x", "this 0", "field int x, y;", 1), ("y", "this 1", "", 0),
        ("pointCount", "static 0", "static，另外數", 2),
        ("h", "子程式表", "每個子程式重新建一張"), ("this", "argument 0", "編譯器自動加", 2), ("other", "argument 1", "Point other", 1),
        ("dx", "local 0", "var int dx, dy;", 1), ("dy", "local 1", "", 0)]
p, y = [], 0
for r in rows:
    if r[0] == "h":
        y += 4
        p += [T(8, y + 30, r[1], "b"), T(126, y + 30, r[2], "muted")]
        y += 44
        continue
    n, s, src, k = r
    p += [box(8, y, 180, 44, n, "white"), box(194, y, 180, 44, s, SEG[s.split()[0]])]
    if src:
        p.append(T(390, y + 31, src, "mono" if k == 1 else "muted"))
    y += 49
svg("02", p)
card("02-symbol-table", stage="直覺", title="符號表：名字換成位置", highlight="位置", subtitle="像櫃台的登記簿：查名字，就知道東西在哪一櫃第幾格",
     life={"emoji": "📒🗄️", "lines": ["「dx 的行李呢？」", "翻登記簿：", "臨時櫃，第 0 格"],
           "lookup": {"title": "服務生", "rows": ["只認得櫃號"]}},
     tech="02.svg",
     body=["VM 不認得 `dx`，只認得 `local 0`。**符號表**就是編譯器自己用的對照表。",
           "每種變數**各自從 0 開始編號**，照宣告的順序發下去。"],
     example=["`x` 是 `this 0`，`pointCount` 是 `static 0`：種類不同，號碼不會衝突",
              "右欄是 `Point` 類別裡的宣告，讀到宣告時就登記，不產生任何指令"])

# ---------- 03 查表順序 ----------
p = [T(56, 32, "名字", "b", a="middle"), T(222, 32, "先查子程式表", "b", a="middle"), T(424, 32, "再查類別表", "b", a="middle"),
     T(568, 32, "結果", "b", a="middle")]
for i, (n, a, b, res, f) in enumerate([("dx", "local 0", None, "local 0", "mint"), ("x", "沒有", "this 0", "this 0", "blue"), ("Math", "沒有", "沒有", "類別名", "white")]):
    y = 52 + i * 84
    p += [box(8, y, 96, 52, n, "white"), arrow(108, y + 26, 138, y + 26, "thin")]
    p.append(box(146, y, 152, 52, "✓ 找到" if a != "沒有" else "✗ 沒有", f if a != "沒有" else "white", "b" if a != "沒有" else "muted"))
    if b:
        p += [arrow(302, y + 26, 340, y + 26, "thin"), box(348, y, 152, 52, "✓ 找到" if b != "沒有" else "✗ 沒有", f if b != "沒有" else "white", "b" if b != "沒有" else "muted")]
        p.append(T(566, y + 35, res, "mono b" if res != "類別名" else "b", 24, "middle"))
    else:
        p += [line(302, y + 26, 500, y + 26, "thin dash"), T(566, y + 35, res, "mono b", 24, "middle")]
p += [line(8, 312, 620, 312, "thin dash"), T(8, 350, "所以", "muted"), T(70, 350, "x + dx", "mono b"), T(176, 350, "翻成三行：", "muted"),
      cmd(8, 374, "push this 0"), cmd(212, 374, "push local 0"), cmd(434, 374, "add")]
svg("03", p)
card("03-lookup", stage="機制", title="查名字：由內往外找", highlight="由內往外", subtitle="像找東西：先翻手邊的抽屜，沒有才去大櫃子",
     life={"emoji": "🔎📒", "lines": ["先翻今天的登記", "沒有，再翻", "整間旅館的總簿"],
           "lookup": {"title": "兩本都沒有", "rows": ["那就是部門名稱"]}},
     tech="03.svg",
     body=["**先查子程式表，再查類別表**。同名的時候，裡面的會蓋過外面的。",
           "p11 假設原始碼沒有錯，所以兩張都查不到，就當成**類別名或子程式名**。"],
     example=["`other.getx()` 還要查 `other` 的**型別**，才知道要呼叫 `Point.getx`",
              "開始編譯下一個子程式時，只清空子程式表，類別表要留著"])

# ---------- 04 運算式 ----------
steps = [("push local 0", ["5"], "放上 x"), ("push local 1", ["5", "8"], "放上 y"), ("add", ["13"], "拿兩個，放回和"),
         ("push constant 2", ["13", "2"], "放上 2"), ("sub", ["11"], "拿兩個，放回差")]
p = [T(8, 30, "x + y - 2", "mono b"), T(168, 30, "（x = 5，y = 8）", "muted"), T(280 + 6, 72, "堆疊（右邊是頂端）", "muted")]
for i, (c, st, note) in enumerate(steps):
    y = 88 + i * 71
    p += [cmd(8, y, c, "white" if "constant" in c else None, 50), *stack(292, y, st, 66, 50), T(442, y + 34, note, "")]
svg("04", p)
card("04-expression", stage="機制", title="運算式：先放數字，再運算", highlight="先放數字", subtitle="像服務生的托盤：東西都放上去了，才動手處理",
     life={"emoji": "🍽️🧮", "lines": ["先放 5、再放 8", "「加」：拿走兩個", "放回一個 13"],
           "lookup": {"title": "托盤", "rows": ["只能拿最上面的"]}},
     tech="04.svg",
     body=["人把 `+` 寫在中間，堆疊卻要**兩個數都放好**才能加，所以運算子要晚一點印。",
           "規則只有一條：先編譯左邊，再編譯右邊，**最後才印運算子**。"],
     example=["一句運算式做完，堆疊上剛好多出**一個值**，就是答案",
              "`*` 和 `/` 沒有指令可用，要改成 `call Math.multiply 2` 這類呼叫"])

# ---------- 05 呼叫一定留下一個值 ----------
p = [T(8, 30, "do Output.printInt(7);", "mono b"), T(480, 30, "堆疊", "muted"),
     cmd(8, 48, "push constant 7"), *stack(486, 48, ["7"], 66),
     cmd(8, 112, "call Output.printInt 1"),
     path("M 28 162 V 226 H 60", "thin"),
     R(68, 180, 552, 128, "cream"), T(88, 216, "printInt 裡面：void 也要交回一個值", "muted"),
     cmd(88, 238, "push constant 0"), cmd(362, 238, "return"),
     *stack(486, 324, ["0"], 66), T(8, 356, "回來時，堆疊上多了一個 0", "muted"),
     cmd(8, 384, "pop temp 0", "yellow"), T(204, 416, "丟掉它，堆疊恢復原狀", "b"), line(480, 384, 480, 432, ""), T(492, 416, "空的", "muted")]
svg("05", p)
card("05-do-return", stage="機制", title="每次呼叫都會留下一個值", highlight="留下一個值", subtitle="像服務生回來時，托盤上一定有一張回條",
     life={"emoji": "🧾🗑️", "lines": ["有結果：寫在回條", "沒結果：給張空白的", "不需要就丟掉"],
           "lookup": {"title": "不丟會怎樣", "rows": ["托盤越疊越高"]}},
     tech="05.svg",
     body=["VM 規定函式一定要回傳，所以 `return;` 翻成 `push constant 0`、`return`。",
           "`do` 不需要結果，所以呼叫完**一律**接 `pop temp 0`，不管對方是不是 void。"],
     example=["`let y = Math.sqrt(x);` 需要結果，所以接的是 `pop local 1`（y）",
              "漏掉 `pop temp 0` 的 `do` 放在迴圈裡，堆疊會一直長高"])

# ---------- 06 if ----------
L = [("x < 0 嗎？", "white", 0), ("not", "yellow", 1), ("if-goto L1", "yellow", 1), ("let y = 0;", "mint", 1), ("goto L2", "yellow", 1),
     ("label L1", "cream", 1), ("let y = 1;", "mint", 1), ("label L2", "cream", 1)]
yy = [44 + i * 50 for i in range(8)]
p = [T(96, 28, "x = -3", "mono b", a="middle"), T(532, 28, "x = 5", "mono b", a="middle")]
for (s, f, m), y in zip(L, yy):
    p.append(box(206, y, 216, 42, s, f, "mono b" if m else "b"))
c = [y + 21 for y in yy]


def lane(x, runs, jumps, side):
    out = []
    for a, b in runs:
        out.append(line(x, c[a], x, c[b], ""))
        out += [f'<circle cx="{x}" cy="{c[i]}" r="8" class="box f-ink"/>' for i in range(a, b + 1)]
    for a, b in jumps:
        d = 60 * side
        out.append(path(f"M {x + 10 * side} {c[a]} H {x + d} V {c[b]} H {x + 18 * side}", "dash"))
    return out


p += lane(170, [(0, 4), (7, 7)], [(4, 7)], -1) + lane(458, [(0, 2), (5, 7)], [(2, 5)], 1)
p += [T(92, c[2] - 20, "成立", "b", a="middle"), T(92, c[2] + 14, "不跳", "muted", a="middle"), T(534, c[0] + 10, "不成立", "b", a="middle"),
      T(570, c[3] + 34, "跳過", "muted", a="middle"), T(54, c[5] + 34, "跳過", "muted", a="middle")]
svg("06", p)
card("06-if", stage="機制", title="if：不成立，就跳過去", highlight="跳過去", subtitle="像工作單上寫：「如果沒有訂早餐，直接看第 6 步」",
     life={"emoji": "🔀📋", "lines": ["有訂：照順序做", "做完跳到最後", "沒訂：直接跳走"],
           "lookup": {"title": "兩條路", "rows": ["只會走其中一條"]}},
     tech="06.svg",
     body=["VM 只會「堆疊頂端**不是 0** 就跳」。先加 `not`，就變成**不成立才跳**。",
           "這樣成立時要做的事可以緊接在後面，順序跟原始碼一樣。"],
     example=["原始碼：`if (x < 0) { let y = 0; } else { let y = 1; }`",
              "沒有 `else` 時，把 `let y = 1;` 那格當成空的，其他照舊"])

# ---------- 07 while ----------
L = [("label L1", "cream", 1), ("x < 2 嗎？", "white", 0), ("not", "yellow", 1), ("if-goto L2", "yellow", 1), ("let x = x + 1;", "mint", 1), ("goto L1", "yellow", 1), ("label L2", "cream", 1)]
p = []
yy = [8 + i * 62 for i in range(7)]
c = [y + 24 for y in yy]
for (s, f, m), y in zip(L, yy):
    p.append(box(76, y, 250, 48, s, f, "mono b" if m else "b"))
p += [path(f"M 70 {c[5]} H 28 V {c[0]} H 64", ""), path(f"M 332 {c[3]} H 362 V {c[6]} H 342", "dash")]
p += [T(390, 36, "每一圈的 x", "b"), line(390, 50, 620, 50, "thin")]
for i, (a, r, n) in enumerate([("0 < 2", "成立", "x 變 1"), ("1 < 2", "成立", "x 變 2"), ("2 < 2", "不成立", "跳到 L2")]):
    y = 66 + i * 112
    p += [T(390, y + 28, f"第 {i + 1} 次檢查", "muted"), T(390, y + 64, a, "mono b"), T(490, y + 64, r, "b"), T(390, y + 96, n, "")]
p.append(T(390, 424, "x 最後是 2", "b"))
svg("07", p)
card("07-while", stage="機制", title="while：做完再跳回去檢查", highlight="跳回去", subtitle="像巡房：巡完一圈就回櫃台，問還要不要再巡",
     life={"emoji": "🔁🚪", "lines": ["先問要不要巡", "要：巡一圈，回來", "再問一次"],
           "lookup": {"title": "不用了", "rows": ["才往下一件事"]}},
     tech="07.svg",
     body=["`label L1` 要放在**條件前面**，因為每一圈都得重新檢查一次。",
           "跟 `if` 用的是同一招：條件加 `not`，不成立就跳出去。"],
     example=["原始碼：`while (x < 2) { let x = x + 1; }`，x 從 0 開始",
              "檢查 3 次，裡面只做 2 次；最後那次檢查負責離開"])

# ---------- 08 物件與 THIS ----------
p = []
for k, (addr, other, vals, ovals, nm, onm) in enumerate([("9543", "6012", ("2", "3"), ("5", "7"), "p1", "p2"), ("6012", "9543", ("5", "7"), ("2", "3"), "p2", "p1")]):
    y = 4 + k * 222
    p += [T(8, y + 26, "THIS", "mono b"), box(8, y + 38, 116, 54, addr, "yellow"),
          arrow(130, y + 65, 222, y + 65),
          T(232, y + 26, nm, "mono b"), T(270, y + 26, "住在 " + addr, "muted"),
          box(232, y + 38, 90, 54, vals[0], "blue"), box(322, y + 38, 90, 54, vals[1], "blue"),
          T(275, y + 120, "this 0", "mono", 22, "middle"), T(369, y + 120, "this 1", "mono", 22, "middle"),
          T(452, y + 26, onm, "mono faint"), T(490, y + 26, other, "faint"),
          box(452, y + 38, 80, 54, ovals[0], "white", "mono faint"), box(532, y + 38, 80, 54, ovals[1], "white", "mono faint"),
          cmd(8, y + 144, "push this 0", "blue"), T(220, y + 176, f"拿到 {vals[0]}，也就是 {nm} 的 x", "b")]
    if k == 0:
        p.append(line(8, y + 206, 620, y + 206, "thin dash"))
svg("08", p)
card("08-object-this", stage="細節", title="THIS：現在是哪個物件", highlight="哪個物件", subtitle="像手上的房卡：同樣說「第 0 個抽屜」，換張卡就換一間",
     life={"emoji": "🏨🔑", "lines": ["房卡寫 9543：", "開的是 9543 的抽屜", "換卡，就換房間"],
           "lookup": {"title": "工作單", "rows": ["同樣寫「第 0 個」"]}},
     tech="08.svg",
     body=["物件就是記憶體裡**連續的幾格**，每個 field 一格。`THIS` 記著第一格的地址。",
           "`pop pointer 0` 是**換房卡**；`this 0`、`this 1` 是用房卡開抽屜。"],
     example=["要改用 p2：`push local 1`（p2 的地址），再 `pop pointer 0`",
              "兩次都是 `push this 0`，結果卻不同，因為 THIS 換了"])

# ---------- 09 constructor ----------
rows = [("push constant 2", "x、y 共兩格", 1), ("call Memory.alloc 1", "借到 9543", 1), ("pop pointer 0", "THIS = 9543", 1),
        ("push argument 0", "let x = ax;", 0), ("pop this 0", "9543 放 2", 0), ("push argument 1", "let y = ay;", 0), ("pop this 1", "9544 放 3", 0),
        ("push pointer 0", "return this;", 0), ("return", "交出 9543", 0)]
p = []
for i, (cm, note, auto) in enumerate(rows):
    y = 2 + i * 48.5
    p += [box(96, y, 326, 42, cm, "yellow" if auto else SEG.get(next((k for k in SEG if f" {k} " in cm), ""), "white")),
          T(438, y + 30, note, "mono" if note.startswith(("let", "return")) else "")]
for a, b, t1, t2 in [(0, 2, "自動", "加上"), (3, 8, "你的", "程式")]:
    y1, y2 = 2 + a * 48.5, 2 + b * 48.5 + 42
    p += [path(f"M 84 {y1 + 4} H 72 V {y2 - 4} H 84", "thin", False), T(36, (y1 + y2) / 2 - 6, t1, "b", a="middle"), T(36, (y1 + y2) / 2 + 26, t2, "b", a="middle")]
svg("09", p)
card("09-constructor", stage="細節", title="constructor：編譯器先借地", highlight="先借地", subtitle="像辦入住：先安排空房、拿到房卡，才搬行李進去",
     life={"emoji": "🛏️🧳", "lines": ["要一間有兩格的房", "拿到 9543 的房卡", "放好行李，交出卡"],
           "lookup": {"title": "客人只說", "rows": ["「我要入住」"]}},
     tech="09.svg",
     body=["Jack 程式裡沒有一行在要記憶體，前三行是**編譯器自動加上**的。",
           "要幾格，看類別有幾個 **field**；`static` 不住在物件裡，不能算進去。"],
     example=["`let p1 = Point.new(2, 3);` 做完，p1 裝的就是 9543",
              "最後的 `push pointer 0`，來自你自己寫的 `return this;`"])

# ---------- 10 method ----------
p = [T(8, 34, "let d =", "mono"), box(134, 6, 60, 44, "p1", "blue"), T(206, 34, ".distance(", "mono b"), box(376, 6, 60, 44, "p2", "apricot"), T(448, 34, ");", "mono b"),
     path("M 164 54 V 92", "thin"), path("M 406 54 V 175 H 234", "thin"),
     cmd(8, 100, "push local 0", "blue"), cmd(8, 152, "push local 1", "apricot") ,
     box(8, 204, 370, 46, "call Point.distance 2", "white"), T(396, 236, "引數 1 個變 2 個", "b"),
     line(8, 270, 620, 270, "thin dash"),
     T(8, 304, "進到 distance 裡面", "b"),
     box(8, 320, 180, 46, "argument 0", "blue"), T(206, 352, "9543（p1）", ""), box(8, 374, 180, 46, "argument 1", "apricot"), T(206, 406, "6012（p2）", ""),
     T(620, 304, "開頭固定兩行", "muted", 26, "end"),
     cmd(360, 320, "push argument 0", "yellow"), box(360, 374, mw("push argument 0"), 46, "pop pointer 0", "yellow")]
svg("10", p)
card("10-method", stage="細節", title="method：偷偷多傳一個物件", highlight="多傳一個", subtitle="像請人打掃：除了交代工作，還得先遞上房卡",
     life={"emoji": "🧹🔑", "lines": ["「請打掃」", "「哪一間？」", "先遞房卡，再交代"],
           "lookup": {"title": "服務生", "rows": ["第一步先換上房卡"]}},
     tech="10.svg",
     body=["所有 Point 共用同一份 `distance`，所以呼叫時要把**物件的地址**放在第一個。",
           "method 開頭固定兩行，把收到的地址放進 THIS，之後 `x` 才是 p1 的 x。"],
     example=["`p1.distance(p2)` 等於 `Point.distance(p1, p2)`",
              "method 自己的第一個參數，因此變成 `argument 1`"])

# ---------- 11 THIS 接力 ----------
lanes = [("呼叫者", 40), ("distance", 150), ("getx", 260)]
p = []
for n, y in lanes:
    p.append(T(8, y + 38, n, "b" if n == "呼叫者" else "mono b"))
seq = [(150, 40, "原本的", "white"), (244, 150, "9543", "blue"), (338, 260, "6012", "apricot"), (432, 150, "9543", "blue"), (526, 40, "原本的", "white")]
p.append(T(148, 24, "THIS 的值，由左到右", "muted"))
for y, segs in [(40, [(248, 520)]), (150, [(148, 238), (342, 426), (530, 620)]), (260, [(148, 332), (436, 620)])]:
    p += [line(a, y + 28, b, y + 28, "thin dash") for a, b in segs]
for x, y, v, f in seq:
    p.append(box(x, y, 92, 56, v, f, "mono b" if v.isdigit() else "b", 24 if not v.isdigit() else 26))
p += [arrow(222, 100, 262, 144), arrow(316, 210, 356, 254), arrow(406, 256, 450, 212, "dash"), arrow(500, 146, 544, 102, "dash"),
      T(8, 354, "實線：call，保管舊的 THIS", ""), T(8, 392, "虛線：return，還原舊的 THIS", ""),
      T(8, 430, "x - other.getx()", "mono b"), T(270, 430, "= 2 - 5 = -3，兩個 x 不會混", "")]
svg("11", p)
card("11-this-relay", stage="細節", title="THIS 會換，也會換回來", highlight="換回來", subtitle="像借用房卡：去別間辦完事，回來要拿回原本那張",
     life={"emoji": "🔄🔑", "lines": ["正在整理 9543", "去 6012 拿東西", "回來，換回 9543"],
           "lookup": {"title": "舊房卡", "rows": ["櫃台會幫忙保管"]}},
     tech="11.svg",
     body=["`distance` 跑到一半去問 `other.getx()`，THIS 會暫時換成 p2 的地址。",
           "保管和還原是 VM 的 `call`、`return` 做的（p8 寫好了），**編譯器不用管**。"],
     example=["如果沒有還原，下一句的 `y` 就會讀到 p2 的 7，而不是 p1 的 3",
              "編譯器只要做好一件事：每個 method 開頭設好自己的 THIS"])

# ---------- 12 三種呼叫 ----------
rows = [("Square.new(0, 0, 30)", "Square", "查不到，是類別名", [("0、0、30", "white", 0), ("call Square.new 3", "white", 1)]),
        ("square.moveUp()", "square", "查得到，是變數", [("push this 0", "blue", 1), ("call Square.moveUp 1", "white", 1)]),
        ("draw()", "", "沒有點，對自己做", [("push pointer 0", "yellow", 1), ("call Square.draw 1", "white", 1)])]
p = []
for i, (src, k, why, vm) in enumerate(rows):
    y = 2 + i * 150
    p += [box(8, y, mw(src), 48, src, "cream"), T(8 + mw(src) + 16, y + 34, why, "b")]
    p.append(path(f"M 28 {y + 52} V {y + 84} H 52", "thin"))
    x = 60
    for s, f, m in vm:
        w = mw(s) if m else 148
        p.append(box(x, y + 61, w, 46, s, f, "mono b" if m else "b"))
        x += w + 8
    if i < 2:
        p.append(line(8, y + 128, 620, y + 128, "thin dash"))
svg("12", p)
card("12-three-calls", stage="細節", title="三種呼叫，看點的前面", highlight="點的前面", subtitle="像接到請求時先問：找哪個部門、哪一間，還是自己這間？",
     life={"emoji": "☎️🏨", "lines": ["「找清潔部」：部門", "「2 號房要毛巾」：", "先拿那間的房卡"],
           "lookup": {"title": "沒說哪一間", "rows": ["就是現在這間"]}},
     tech="12.svg",
     body=["拿點前面的名字去**查符號表**：查得到就是物件，要先放它的地址，引數加 1。",
           "`call` 後面寫的是**型別**：變數叫 `square`，型別是 `Square`。"],
     example=["投影片 p86 漏了 `draw()` 這種寫法，但 Square 測試到處都用到",
              "圖中例子都取自官方的 Square，`square` 是 SquareGame 的第 0 個 field"])

# ---------- 13 陣列 ----------
p = [T(8, 34, "a", "mono b"), box(34, 6, 100, 46, "8054", "mint"), arrow(140, 29, 182, 78, "thin")]
for i in range(5):
    x = 190 + i * 84
    p += [box(x, 84, 84, 50, "17" if i == 2 else "", "yellow" if i == 2 else "white", rx=2), T(x + 42, 162, 8054 + i, "mono muted", 24, "middle")]
p += [T(312, 34, "THAT", "mono b", 26, "end"), box(328, 6, 100, 46, "8056", "yellow"), arrow(400, 56, 400, 78),
      T(8, 206, "先指好", "b"), T(100, 206, "地址 = 起點 + 第幾個", "muted"),
      cmd(8, 220, "push local 0"), T(232, 252, "8054", "mono"), cmd(324, 220, "push constant 2", "white"),
      cmd(8, 274, "add", "white"), T(94, 306, "8054 + 2 = 8056", "mono"), box(372, 274, mw("pop pointer 1"), 46, "pop pointer 1", "yellow"),
      T(8, 362, "再寫入", "b"), T(100, 362, "把 x（17）放進手指的那格", "muted"),
      cmd(8, 378, "push local 1"), T(232, 410, "17", "mono"), cmd(324, 378, "pop that 0", "yellow")]
svg("13", p)
card("13-array", stage="細節", title="陣列：先算地址，再指過去", highlight="先算地址", subtitle="像找信箱：從第一個往後數兩個，用手指住再打開",
     life={"emoji": "📬👉", "lines": ["第一個在 8054", "往後數 2 個", "手指停在 8056"],
           "lookup": {"title": "THAT", "rows": ["就是那根手指"]}},
     tech="13.svg",
     body=["陣列變數裡只有**起點的地址**，第 i 個就在「起點加 i」的那一格。",
           "`pop pointer 1` 移動手指；`that 0` 是讀寫手指指著的那格。"],
     example=["圖中是 `let a[2] = x;`；讀取時前四行一樣，最後改成 `push that 0`",
              "`i` 常常執行時才知道，不能寫成 `that i`，所以永遠用 `that 0`"])

# ---------- 14 陣列陷阱 ----------
CW, CH = 460, 147
svg("14a", [box(8, 4, 116, 44, "8056", "white", "mono faint"), T(66, 80, "a[2] 的地址", "muted", 22, "middle"), arrow(130, 26, 214, 26), T(172, 60, "蓋掉", "b", 24, "middle"),
             box(222, 4, 116, 44, "8073", "yellow"), T(280, 80, "b[3] 的地址", "muted", 22, "middle"), T(352, 36, "← THAT", "b", 24),
             T(8, 124, "17 寫回 8073，a[2] 還是舊的 4", "b")], CW, CH)
svg("14b", [box(8, 4, 116, 44, "8056", "mint"), T(66, 80, "留在堆疊", "muted", 22, "middle"), box(144, 4, 72, 44, "17", "blue"), T(180, 80, "temp 0", "mono muted", 22, "middle"),
             arrow(224, 26, 266, 26), box(274, 4, 116, 44, "8056", "yellow"), T(332, 80, "最後才設 THAT", "muted", 22, "middle"),
             T(8, 124, "17 寫進 8056，a[2] 變成 17", "b")], CW, CH)
card("14-array-trap", type="compare", stage="陷阱", title="手指只有一根，別太早用", highlight="別太早用", subtitle="同一句 let a[i] = b[j]; 先指左邊，或最後才指左邊",
     life={"items": [{"emoji": "👈", "name": "太早指", "color": "apricot", "line": "指好又移走，就忘了"},
                     {"emoji": "📝", "name": "最後指", "color": "blue", "line": "先抄下來，最後再指"}]},
     rows=[{"name": "太早指", "color": "apricot", "tech": "14a.svg"}, {"name": "最後指", "color": "blue", "tech": "14b.svg"}],
     body=["讀 `b[j]` 也要用 THAT，會把剛設好的左邊地址**蓋掉**，而且不會出現錯誤訊息。",
           "解法：`pop temp 0`、`pop pointer 1`、`push temp 0`、`pop that 0`。"],
     example=["a 從 8054 開始、i = 2；b 從 8070 開始、j = 3；b[3] 是 17",
              "投影片 p78 說最後要輸出 6 個指令，其實是上面這 **4 個**"])

# ---------- 15 字串 ----------
rows = [("push constant 2", "2", "", "長度是 2"), ("call String.new 1", "地址", "", "空字串"), ("push constant 72", "地址  72", "", "H 的代碼"),
        ("call String.appendChar 2", "地址", "H", ""), ("push constant 105", "地址  105", "H", "i 的代碼"), ("call String.appendChar 2", "地址", "Hi", "")]
p = [T(8, 28, "\"Hi\"", "mono b"), T(424, 28, "堆疊", "muted"), T(560, 28, "字串", "muted", a="middle")]
for i, (cm, st, s, note) in enumerate(rows):
    y = 44 + i * 66
    p.append(box(8, y, 400, 50, cm, "blue" if "append" in cm else "purple" if "new" in cm else "white"))
    parts = st.split("  ")
    x = 424
    for v in parts:
        w = 74 if v == "地址" else 64
        p.append(box(x, y, w, 50, v, "yellow" if v == "地址" else "cream", "b" if v == "地址" else "mono b", 24, 4))
        x += w + 4
    if s:
        p.append(T(596, y + 34, s, "mono b", 26, "middle"))
svg("15", p)
card("15-string", stage="細節", title="字串：一個字一個字接上去", highlight="一個字一個字", subtitle="像在空白名牌上，用字母貼紙逐個貼出名字",
     life={"emoji": "🏷️🔤", "lines": ["拿一張空名牌", "貼 H，名牌還給你", "再貼 i，又還給你"],
           "lookup": {"title": "貼完", "rows": ["名牌還在托盤上"]}},
     tech="15.svg",
     body=["VM 沒有字串，只有數字。編譯器先叫 OS 做一個空字串，再**逐字接上去**。",
           "`appendChar` 會**把字串本身還回來**，所以地址一直在堆疊上，可以接著用。"],
     example=["`appendChar` 是 method，引數是字串加一個字元，所以寫 2",
              "每執行一次就做一個新字串，放在迴圈裡會一直佔記憶體"])

# ---------- 16 模組分工 ----------
p = [R(8, 6, 200, 428, "cream"), T(108, 190, "Compilation", "mono b", a="middle"), T(108, 224, "Engine", "mono b", a="middle"),
     T(108, 272, "骨架沿用", "muted", a="middle"), T(108, 306, "輸出改掉", "muted", a="middle"),
     box(380, 14, 240, 58, "JackTokenizer", "white"), T(500, 106, "p10 的，不用改", "muted", a="middle"),
     arrow(372, 44, 220, 44), T(294, 32, "① x", "mono b", a="middle"),
     box(380, 158, 240, 58, "SymbolTable", "yellow"), T(500, 250, "新寫的", "b", a="middle"),
     arrow(214, 172, 368, 172), T(294, 158, "② x 在哪？", "b", a="middle"), arrow(372, 204, 220, 204, "dash"), T(294, 238, "③ local 0", "b", a="middle"),
     box(380, 312, 240, 58, "VMWriter", "yellow"), T(500, 402, "新寫的", "b", a="middle"), T(500, 434, "push local 0", "mono", 24, "middle"),
     arrow(214, 340, 368, 340), T(294, 326, "④ 寫一行", "b", a="middle")]
svg("16", p)
card("16-modules", stage="細節", title="四個模組，各做一件事", highlight="各做一件事", subtitle="像櫃台分工：有人念單字、有人查簿子、有人抄工作單",
     life={"emoji": "🧑‍💼✍️", "lines": ["念單字的：「x」", "櫃台翻登記簿", "抄寫員寫下一行"],
           "lookup": {"title": "櫃台", "rows": ["只負責決定順序"]}},
     tech="16.svg",
     body=["`CompilationEngine` 是主角：拿 token、查符號表，再叫 `VMWriter` 寫。",
           "把「寫指令」獨立出來，格式只要寫對一次，拼錯字的機會也少很多。"],
     example=["圖中是處理 `(x + y) * 2` 的第一個 `x`，最後寫進 `Main.vm`",
              "主程式 `JackCompiler` 負責找檔案，一個 `.jack` 產生一個 `.vm`"])

# ---------- 17 四個陷阱 ----------
PW, PH = 437, 139
svg("17a", [box(10, 10, 417, 50, "function Point.distance 2", "white"), box(10, 78, 417, 50, "call Point.distance 2", "white")], PW, PH)
svg("17b", [box(10, 10, 92, 50, "1", "white"), arrow(110, 35, 148, 35, "thin"), T(186, 44, "neg", "mono b", 26, "middle"), arrow(222, 35, 258, 35, "thin"), box(268, 10, 92, 50, "-1", "yellow"),
             box(10, 78, 350, 50, "1111111111111111", "yellow")], PW, PH)
svg("17c", [box(20, 10, 130, 50, "FIELD", "blue"), arrow(160, 35, 236, 35), box(248, 10, 130, 50, "this", "blue"),
             box(20, 78, 130, 50, "VAR", "mint"), arrow(160, 103, 236, 103), box(248, 78, 130, 50, "local", "mint")], PW, PH)
svg("17d", [R(10, 6, 417, 130, "white"), T(28, 44, "外層", "b"), box(100, 14, 80, 44, "L1", "cream"), box(190, 14, 80, 44, "L2", "cream"),
             R(28, 70, 381, 58, "yellow", 6), T(46, 108, "內層", "b"), box(118, 77, 80, 44, "L3", "cream"), box(208, 77, 80, 44, "L4", "cream")], PW, PH)
card("17-pitfalls", type="points", stage="陷阱", title="四個很像但不一樣的地方", highlight="不一樣", subtitle="程式看起來都對，跑起來卻怪怪的，先查這四個",
     points=[{"icon": "🔢", "heading": "兩個 2 意思不同", "color": "apricot", "tech": "17a.svg",
              "lines": ["`function` 後面：區域變數幾個。", "`call` 後面：引數幾個（含物件）。"]},
             {"icon": "✅", "heading": "true 是 -1，不是 1", "color": "mint", "tech": "17b.svg",
              "lines": ["16 個位元全是 1，", "加上 `not` 才會剛好變成 0。"]},
             {"icon": "🗂️", "heading": "種類要換成區段名", "color": "purple", "tech": "17c.svg",
              "lines": ["符號表記的是種類，", "寫進 `.vm` 的是區段。"]},
             {"icon": "🏷️", "heading": "標籤不能重複", "color": "blue", "tech": "17d.svg",
              "lines": ["號碼先存進變數再編譯裡面，", "不然內層會把號碼改掉。"]}],
     body=["這四個都**不會讓編譯器當掉**，只會產生錯的 `.vm`，載入或執行時才發現。",
           "所以每過一關測試，都先打開 `.vm` 看一眼，再放進模擬器跑。"])

# ---------- 18 終端機：Seven ----------
card("18-seven", type="terminal", stage="實戰", title="讀懂第一個 .vm", highlight="讀懂", subtitle="官方測試 Seven：do Output.printInt(1 + (2 * 3));",
     command="cat Seven/Main.vm",
     output=[{"text": "function Main.main 0", "mark": 1}, {"text": "push constant 1", "mark": 2}, "push constant 2", "push constant 3",
             {"text": "call Math.multiply 2", "mark": 3, "hl": True}, "add", "call Output.printInt 1", {"text": "pop temp 0", "mark": 4, "hl": True}, "push constant 0", "return"],
     notes=[{"mark": 1, "title": "0 個區域變數", "lines": ["main 裡沒有 var，", "所以最後的數字是 0。"]},
            {"mark": 2, "title": "三個數字先放好", "lines": ["堆疊變成 1、2、3，", "運算子排在後面。"]},
            {"mark": 3, "title": "乘法是一次呼叫", "lines": ["2 和 3 換成 6，", "add 再得到 7。"]},
            {"mark": 4, "title": "do 丟掉回傳值", "lines": ["最後兩行是 return;", "補 0 再回去。"]}],
     body="這是官方編譯器的真實輸出，也是投影片 p112 的標準答案。")

# ---------- 19 總覽 ----------
st = [("💾", "備份 p10", "留一份原版", "white", None), ("📒", "符號表", "先印出來檢查", "yellow", None),
      ("🧮", "運算式", "Seven", "mint", None), ("🔀", "變數和跳躍", "ConvertToBin", "mint", None),
      ("🏨", "物件", "Square", "blue", None), ("📬", "陣列和字串", "Average", "apricot", None),
      ("🏓", "static", "Pong", "purple", None), ("🧩", "陣列包陣列", "ComplexArrays", "apricot", None)]
card("19-overview", type="flow", stage="總覽", title="編譯器要怎麼一關一關過？", highlight="一關一關", subtitle="照官方順序，每一關多一點新能力",
     steps=[{k: v for k, v in zip(("icon", "action", "result", "color", "note"), s) if v} for s in st],
     body=["每一關都做同樣四步：**編譯 → 看 `.vm` → 放進模擬器跑 → 不對就改編譯器**。",
           "官方測試程式保證沒有錯，所以結果不對，一定是編譯器的問題。"],
     example=["第 5 關需要圖卡 08–12，第 6 關需要圖卡 13–15",
              "`static` 只有 Pong 用到，前面全過也不代表它是對的"])
