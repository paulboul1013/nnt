#!/usr/bin/env python3
"""產生「標準映射與 push/pop」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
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
    d = {"type": "concept", "section": "標準映射與 push/pop", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 標準映射 ----------
p = [T(20, 30, "RAM 位址", "b"), T(330, 30, "裡面放什麼", "b")]
rows = [("0", "SP", "堆疊的下一個空位", "yellow", "mono b"), ("1–4", "LCL ARG …", "四個區段的基底位址", "mint", "mono b"),
        ("5–12", "temp", "固定 8 格", "apricot", "b"), ("13–15", "R13–R15", "翻譯器自己的草稿", "white", "mono b"),
        ("16–255", "static", "靜態變數", "apricot", "b"), ("256–2047", "堆疊", "push 進來的值", "blue", "b"),
        ("2048 起", "其他", "物件、陣列、螢幕", "cream", "b")]
ys = [(46, 44), (90, 52), (142, 52), (194, 48), (242, 58), (300, 82), (382, 50)]
for (ad, n, d, c, cl), (y, h) in zip(rows, ys):
    m = y + h / 2 + 9
    p += [T(136, m, ad, "mono" if "起" not in ad else "", 26, "end"), box(152, y, 162, h, n, c, cl, rx=0), T(330, m, d)]
svg("01", p)
card("01-standard-mapping", stage="直覺", title="標準映射：RAM 分區圖", highlight="標準映射",
     subtitle="像先替一整排置物櫃分好區，大家照同一張圖放東西",
     life={"emoji": "🗄️🗺️", "lines": ["一排有門牌的置物櫃", "先畫好哪段放什麼", "人人照圖找得到"],
           "lookup": {"title": "門牌 0 的格子", "rows": ["夾著便條：", "下一個空位在哪"]}},
     tech="01.svg",
     body=["**標準映射**規定：堆疊、指標和各個記憶體區段，分別住在 Hack RAM 的哪裡。",
           "大家遵守同一張圖，不同人寫的翻譯器產生的程式才能配合。"],
     example=["測試開始時 `RAM[0] = 256`：堆疊是空的，第一個值會放進 `RAM[256]`",
              "這張圖是約定，硬體不會檢查；翻錯位址就會蓋掉別區的資料"])

# ---------- 02 指標：D=M 與 A=M ----------
svg("02a", [box(6, 14, 88, 48, "D=M", "purple", "mono b"), T(108, 47, "把便條上的數字抄給 D"),
            box(6, 92, 190, 50, "RAM[0] 258", "yellow", "mono b"), arrow(200, 117, 222, 117, "thin"),
            box(232, 92, 106, 50, "D 258", "white", "mono b"), T(350, 126, "人沒動", "b")], 470, 160)
svg("02b", [box(6, 14, 88, 48, "A=M", "purple", "mono b"), T(108, 47, "照便條走到 258 號"),
            box(6, 92, 190, 50, "RAM[0] 258", "yellow", "mono b"), arrow(200, 117, 222, 117, "thin"),
            box(232, 92, 106, 50, "A 258", "white", "mono b"), T(352, 110, "M 變成", ""),
            T(352, 146, "258 號格", "b")], 470, 160)
card("02-pointer", type="compare", stage="機制", title="指標：D=M 和 A=M 差在哪？", highlight="指標",
     subtitle="先執行 @SP，站在 0 號格前；格子裡的便條寫著 258",
     life={"items": [
         {"emoji": "📝", "name": "抄下號碼", "color": "apricot", "line": "人還站在 0 號櫃"},
         {"emoji": "🚶", "name": "照號碼走", "color": "mint", "line": "走到 258 號櫃前"}]},
     rows=[{"name": "D=M", "color": "apricot", "tech": "02a.svg"},
           {"name": "A=M", "color": "mint", "tech": "02b.svg"}],
     body=["**指標**就是「內容是位址」的格子，SP 就是一個指標。",
           "M 永遠是 A 所指的那一格，所以 `A=M` 之後讀寫的是**指標指到的格子**。"],
     example=["`@SP` 之後寫 `M=D`：蓋掉便條本身，`RAM[0]` 被改掉",
              "`@SP`、`A=M` 之後寫 `M=D`：值放進 `RAM[258]`，便條沒事"])

# ---------- 03 push constant 17 ----------
tr = [("@17", "17", "0", "", "258"), ("D=A", "17", "17", "", "258"), ("@SP", "0", "17", "", "258"),
      ("A=M", "258", "17", "", "258"), ("M=D", "258", "17", "17", "258"), ("@SP", "0", "17", "17", "258"),
      ("M=M+1", "0", "17", "17", "259")]
hot = {(0, 0), (1, 1), (2, 0), (3, 0), (4, 2), (5, 0), (6, 3)}
cx = [186, 272, 396, 544]
p = [T(62, 32, "指令", "b", a="middle")] + [T(x, 32, s, "b", 26, "middle")
     for x, s in zip(cx, ["A", "D", "RAM[258]", "RAM[0]"])]
for i, r in enumerate(tr):
    y = 48 + i * 48
    p.append(box(8, y, 110, 42, r[0], "purple", "mono b"))
    for j, v in enumerate(r[1:]):
        if (i, j) in hot:
            p.append(box(cx[j] - 40, y, 80, 42, v, "yellow", "mono b"))
        else:
            p.append(T(cx[j], y + 30, v or "空", "mono faint" if v else "faint", 26, "middle"))
p += [T(8, 422, "黃底 = 這條指令剛改變的值", "muted")]
svg("03", p)
card("03-push-constant", stage="細節", title="push constant 17 逐行看", highlight="push constant",
     subtitle="像把寫著 17 的盤子疊上去，再把便條往後夾一格",
     life={"emoji": "🍽️📝", "lines": ["手上拿好 17 號盤", "看便條找到空位", "放下盤子，便條後移"],
           "lookup": {"title": "便條", "rows": ["原本 258", {"text": "之後 259", "highlight": True}]}},
     tech="03.svg",
     body=["這 7 行分三段：**D = 17**，**RAM[SP] = D**，**SP++**。",
           "常數要先放進 D，因為 A 接下來得拿去裝 SP 的位址。"],
     example=["開始前堆疊有 12、5，SP = 258；結束後是 12、5、17，SP = 259",
              "只改了兩格 RAM：`RAM[258]` 和 `RAM[0]`（CPU 模擬器實測）"])

# ---------- 04 pop local 2 ----------
def sp_mark(x, y):
    return arrow(x + 106, y, x + 82, y, "thin") + T(x + 117, y + 9, "SP", "b", 26)


def snap(x, title, sp, l2, after):
    q = [T(x + 20, 30, title, "b", a="middle")]
    q += ram(x, 46, [("SP", sp, "yellow"), ("LCL", "300", "mint")], 76, 40)
    q += ram(x, 144, [("256", "7", "blue"), ("257", "8", "white" if after else "blue"), ("258", "", "white")], 76, 40)
    q += ram(x, 282, [("300", "10", "mint"), ("301", "0", "mint"), ("302", l2, "yellow" if after else "mint")], 76, 40)
    q.append(sp_mark(x, 204 if after else 244))
    return q
p = snap(62, "執行前", "258", "0", False) + snap(472, "執行後", "257", "8", True)
for y, a, b in [(50, "1 算位址", "300 + 2 = 302"), (158, "2 SP--", "258 → 257"), (290, "3 搬過去", "RAM[302] ← 8")]:
    p += [box(228, y, 150, 44, a, "purple", "b"), T(303, y + 78, b, "", 26, "middle")]
p += [T(8, 436, "257 裡的 8 還在，但已經不算堆疊的內容", "muted")]
svg("04", p)
card("04-pop-local", stage="細節", title="pop local 2：三個動作", highlight="pop local 2",
     subtitle="像拿走最上面的盤子，放進 local 櫃的第 2 格",
     life={"emoji": "🍽️🗄️", "lines": ["算出要放哪一格", "便條往回夾一格", "盤子搬進那一格"],
           "lookup": {"title": "門牌怎麼算", "rows": ["櫃子第一格 300", "往後數 2 → 302"]}},
     tech="04.svg",
     body=["`LCL` 放的是 local 的**基底位址**，也就是第 0 格的門牌；位移 2 就是再往後 2 格。",
           "SP 指向空位，所以要**先減 1** 才會對到頂端的值。"],
     example=["接著執行 `push local 0`：讀 `RAM[300+0]` 的 10，放進 `RAM[257]`",
              "SP 由 257 變回 258，local 的 10 仍在原位（push 是複製）"])

# ---------- 05 四個區段同一配方 ----------
p = [box(20, 8, 588, 48, "addr ← 基底指標 + i", "purple", "b"),
     T(96, 92, "指令", "b", a="middle"), T(318, 92, "基底指標", "b", a="middle"), T(546, 92, "位址", "b", a="middle")]
for i, (s, n, sym, a, b) in enumerate([("local 0", 0, "LCL", "RAM[1]", 300), ("argument 2", 2, "ARG", "RAM[2]", 400),
                                       ("this 6", 6, "THIS", "RAM[3]", 3000), ("that 5", 5, "THAT", "RAM[4]", 3010)]):
    y = 108 + i * 72
    p += [box(4, y, 184, 52, s, "mint", "mono b"), arrow(192, y + 26, 224, y + 26, "thin"),
          box(232, y, 176, 52, f"{sym} {b}", "white", "mono b"), T(418, y + 35, f"+{n}", "mono"),
          arrow(462, y + 26, 492, y + 26, "thin"), box(502, y, 94, 52, b + n, "yellow", "mono b")]
p += [T(20, 428, "換區段只是換第二欄，其餘步驟一模一樣", "muted")]
svg("05", p)
card("05-four-segments", stage="機制", title="四個區段，同一份配方", highlight="同一份配方",
     subtitle="像四座櫃子各有起始門牌，找第 i 格的方法都一樣",
     life={"emoji": "🗄️🔢", "lines": ["先問這座櫃子", "第一格幾號", "再往後數 i 格"],
           "lookup": {"title": "起始門牌抄在", "rows": ["1 到 4 號小格"]}},
     tech="05.svg",
     body=["`local`、`argument`、`this`、`that` 的資料位置不固定，要先讀 `RAM[1]` 到 `RAM[4]` 拿到**基底位址**，再加位移 i。",
           "所以翻譯器只要寫一份，把符號換掉就好。"],
     example=["數值取自官方 BasicTest：`pop argument 2` 把 22 存進 `RAM[402]`",
              "i 從 0 開始：`local 0` 就是基底那一格 `RAM[300]`"])

# ---------- 06 為什麼 pop 麻煩 ----------
p = [box(20, 10, 130, 48, "push", "blue", "mono b"), T(168, 44, "D 只拿一樣東西就夠")]
p += [box(20, 76, 180, 50, "算位址 → A", "white", ""), arrow(204, 101, 232, 101),
      box(240, 76, 160, 50, "值 → D", "yellow", "b"), arrow(404, 101, 432, 101), box(440, 76, 168, 50, "放上堆疊", "blue", "")]
p += ['<line x1="8" y1="152" x2="620" y2="152" class="line thin dash"/>']
p += [box(20, 172, 130, 48, "pop", "mint", "mono b"), T(168, 206, "位址和值都想用 D"),
      box(20, 238, 250, 50, "算好的位址 302", "mint", "b"), box(20, 306, 250, 50, "頂端的值 8", "blue", "b"),
      arrow(274, 263, 334, 284), arrow(274, 331, 334, 306), box(342, 270, 72, 52, "D", "yellow", "mono b"),
      T(428, 305, "只裝得下一個", "b"),
      path("M145 290 V298 M8 263 H4 V398 H180"), box(190, 374, 116, 48, "R13", "white", "mono b"),
      T(320, 407, "先把 302 寄放在這裡", "b")]
p = [q.replace("M145 290 V298 ", "") for q in p]
svg("06", p)
card("06-why-pop-hard", stage="細節", title="為什麼 pop 比 push 麻煩？", highlight="pop 比 push 麻煩",
     subtitle="像只有一隻手能拿東西，卻要同時記門牌又端盤子",
     life={"emoji": "🤹📝", "lines": ["手上已經記著門牌", "又要去端盤子", "只好先寫在草稿格"],
           "lookup": {"title": "草稿格", "rows": ["13、14、15 號", "任何用途都行"]}},
     tech="06.svg",
     body=["CPU 只有 A、D 兩個暫存器，A 要拿來指位址，能拿住東西的只剩 D。",
           "常見做法是先把目標位址**寄放在 R13–R15**，再去取頂端的值。"],
     example=["`pop local 2`：算出 302 → 寄放 → SP-- → D 拿到 8 → 取回 302 → 放下",
              "寄放後要怎麼用 `A=M` 走回 302，就是作業要你寫的部分"])

# ---------- 07 temp vs local ----------
svg("07a", [box(6, 10, 130, 48, "temp 6", "apricot", "mono b"), arrow(140, 34, 178, 34), T(188, 43, "5 + 6"),
            arrow(276, 34, 308, 34), box(316, 10, 148, 48, "RAM[11]", "yellow", "mono b"),
            T(6, 104, "5 永遠不變", "b"), T(6, 142, "翻譯時就能算好，不必讀指標", "muted")], 470, 160)
svg("07b", [box(6, 10, 130, 48, "local 2", "mint", "mono b"), arrow(140, 34, 172, 34), T(182, 43, "LCL + 2"),
            arrow(284, 34, 308, 34), box(316, 10, 148, 48, "RAM[302]", "yellow", "mono b"),
            T(6, 104, "LCL 執行時才知道", "b"), T(6, 142, "要先讀 RAM[1]，這次是 300", "muted")], 470, 160)
card("07-temp-vs-local", type="compare", stage="機制", title="temp 固定，local 會搬家", highlight="固定",
     subtitle="差別在：第一格的門牌是寫死的，還是要先去查",
     life={"items": [
         {"emoji": "📌", "name": "釘死的櫃子", "color": "apricot", "line": "永遠從 5 號開始"},
         {"emoji": "🛒", "name": "會搬的櫃子", "color": "mint", "line": "先查它現在在哪"}]},
     rows=[{"name": "temp", "color": "apricot", "tech": "07a.svg"},
           {"name": "local", "color": "mint", "tech": "07b.svg"}],
     body=["`temp` 固定住在 `RAM[5]` 到 `RAM[12]`，位址直接就是 **5 + i**。",
           "`local` 的基底放在 LCL 裡，執行時才查得到，所以要多走一趟指標。"],
     example=["BasicTest 的 `pop temp 6` 把 510 存進 `RAM[11]`（官方比對檔可見）",
              "常見錯誤：把 5 當指標，去讀 `RAM[5]` 的內容再加 6"])

# ---------- 08 pointer ----------
p = [T(8, 30, "改便條", "b"), T(300, 30, "this / that 跟著換位置", "b")]
for y, n, sym, a, b, s, i, v in [(50, 0, "THIS", 3, 3030, "this", 2, 32), (232, 1, "THAT", 4, 3040, "that", 6, 46)]:
    p += [box(4, y, 230, 46, f"pop pointer {n}", "white", "mono b"), arrow(108, y + 48, 108, y + 78),
          box(4, y + 86, 230, 50, f"{sym} {b}", "apricot", "mono b"),
          T(4, y + 166, f"住在 RAM[{a}]", "muted")]
    p += ram(448, y, [(f"{b}", "", "white"), ("…", "", "white"), (f"{b+i}", v, "yellow")], 60, 46)
    p += [path(f"M238 {y+111} H290 V{y+23} H362"), T(518, y + 33, f"{s} 0", "mono"), T(518, y + 125, f"{s} {i}", "mono b")]
svg("08", p)
card("08-pointer", stage="細節", title="pointer：改寫便條本身", highlight="pointer",
     subtitle="像把便條上的門牌改掉，this 櫃就換成另一座",
     life={"emoji": "📝🔀", "lines": ["便條改成 3030", "之後說「this 第 2 格」", "就走到 3032 號"],
           "lookup": {"title": "兩張便條", "rows": ["0 → THIS", "1 → THAT"]}},
     tech="08.svg",
     body=["`pointer` 只有兩格：`pointer 0` 就是 **THIS**，`pointer 1` 就是 **THAT**。",
           "改了它，`this`、`that` 的基底就換掉；原來的資料沒有搬動。"],
     example=["官方 PointerTest：`pop this 2` 存 32 到 3032，`pop that 6` 存 46 到 3046",
              "`push pointer 0` 推入 THIS 的值 3030，不是 `RAM[3030]` 的內容"])

# ---------- 09 static ----------
p = [T(117, 30, "VM 指令", "b", a="middle"), T(378, 30, "翻成的符號", "b", a="middle"), T(571, 30, "RAM", "b", a="middle")]
for i, (n, ad, v) in enumerate([(8, 16, 888), (3, 17, 333), (1, 18, 111)]):
    y = 48 + i * 70
    p += [box(4, y, 226, 52, f"pop static {n}", "apricot", "mono b"), arrow(234, y + 26, 258, y + 26, "thin"),
          box(266, y, 224, 52, f"StaticTest.{n}", "purple", "mono b"), arrow(494, y + 26, 518, y + 26, "thin"),
          box(526, y, 90, 52, ad, "yellow", "mono b")]
p += [T(8, 284, "第一次出現的順序決定門牌，跟數字 8、3、1 無關", "b", 26),
      R(8, 308, 608, 106, "cream"), T(26, 346, "VM 模擬器不同：用 16 + i 放", "b"),
      T(26, 392, "static 8 → 24，3 → 19，1 → 17", "")]
svg("09", p)
card("09-static", stage="陷阱", title="static 8 竟然住在 RAM[16]", highlight="static 8",
     subtitle="像報名先後發櫃號：名牌寫 8，不代表拿到 8 號",
     life={"emoji": "🏷️🔑", "lines": ["名牌上寫著 8", "但第一個來報到", "就拿第一個空櫃"],
           "lookup": {"title": "報到順序", "rows": ["8 → 16 號櫃", "3 → 17 號櫃", "1 → 18 號櫃"]}},
     tech="09.svg",
     body=["翻譯器只寫出 `@檔名.i`，**沒有決定位址**。p6 的組譯器把它當一般變數，",
           "從 16 起依首次出現的順序配置。同一個名字永遠對到同一格，所以結果正確。"],
     example=["CPU 模擬器實測：`RAM[16..18]` = 888、333、111",
              "兩種工具的位址不同，但 `RAM[256]` 都是 333 − 111 + 888 = 1110"])

# ---------- 10 八個區段四種找法 ----------
def mini(name, parts):
    svg(name, parts, 400, 70)
mini("10a", [box(4, 10, 110, 50, "LCL", "mint", "mono b"), T(126, 44, "300 + 2"), arrow(238, 35, 272, 35), box(280, 10, 100, 50, "302", "yellow", "mono b")])
mini("10b", [box(4, 10, 110, 50, "temp 6", "apricot", "mono b", 24), T(140, 44, "5 + 6", "mono"), arrow(244, 35, 272, 35), box(280, 10, 100, 50, "11", "yellow", "mono b")])
mini("10c", [box(4, 10, 224, 50, "StaticTest.8", "apricot", "mono b"), arrow(236, 35, 272, 35), box(280, 10, 100, 50, "16", "yellow", "mono b")])
mini("10d", [box(4, 10, 110, 50, "17", "white", "mono b"), arrow(122, 35, 162, 35), box(170, 10, 70, 50, "D", "yellow", "mono b"), arrow(246, 35, 272, 35), box(280, 10, 100, 50, "堆疊", "blue", "b")])
card("10-eight-segments", type="points", stage="總覽", title="八個區段，四種找法", highlight="四種找法",
     subtitle="看到區段名，先問：它的位址從哪裡來？",
     points=[
         {"icon": "🧭", "heading": "查指標再加 i", "color": "mint", "tech": "10a.svg",
          "lines": ["`local`、`argument`、`this`、`that`", "基底執行時才從指標讀出"]},
         {"icon": "📌", "heading": "位址寫死", "color": "apricot", "tech": "10b.svg",
          "lines": ["`temp i` → `RAM[5+i]`，i 為 0–7", "`pointer 0/1` → THIS／THAT"]},
         {"icon": "🏷️", "heading": "取名字", "color": "apricot", "tech": "10c.svg",
          "lines": ["`static i` → `檔名.i`", "位址由組譯器依順序分配"]},
         {"icon": "👻", "heading": "沒有位址", "color": "blue", "tech": "10d.svg",
          "lines": ["`constant i` 的值就是 i", "沒有格子可存，所以不能 pop"]}],
     body=["找到位址之後，push 和 pop 的後半段都一樣。翻譯器只要先分這四類，就不必寫八份程式。"])

# ---------- 11 總覽 ----------
card("11-overview", type="flow", stage="總覽", title="pop local 2 怎麼走完？", highlight="怎麼走完",
     subtitle="LCL = 300、SP = 258，堆疊頂端是 8",
     steps=[
         {"icon": "📖", "action": "讀指令", "result": "pop、local、2", "color": "white"},
         {"icon": "🗺️", "action": "看區段", "result": "local 用 LCL", "color": "mint"},
         {"icon": "🧮", "action": "算位址", "result": "300 + 2 = 302", "color": "mint"},
         {"icon": "📝", "action": "寄放位址", "result": "R13 = 302", "color": "white"},
         {"icon": "⬅️", "action": "SP--", "result": "258 → 257", "color": "yellow"},
         {"icon": "🍽️", "action": "取頂端的值", "result": "D = 8", "color": "blue"},
         {"icon": "🚶", "action": "走回 302", "result": "照 R13 走", "color": "white"},
         {"icon": "✅", "action": "放下", "result": "RAM[302] = 8", "color": "mint"}],
     body=["1 和 2 是翻譯器在**翻譯時**做的；3 到 8 由產生的組合語言在**執行時**做。",
           "四個基底型區段都走這條路。換成 temp，第 3 步就改成 5 + i。"],
     example=["執行前：SP = 258，`RAM[257]` = 8，`RAM[302]` = 0",
              "執行後：SP = 257，`RAM[302]` = 8"])
