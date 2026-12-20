#!/usr/bin/env python3
"""產生「組譯器如何運作」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
import subprocess
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440


def T(x, y, s, cls="", size=26, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}">{escape(s)}</text>'


def R(x, y, w, h, fill="white", rx=10, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill} {extra}"/>'


def box(x, y, w, h, s, fill="white", cls="mono", size=26):
    return R(x, y, w, h, fill) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "組譯器 Assembler", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 直覺 ----------
p = [T(120, 34, "Count.asm", "b mono", a="middle"), T(474, 34, "Count.hack", "b mono", a="middle")]
pairs = [("@3", "0000000000000011", "blue"), ("D=A", "1110110000010000", "apricot"),
         ("@n", "0000000000010000", "blue"), ("M=D", "1110001100001000", "apricot")]
for i, (s, b, c) in enumerate(pairs):
    y = 56 + i * 72
    p += [box(20, y, 200, 52, s, c), arrow(226, y + 26, 318, y + 26), box(328, y, 292, 52, b, c)]
p += [T(20, 384, "人寫的文字", "b"), T(328, 384, "CPU 讀的 0 和 1", "b"),
      T(20, 424, "一條指令，剛好翻成一行 16 個字元", "muted")]
svg("01", p)
card("01-assembler", stage="直覺", title="組譯器 Assembler", highlight="組譯器",
     subtitle="像把操作手冊翻成機器語言的翻譯員",
     life={"emoji": "🧑‍💼📖", "lines": ["手冊用人話寫成", "翻譯員逐句對照翻譯", "機器照譯本動作"],
           "lookup": {"title": "翻譯員不做的事", "rows": ["不負責操作機器"]}},
     tech="01.svg",
     body=["**組譯器**是一支程式：讀進 `.asm` 文字檔，寫出 `.hack` 文字檔。",
           "CPU 只認得 0 和 1，有了它，人就不必親手寫那些 0 和 1。"],
     example=["整套圖卡都用同一支程式 `Count.asm`：從 3 數到 0，共 12 條指令",
              "官方組譯器翻出來的 `Count.hack`，也剛好是 12 行"])

# ---------- 02 過濾與編號 ----------
p = [T(20, 34, "原始檔", "b"), T(366, 34, "位址", "b", a="middle"), T(420, 34, "留下的指令", "b")]
src = [("// 從 3 數到 0", None, ""), ("  @3", 0, "@3"), ("  D=A", 1, "D=A"), ("  @n", 2, "@n"),
       ("  M=D", 3, "M=D"), ("(LOOP)", None, ""), ("  @n", 4, "@n"), ("  MD=M-1", 5, "MD=M-1")]
for i, (s, n, t) in enumerate(src):
    y = 50 + i * 43
    if n is None:
        p += [R(14, y, 250, 38, "cream" if s[0] == "/" else "yellow", 6, "thin"),
              T(26, y + 28, s, "muted" if s[0] == "/" else "mono b"),
              T(420, y + 28, "不編號", "faint")]
    else:
        p += [T(26, y + 28, s, "mono").replace("<text", '<text xml:space="preserve"'),
              arrow(220, y + 19, 326, y + 19, "thin"),
              box(342, y, 48, 38, str(n), "mint", "mono b"), T(420, y + 28, t, "mono")]
p += [T(20, 428, "註解、空行、標籤都不佔位址", "muted")]
svg("02", p)
card("02-clean", stage="機制", title="先去雜訊，再編號", highlight="編號",
     subtitle="像只替要翻譯的句子編號，旁邊的筆記不算",
     life={"emoji": "🧹🔢", "lines": ["筆記和空白先劃掉", "章節標題不算句子", "剩下的從 0 開始編"],
           "lookup": {"title": "編號就是", "rows": ["句子在譯本的位置"]}},
     tech="02.svg",
     body=["組譯器先丟掉註解和空白，再替**真正的指令**從 0 開始編號。",
           "這個編號就是指令在 **ROM** 裡的位址，之後跳躍要靠它。"],
     example=["`(LOOP)` 在原始檔第 6 行，但它前面只有 4 條指令（0–3）",
              "所以 LOOP 代表的位址是 4，不是 6"])

# ---------- 03 A 指令 ----------
p = [box(20, 20, 110, 56, "@3", "blue", "mono b"), T(150, 58, "@ 開頭，是 A 指令", ""),
     arrow(75, 80, 75, 122), T(96, 112, "拿掉 @，把 3 換成二進位", "muted"),
     box(20, 130, 110, 56, "11", "white", "mono"),
     arrow(75, 190, 75, 232), T(96, 222, "左邊補 0，補滿 15 位元", "muted")]
bits = "0000000000000011"
for i, b in enumerate(bits):
    x = 20 + i * 36.6
    p.append(box(x, 250, 36.6, 54, b, "yellow" if i == 0 else "blue", "mono b").replace('rx="10"', 'rx="0"'))
p += [arrow(38, 346, 38, 312), T(20, 380, "0 = A 指令", "b"),
      '<path d="M60 316 v12 h542 v-12" class="line thin"/>', T(331, 362, "15 位元的數值", "b", a="middle"),
      T(20, 424, "最大能放 32767（15 個 1）", "muted")]
svg("03", p)
card("03-a-instruction", stage="細節", title="A 指令：翻譯數字", highlight="A 指令",
     subtitle="像把金額填進固定 15 格的表格，空格補 0",
     life={"emoji": "🧾✍️", "lines": ["表格有固定的格數", "數字靠右填進去", "左邊空格全部補 0"],
           "lookup": {"title": "第一格", "rows": ["寫表格的種類"]}},
     tech="03.svg",
     body=["`@3` 的意思是「把 3 放進 A 暫存器」，翻譯只有兩步：**轉二進位、補滿**。",
           "最前面的 0 告訴 CPU：後面 15 位元是一個數字。"],
     example=["`@3` → `0000000000000011`，`@16` → `0000000000010000`",
              "如果 @ 後面是名字，例如 `@n`，要先把名字換成數字"])

# ---------- 04 C 指令 ----------
p = []
cols = [("dest", "MD", "mint", 40), ("comp", "M-1", "apricot", 244), ("jump", "（沒寫）", "purple", 448)]
p += [T(20, 36, "MD=M-1", "mono b"), T(150, 36, "在 = 和 ; 的地方切成三欄", "muted")]
for n, v, c, x in cols:
    p += [box(x, 60, 140, 50, v, c, "mono b" if n != "jump" else "")]
p += [T(110, 146, "dest 存到哪", "sm", 22, "middle"), T(314, 146, "comp 算什麼", "sm", 22, "middle"),
      T(518, 146, "jump 跳不跳", "sm", 22, "middle")]
for x in (110, 314, 518):
    p += [arrow(x, 156, x, 194)]
p += [T(128, 184, "查表", "muted sm", 22), T(332, 184, "查表", "muted sm", 22), T(536, 184, "查表", "muted sm", 22)]
p += [box(40, 202, 140, 50, "011", "mint", "mono b"), box(244, 202, 140, 50, "1110010", "apricot", "mono b"),
      box(448, 202, 140, 50, "000", "purple", "mono b")]
y = 330
p += [box(56, y, 90, 54, "111", "yellow", "mono b"), box(146, y, 190, 54, "1110010", "apricot", "mono b"),
      box(336, y, 110, 54, "011", "mint", "mono b"), box(446, y, 110, 54, "000", "purple", "mono b")]
p += [arrow(314, 256, 246, 322), arrow(110, 256, 384, 322), arrow(518, 256, 502, 322)]
p += [T(101, 420, "C 指令", "b", a="middle"), T(241, 420, "comp", "b", a="middle"),
      T(391, 420, "dest", "b", a="middle"), T(501, 420, "jump", "b", a="middle")]
svg("04", p)
card("04-c-instruction", stage="細節", title="C 指令：拆開、查表、重組", highlight="C 指令",
     subtitle="像把句子拆成詞，各查一本小字典再拼回去",
     life={"emoji": "✂️📚", "lines": ["一句話切成三個詞", "每個詞各查一本字典", "照譯文的語序拼回去"],
           "lookup": {"title": "語序不同", "rows": ["文字先寫存到哪", "譯文先寫算什麼"]}},
     tech="04.svg",
     body=["三欄各查一張固定的對照表，再接在 `111` 後面。",
           "注意**順序會變**：comp 排到 dest 前面。省略的欄位填 000。"],
     example=["`MD=M-1` → `111 1110010 011 000`（實際輸出沒有空格）",
              "`0;JMP` → `111 0101010 000 111`，這次省略的是 dest"])

# ---------- 05 符號表 ----------
p = [box(20, 16, 100, 50, "@n", "blue", "mono b"), arrow(126, 41, 196, 41), T(210, 50, "n 是多少？查符號表", "")]
p += [R(20, 84, 588, 290, "white", 14)]
p += [T(44, 120, "名字", "b"), T(180, 120, "數字", "b"), T(300, 120, "誰決定的", "b"),
      '<line x1="20" y1="134" x2="608" y2="134" class="line thin"/>']
rows = [("R0", "0", "語言規定（預定義）", "cream"), ("KBD", "24576", "語言規定（預定義）", "cream"),
        ("LOOP", "4", "標籤：指令位址", "yellow"), ("END", "10", "標籤：指令位址", "yellow"),
        ("n", "16", "變數：RAM 位址", "mint")]
for i, (a, b, c, f) in enumerate(rows):
    y = 142 + i * 45
    p += [f'<rect x="28" y="{y}" width="572" height="40" rx="6" class="f-{f}"/>', T(44, y + 29, a, "mono b"),
          T(180, y + 29, b, "mono"), T(300, y + 29, c, "")]
p += ['<path d="M60 376 V411 H140" class="line" marker-end="url(#arrow)"/>', box(150, 388, 160, 46, "@16", "mint", "mono b"),
      T(330, 420, "之後就照 A 指令翻", "")]
svg("05", p)
card("05-symbol-table", stage="機制", title="符號表：名字換數字", highlight="符號表",
     subtitle="像翻譯員手邊的一張名詞對照表",
     life={"emoji": "📇🔍", "lines": ["「主角」是哪一位？", "對照表上查得到", "每次都用同一個答案"],
           "lookup": {"title": "三種名字", "rows": ["公司規定的名詞", "章節名 → 第幾句", "新人 → 給他櫃號"]}},
     tech="05.svg",
     body=["`@` 後面可以寫名字。組譯器用**符號表**記住每個名字代表哪個數字。",
           "預定義共 23 個；標籤是 ROM 位址，變數是 RAM 位址，從 16 開始配。"],
     example=["`@n` → `@16` → `0000000000010000`",
              "表只在組譯時使用，`Count.hack` 裡看不到任何名字"])

# ---------- 06 第一遍 ----------
p = [T(20, 34, "讀到", "b"), T(252, 34, "計數器", "b", a="middle"), T(390, 34, "符號表", "b")]
st = [("@3 … M=D", "0→4", "", None), ("(LOOP)", "4", "LOOP = 4", "yellow"), ("@n … 0;JMP", "4→10", "", None),
      ("(END)", "10", "END = 10", "yellow"), ("@END 0;JMP", "10→12", "", None)]
for i, (s, n, e, f) in enumerate(st):
    y = 52 + i * 66
    if f:
        p += [box(14, y, 150, 50, s, "yellow", "mono b"), box(202, y, 100, 50, n, "mint", "mono b"),
              arrow(308, y + 25, 378, y + 25), box(388, y, 190, 50, e, "yellow", "mono b")]
    else:
        a, b = n.split("→")
        p += [T(20, y + 34, s, "mono"), T(252, y + 34, f"{a} → {b}", "", a="middle"),
              T(388, y + 34, "不記錄，只往上數", "faint")]
p += [T(20, 418, "@n 和 @END 先跳過：這一遍不翻譯任何指令", "muted")]
svg("06", p)
card("06-pass-one", stage="細節", title="第一遍：只找標籤", highlight="第一遍",
     subtitle="像先快速翻過整本，把每章從第幾句開始記成目錄",
     life={"emoji": "📖👀", "lines": ["邊翻邊數第幾句", "看到章名就抄進目錄", "這時一句都還沒翻譯"],
           "lookup": {"title": "目錄", "rows": ["LOOP → 第 4 句", "END → 第 10 句"]}},
     tech="06.svg",
     body=["計數器從 0 開始，遇到指令才加 1。遇到 `(LOOP)` 就記下**目前的數字**，",
           "那正好是下一條指令的位址。第一遍結束後，所有標籤都有答案。"],
     example=["讀到 `(END)` 時已經數過 10 條指令（0–9），所以 END = 10",
              "這一遍沒有任何輸出，唯一的成果是符號表"])

# ---------- 07 第二遍 ----------
p = [T(20, 34, "讀到", "b"), T(160, 34, "查符號表", "b"), T(478, 34, "下個空位", "b")]
st = [("@3", "是數字，不必查", "→ 3", "16", "blue", 0), ("@n", "沒有！新增 n = 16", "", "17", "mint", 1),
      ("@n", "有，n = 16", "", "17", "blue", 0), ("@END", "有，END = 10", "", "17", "blue", 0),
      ("@LOOP", "有，LOOP = 4", "", "17", "blue", 0)]
for i, (s, t, _, n, f, new) in enumerate(st):
    y = 50 + i * 62
    p += [box(14, y, 124, 48, s, f, "mono b"), arrow(142, y + 24, 178, y + 24, "thin"),
          (R(190, y, 258, 48, "mint") if new else ""), T(204, y + 33, t, "b" if new else ""),
          box(490, y, 80, 48, n, "mint" if new else "white", "mono b")]
p += [T(20, 390, "查完就輸出一行；C 指令不查這張表，直接翻", ""),
      T(20, 428, "讀到 (LOOP)、(END) 就略過，不輸出", "muted")]
svg("07", p)
card("07-pass-two", stage="細節", title="第二遍：查表並翻譯", highlight="第二遍",
     subtitle="像拿著目錄從頭翻譯，遇到沒見過的人就發一個新櫃號",
     life={"emoji": "✍️🗄️", "lines": ["章名：查目錄就有", "沒見過的名字是新人", "從 16 號櫃開始發"],
           "lookup": {"title": "0–15 號櫃", "rows": ["保留給 R0–R15"]}},
     tech="07.svg",
     body=["重新從頭讀，這次每條指令都輸出一行。名字**查不到就一定是變數**，",
           "因為預定義符號和所有標籤都已經在表裡了。"],
     example=["第一次遇到 `@n`：新增 n = 16；第二次遇到 `@n`：直接得到 16",
              "如果還有第二個變數，會依出現順序配到 17"])

# ---------- 08 陷阱 ----------
def row(name, first, result, ok):
    c = "mint" if ok else "apricot"
    svg(name, [box(8, 14, 92, 46, "@END", "blue", "mono b"), arrow(104, 37, 140, 37),
               T(150, 46, first), arrow(54, 64, 54, 96),
               box(8, 104, 92, 46, result, c, "mono b"),
               T(116, 136, "跳到 ROM[10]，停在迴圈" if ok else "跳到 ROM[17]，那裡沒程式", "b")], 470, 160)

row("08a", "沒看過，當成變數 17", "@17", False)
row("08b", "表裡已有 END = 10", "@10", True)
card("08-one-pass-trap", type="compare", stage="陷阱", title="掃一遍不就好了？", highlight="一遍",
     subtitle="問題在於：標籤可以先使用，後面才宣告",
     life={"items": [
         {"emoji": "😵", "name": "只掃一遍", "color": "apricot", "line": "「見結局章」在哪？"},
         {"emoji": "🧭", "name": "掃兩遍", "color": "mint", "line": "目錄寫著第 10 句"}]},
     rows=[{"name": "一遍", "color": "apricot", "tech": "08a.svg"},
           {"name": "兩遍", "color": "mint", "tech": "08b.svg"}],
     body=["`@END` 在位址 6 就用到，`(END)` 卻在更後面。只掃一遍時，組譯器分不出 END 是標籤還是變數，猜錯就跳錯地方。",
           "先掃一遍找齊標籤，就不用猜了。"],
     example=["Count.asm 的指令只到位址 11，ROM[17] 沒有程式",
              "`n` 已經用掉 16，所以被誤認的 END 會配到 17"])

# ---------- 09 實戰 ----------
CMD = "grep '^  ' Count.asm | paste Count.hack - | nl -v0 -w2"
lines = subprocess.run(["bash", "-c", CMD], cwd=OUT, capture_output=True, text=True, check=True).stdout
lines = [x.expandtabs(4) for x in lines.splitlines()]
marks = {0: 1, 2: 2, 5: 3, 6: 4}
card("09-real-output", type="terminal", stage="實戰", title="真的跑一次官方組譯器", highlight="官方組譯器",
     subtitle="把產生的 Count.hack 和原始指令並排，左邊是位址",
     command=CMD,
     output=[{"text": b, **({"mark": marks[i], "hl": True} if i in marks else {})}
             for i, b in enumerate(lines)],
     notes=[{"mark": 1, "title": "@3", "lines": ["數字 3 直接轉二進位"]},
            {"mark": 2, "title": "@n → 16", "lines": ["第二遍才配到的變數位址"]},
            {"mark": 3, "title": "MD=M-1", "lines": ["111 開頭，是 C 指令"]},
            {"mark": 4, "title": "@END → 10", "lines": ["第一遍就記好的標籤"]}],
     body=["這是對答案的標準：自己的組譯器要翻出**一模一樣的 12 行**。"])

# ---------- 10 總覽 ----------
card("10-overview", type="flow", stage="總覽", title="組譯器如何運作？", highlight="如何運作",
     subtitle="以 Count.asm 為例，從文字檔走到 0 和 1",
     steps=[
         {"icon": "📇", "action": "準備符號表", "result": "R0、KBD 等", "color": "purple"},
         {"icon": "🧹", "action": "去掉雜訊", "result": "去註解空白", "color": "white"},
         {"icon": "👀", "action": "第一遍", "result": "記下標籤", "color": "yellow"},
         {"icon": "📖", "action": "讀一條指令", "result": "第二遍開始", "color": "white"},
         {"icon": "🔍", "action": "若是 A 指令", "result": "查符號表", "color": "blue", "note": "沒有就新增"},
         {"icon": "✂️", "action": "若是 C 指令", "result": "拆三欄查表", "color": "apricot"},
         {"icon": "✍️", "action": "寫出一行", "result": "16 個字元", "color": "mint", "note": "還有 → 回 4"},
         {"icon": "💾", "action": "完成", "result": "12 行 Count.hack", "color": "mint"}],
     body=["**第一遍解決「標籤在哪」，第二遍才真正翻譯**。",
           "每條指令只走 5 或 6 其中一步，翻完就輸出一行。"],
     example=["16 行原始檔 → 12 條指令 → 12 行輸出",
              "放進 CPU 執行：RAM[16] 依序是 3、2、1、0，最後停在 END"])
