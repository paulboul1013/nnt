#!/usr/bin/env python3
"""產生「VM 翻譯器的程式設計」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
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
    d = {"type": "concept", "section": "VM 翻譯器", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")



def L(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}"/>'


# ---------- 01 直覺 ----------
p = [T(130, 34, "SimpleAdd.vm", "b mono", a="middle"), T(460, 34, "SimpleAdd.asm", "b mono", a="middle")]
p += [box(4, 56, 266, 56, "push constant 7", "blue"), arrow(276, 84, 314, 84)]
p += [R(324, 52, 300, 226, "purple")]
for i, (a, b) in enumerate([("// 推入 7", ""), ("@7", "D=A"), ("@SP", "A=M"), ("M=D", "@SP"), ("M=M+1", "")]):
    p += [T(338, 88 + i * 43, a, "mono muted" if i == 0 else "mono", 26)]
    if b: p += [T(486, 88 + i * 43, b, "mono", 26)]
p += [box(4, 300, 266, 56, "push constant 8", "blue"), arrow(276, 328, 314, 328), box(324, 300, 300, 56, "又是一段 7 條", "purple", "")]
p += [box(4, 380, 266, 56, "add", "blue"), arrow(276, 408, 314, 408), box(324, 380, 300, 56, "另一段，你來設計", "purple", "")]
p += [T(10, 484, "一條 VM 指令，展開成好幾條組合語言", "b")]
svg("01", p, 628, 500)
card("01-translator", stage="直覺", title="VM 翻譯器在做什麼", highlight="VM 翻譯器",
     subtitle="像把菜單口令展開成廚房逐步動作的口譯員",
     life={"emoji": "🗣️👩‍🍳", "lines": ["口令：「一份蛋餅！」", "口譯員展開成動作", "拿鍋、倒油、下餅皮"],
           "lookup": {"title": "口譯員不做的事", "rows": ["自己下廚"]}},
     tech="01.svg",
     body=["**VM 翻譯器**讀進 `.vm` 文字檔，寫出 `.asm` 文字檔，自己**不執行**任何 VM 指令。",
           "Hack 沒有「推入堆疊」這種指令，所以要展開成多條基本動作。"],
     example=["`push constant 7` 照官方投影片的寫法，展開成 7 條指令",
              "`//` 開頭的註解不算指令，只是方便人除錯"])

# ---------- 02 比較 ----------
a = [box(6, 8, 128, 46, "D=A", "purple"), arrow(138, 31, 176, 31), box(186, 8, 278, 46, "1110110000010000", "white", "mono", 26),
     T(6, 98, "一條 → 一行", "b"), T(6, 144, "要掃兩遍，要符號表", "")]
svg("02a", a, 470, 160)
b = [box(6, 8, 88, 46, "add", "blue"), arrow(98, 31, 136, 31)]
for i in range(5):
    b += [R(146 + i * 64, 8, 54, 46, "purple", 6)]
b += [T(6, 98, "一條 → 好幾條", "b"), T(6, 144, "掃一遍就好，不用符號表", "")]
svg("02b", b, 470, 160)
card("02-vs-assembler", type="compare", stage="機制", title="和 p6 組譯器差在哪？", highlight="差在哪",
     subtitle="都是讀文字、寫文字，難的地方卻不同",
     life={"items": [{"emoji": "📖", "name": "查字典", "color": "purple", "line": "一個字換一個字"},
                     {"emoji": "🗣️", "name": "口譯", "color": "blue", "line": "一句展開成步驟"}]},
     rows=[{"name": "組譯器", "color": "purple", "tech": "02a.svg"}, {"name": "翻譯器", "color": "blue", "tech": "02b.svg"}],
     body=["組譯器難在**查位址**：標籤可能先使用、後宣告。翻譯器難在**設計組合語言**。",
           "翻譯器只要寫出符號名稱，位址留給組譯器去算。"],
     example=["翻譯器寫 `@LCL`、`@StaticTest.3`，不必知道它們是幾號",
              "這些名字由後面的組譯器換成數字，p6 已經做好了"])

# ---------- 03 三個模組 ----------
p = [box(184, 10, 260, 60, "主程式", "yellow", "b", 28), T(350, 112, "迴圈：一次一條", "muted", a="middle"),
     R(10, 190, 250, 150, "blue"), T(135, 230, "Parser", "mono b", 28, "middle"), T(135, 272, "讀 .vm，拆指令", "", a="middle"), T(135, 314, "只看語法", "b", a="middle"),
     R(368, 190, 250, 150, "purple"), T(493, 230, "CodeWriter", "mono b", 28, "middle"), T(493, 272, "產生組合語言", "", a="middle"), T(493, 314, "懂語意和映射", "b", a="middle")]
p += ['<path d="M180 40 H80 V180" class="line" marker-end="url(#arrow)"/>', T(66, 110, "① 問", "b", a="end"),
      '<path d="M230 186 V78" class="line thin dash" marker-end="url(#arrow)"/>', T(246, 160, "② 答：類型、參數", ""),
      '<path d="M448 40 H548 V180" class="line" marker-end="url(#arrow)"/>', T(562, 110, "③寫", "b")]
p += [arrow(135, 392, 135, 346), box(20, 396, 230, 42, "Xxx.vm", "white"), arrow(493, 344, 493, 388), box(378, 396, 230, 42, "Xxx.asm", "white")]
svg("03", p)
card("03-modules", stage="機制", title="三個模組，各管一件事", highlight="三個模組",
     subtitle="像餐廳的領班、聽單員和寫步驟的人",
     life={"emoji": "👂🤵", "lines": ["聽單員拆解口令", "領班決定交給誰", "寫手寫下動作步驟"],
           "lookup": {"title": "互不插手", "rows": ["聽單員不懂做菜"]}},
     tech="03.svg",
     body=["**Parser** 管輸入，**CodeWriter** 管輸出，兩邊互不認識，由**主程式**居中傳話。",
           "這樣改輸出時不會弄壞輸入，到 p8 也只要各自加東西。"],
     example=["主程式問 Parser：類型？區段？位移？得到 `C_PUSH`、`local`、`2`",
              "再呼叫 CodeWriter：`writePushPop(C_PUSH, \"local\", 2)`"])

# ---------- 04 Parser ----------
p = [box(10, 8, 608, 52, "", "cream"), T(26, 43, "    push local 2  // 取值 \\r\\n", "mono").replace("<text", '<text xml:space="preserve"'),
     arrow(60, 64, 60, 100), T(82, 94, "砍掉 // 之後的字，再去頭去尾", "muted"),
     box(10, 108, 240, 48, "push local 2", "white"), arrow(60, 160, 60, 196), T(82, 190, "依空白切開", "muted")]
for x, w, s, c in [(10, 130, "push", "blue"), (230, 130, "local", "mint"), (450, 130, "2", "yellow")]:
    p += [box(x, 204, w, 50, s, c, "mono b"), arrow(x + 65, 258, x + 65, 300)]
p += [T(10, 336, "commandType", "mono b", 26), T(10, 374, "C_PUSH", "mono", 26),
      T(230, 336, "arg1", "mono b", 26), T(230, 374, '"local"', "mono", 26), T(376, 374, "字串", "muted"),
      T(450, 336, "arg2", "mono b", 26), T(450, 374, "2", "mono", 26), T(486, 374, "整數", "muted"),
      T(10, 426, "Parser 不知道 local 在 RAM 的哪裡，也不必知道", "b")]
svg("04", p)
card("04-parser", stage="細節", title="Parser：只拆字，不管意思", highlight="只拆字",
     subtitle="像聽單員把口令拆成三格，不必會做菜",
     life={"emoji": "👂📝", "lines": ["口令夾著雜談", "先劃掉雜談", "剩下的填進三格"],
           "lookup": {"title": "單子上的三格", "rows": ["動作", "哪一櫃", "第幾格"]}},
     tech="04.svg",
     body=["Parser 先清掉註解和空白，再把一行拆成最多三個詞，由三個函式分別回答。",
           "它只管**語法**；意思（語意）交給 CodeWriter。"],
     example=["`add` 只有一個詞：類型是 `C_ARITHMETIC`，`arg1` 就回傳 `\"add\"`",
              "`add` 沒有第二個參數，所以不可以呼叫 `arg2`"])

# ---------- 05 writePushPop ----------
p = [box(150, 4, 328, 50, "writePushPop", "purple", "mono b"), T(314, 88, "看 segment 是哪一種", "muted", a="middle")]
rows = [("constant", "", "值就是 i", "white", "17"), ("local argument", "this that", "指標的值 + i", "mint", "300+2"),
        ("temp", "pointer", "固定位址", "apricot", "5+6=11"), ("static", "", "符號 檔名.i", "apricot", "Xxx.3")]
for i, (a1, a2, how, c, eg) in enumerate(rows):
    y = 102 + i * 82
    p += [R(10, y, 246, 74, c)]
    if a2:
        p += [T(133, y + 32, a1, "mono", 26, "middle"), T(133, y + 63, a2, "mono", 26, "middle")]
    else:
        p += [T(133, y + 46, a1, "mono", 26, "middle")]
    p += [arrow(260, y + 37, 286, y + 37, "thin"), T(304, y + 46, how, "b"), T(622, y + 46, eg, "mono", 26, "end")]
p += [box(10, 440, 608, 52, "push 最後都一樣：D 推入堆疊，SP 加 1", "yellow", "")]
svg("05", p, 628, 500)
card("05-push-pop", stage="細節", title="writePushPop：分四種情況", highlight="四種情況",
     subtitle="像問路：先分清楚是哪一種門牌",
     life={"emoji": "🗄️🔑", "lines": ["有的直接給你東西", "有的要先查起點", "有的門牌永遠不變"],
           "lookup": {"title": "共同動作", "rows": ["拿到後疊上盤子"]}},
     tech="05.svg",
     body=["八個區段不用寫八份。差別只在**怎麼找到那一格**，其餘動作全部共用。",
           "`pop` 也分這幾類，只是沒有 `constant`：常數沒有地方可存。"],
     example=["LCL = 300 時，`local 2` 是 RAM[302]；LCL 改成 500，就變成 RAM[502]",
              "`temp 6` 永遠是 RAM[11]，不受任何指標影響"])

# ---------- 06 writeArithmetic ----------
p = []
for i, (nm, ops, c, d1, d2) in enumerate([("二元", "add sub and or", "blue", "取出兩個值", "放回一個，SP 減 1"),
                                       ("一元", "neg not", "blue", "只動頂端的值", "原地改寫，SP 不變"),
                                       ("比較", "eq gt lt", "blue", "取出兩個值", "放回 -1 或 0，SP 減 1")]):
    y = 6 + i * 124
    p += [R(10, y, 608, 112, "white"), box(22, y + 12, 86, 88, nm, c, "b", 28), T(126, y + 46, ops, "mono b"),
          T(126, y + 90, d1, "muted"), arrow(298, y + 80, 328, y + 80, "thin"), T(340, y + 90, d2, "")]
p += [box(10, 384, 608, 50, "同一類只換一個運算或跳躍條件", "yellow", "b")]
svg("06", p)
card("06-arithmetic", stage="細節", title="writeArithmetic：九個變三類", highlight="三類",
     subtitle="像三份食譜，換掉主料就是另一道菜",
     life={"emoji": "📋🍳", "lines": ["炒青菜的步驟固定", "換高麗菜還是菠菜", "步驟完全一樣"],
           "lookup": {"title": "三份食譜", "rows": ["做出九道菜"]}},
     tech="06.svg",
     body=["九個運算指令只需要**三個樣板**，每個樣板留一格空白給運算子。",
           "比較類還要跳躍，所以會產生標籤，是最容易出錯的一類。"],
     example=["二元：7 和 8 在頂端，`add` 之後只剩 15，SP 從 258 變 257",
              "一元：`neg` 把頂端的 15 改成 -15，SP 還是 257"])

# ---------- 07 標籤計數器 ----------
a = [box(6, 4, 92, 44, "eq", "blue"), arrow(102, 26, 134, 26), box(144, 4, 130, 44, "(TRUE)", "purple"),
     box(6, 56, 92, 44, "lt", "blue"), arrow(102, 78, 134, 78), box(144, 56, 130, 44, "(TRUE)", "purple"),
     T(290, 62, "名字撞在一起", "b"), T(6, 144, "eq 一跳，跳到別人的標籤", "")]
svg("07a", a, 470, 160)
b = [box(6, 4, 92, 44, "eq", "blue"), arrow(102, 26, 134, 26), box(144, 4, 150, 44, "(TRUE_0)", "purple"),
     box(6, 56, 92, 44, "lt", "blue"), arrow(102, 78, 134, 78), box(144, 56, 150, 44, "(TRUE_1)", "purple"),
     T(310, 62, "各跳各的", "b"), T(6, 144, "每產生一次比較，計數器加 1", "")]
svg("07b", b, 470, 160)
card("07-label-counter", type="compare", stage="陷阱", title="標籤名稱可以寫死嗎？", highlight="寫死",
     subtitle="SimpleAdd 測不出來，到 StackTest 才出事",
     life={"items": [{"emoji": "😵", "name": "寫死名稱", "color": "apricot", "line": "兩間都叫「會議室」"},
                     {"emoji": "🔢", "name": "加上編號", "color": "mint", "line": "會議室 0、會議室 1"}]},
     rows=[{"name": "寫死", "color": "apricot", "tech": "07a.svg"}, {"name": "編號", "color": "mint", "tech": "07b.svg"}],
     body=["StackTest 有 9 個比較指令，每個都要自己的標籤。CodeWriter 要留一個**計數器**，整個檔案共用，不歸零。"],
     example=["實測：標籤全部同名時，第一個 `eq` 就跳到最後一個標籤",
              "結果 SP 停在 258，正確答案是 266，比較失敗"])

# ---------- 08 static 檔名 ----------
p = [T(10, 30, "命令列給的路徑", "b"), box(10, 44, 608, 54, "", "cream"),
     f'<text x="26" y="80" font-size="28" class="mono"><tspan class="faint">/home/me/</tspan><tspan class="b">StaticTest</tspan><tspan class="faint">.vm</tspan></text>',
     arrow(110, 102, 110, 150), T(132, 136, "去掉資料夾，再去掉副檔名", "muted"),
     box(10, 158, 230, 54, "StaticTest", "yellow", "mono b", 28),
     T(258, 194, "＋", "b", 30), box(304, 158, 60, 54, ".", "white", "mono b", 28), T(380, 194, "＋", "b", 30), box(426, 158, 60, 54, "3", "yellow", "mono b", 28),
     arrow(125, 216, 125, 264), T(147, 250, "接成組合語言的符號", "muted"),
     box(10, 272, 300, 56, "@StaticTest.3", "purple", "mono b", 28),
     arrow(316, 300, 372, 300), T(386, 296, "交給組譯器", "b"), T(386, 332, "從 RAM[16] 起配", ""),
     L(10, 356, 618, 356, "thin dash"), T(10, 392, "忘了去掉資料夾：", "b"), T(228, 392, "@/home/me/StaticTest.3", "mono", 26),
     T(10, 432, "CPU 模擬器載入時就報錯", "muted")]
svg("08", p)
card("08-static-name", stage="細節", title="static 要用到檔名", highlight="檔名",
     subtitle="像在置物櫃貼上部門名，別部門就不會拿錯",
     life={"emoji": "🏷️🗄️", "lines": ["櫃子貼「業務部 3」", "會計部也有 3 號", "名字不同就不會混"],
           "lookup": {"title": "只寫部門名", "rows": ["不必寫整段地址"]}},
     tech="08.svg",
     body=["`static i` 翻成符號 `Xxx.i`，`Xxx` 是**不含路徑、不含副檔名**的檔名。",
           "所以 CodeWriter 必須知道輸入檔叫什麼，官方 API 卻沒寫怎麼給它。"],
     example=["`StaticTest.vm` 裡的 `pop static 3` → 符號 `StaticTest.3`",
              "實測：帶著路徑時，錯誤訊息是 `'home' is found`"])

# ---------- 09 開發順序 ----------
card("09-build-order", type="flow", stage="實戰", title="先做什麼，再做什麼？", highlight="先做什麼",
     subtitle="每做完一小步，就用一支官方測試確認",
     steps=[{"icon": "📝", "action": "紙上推演", "result": "畫 RAM 追蹤", "color": "white"},
            {"icon": "➕", "action": "常數與 add", "result": "過 SimpleAdd", "color": "blue"},
            {"icon": "🧮", "action": "其餘 8 運算", "result": "過 StackTest", "color": "blue"},
            {"icon": "🗄️", "action": "四個基底型", "result": "local 等", "color": "mint"},
            {"icon": "📦", "action": "加上 temp", "result": "過 BasicTest", "color": "apricot"},
            {"icon": "👉", "action": "加 pointer", "result": "過 PointerTest", "color": "apricot"},
            {"icon": "🏷️", "action": "加 static", "result": "過 StaticTest", "color": "apricot"},
            {"icon": "💾", "action": "留一份備份", "result": "再開始 p8", "color": "yellow"}],
     body=["第 2、3 步是官方的 **Stage I**，第 4 到 7 步是 **Stage II**。",
           "每次只加一點，出錯時就知道該看哪裡。"],
     example=["BasicTest 會用到 `temp 6`，只做完第 4 步還不會過",
              "`temp` 提早做完再跑 BasicTest，順序才接得上"])

# ---------- 10 總覽 ----------
card("10-overview", type="flow", stage="總覽", title="push local 2 走過哪些地方？", highlight="push local 2",
     subtitle="從 .vm 的一行字，到 .asm 的一段指令",
     steps=[{"icon": "❓", "action": "還有嗎？", "result": "沒有就到 8", "color": "blue"},
            {"icon": "📖", "action": "讀進來", "result": "advance", "color": "blue"},
            {"icon": "🧹", "action": "清理並切開", "result": "得到三個詞", "color": "blue"},
            {"icon": "🔎", "action": "問類型", "result": "C_PUSH", "color": "blue"},
            {"icon": "📨", "action": "取參數", "result": "local 和 2", "color": "blue"},
            {"icon": "🚦", "action": "派工", "result": "writePushPop", "color": "yellow"},
            {"icon": "✍️", "action": "寫出一段", "result": "寫完回到 1", "color": "purple"},
            {"icon": "💾", "action": "關閉檔案", "result": "Xxx.asm", "color": "purple"}],
     body=["藍色是 **Parser**，黃色是**主程式**，紫色是 **CodeWriter**。",
           "只有 CodeWriter 知道 `local` 要從 LCL 找起。"],
     example=["LCL = 300 時，這段輸出執行後會把 RAM[302] 的值推入堆疊",
              "翻譯時看不到 300：那是**執行時**才存在的值"])
