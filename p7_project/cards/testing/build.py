#!/usr/bin/env python3
"""產生「工具與測試」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440


def T(x, y, s, cls="", size=26, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}">{escape(s)}</text>'


def R(x, y, w, h, fill="white", rx=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill}"/>'


def box(x, y, w, h, s, fill="white", cls="mono", size=26):
    return R(x, y, w, h, fill) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "工具與測試", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 兩台模擬器 ----------
def emu(name, src, fill, how, check):
    svg(name, [box(6, 10, 226, 46, src, fill, "mono b"), arrow(236, 33, 270, 33), T(280, 42, how),
               arrow(80, 60, 80, 96), T(6, 136, check, "b")], 470, 160)


emu("01a", "SimpleAdd.vm", "blue", "直接執行", "看懂：這支程式該做什麼")
emu("01b", "SimpleAdd.asm", "purple", "執行翻譯結果", "驗收：翻譯器翻對了沒")
card("01-two-emulators", type="compare", stage="直覺", title="兩台模擬器，分工不同", highlight="兩台模擬器",
     subtitle="一台示範正確答案，一台替你的翻譯打分數",
     life={"items": [{"emoji": "👩‍🍳", "name": "主廚示範", "color": "blue", "line": "照菜單口令做一次"},
                     {"emoji": "🧑‍⚖️", "name": "試菜評審", "color": "purple", "line": "照你的譯本做一次"}]},
     rows=[{"name": "VM", "color": "blue", "tech": "01a.svg"}, {"name": "CPU", "color": "purple", "tech": "01b.svg"}],
     body=["**VM 模擬器**不需要你的翻譯器，先用它看懂每條指令怎麼改 RAM。",
           "**CPU 模擬器**才會執行你翻出來的 `.asm`，它的比對結果就是成績。"],
     example=["SimpleAdd：VM 模擬器走 3 步 `vmstep`，CPU 模擬器給 60 次 `ticktock`",
              "兩邊最後都要是 RAM[0] = 257、RAM[256] = 15"])

# ---------- 02 畫面 ----------
p = [R(6, 8, 292, 148, "white"), T(18, 38, "VM 指令", "b"), T(18, 76, "pop argument 2", "mono"),
     '<rect x="8" y="86" width="288" height="36" class="f-yellow"/>', T(18, 112, "pop argument 1", "mono b"),
     T(18, 147, "push constant 36", "mono"),
     R(6, 170, 292, 186, "white"), T(18, 200, "VM 結構", "b"),
     T(18, 240, "堆疊"), box(150, 212, 130, 38, "21", "blue"),
     T(18, 288, "local"), box(150, 260, 130, 38, "10", "mint"),
     T(18, 336, "argument"), box(150, 308, 130, 38, "0 0 22", "mint"),
     R(318, 8, 302, 348, "white"), T(330, 38, "主機 RAM", "b")]
for i, (a, n, v, c) in enumerate([("0", "SP", "257", "yellow"), ("1", "LCL", "300", "mint"), ("2", "ARG", "400", "mint"),
                                  ("256", "", "21", "blue"), ("257", "", "22", "cream")]):
    y = 54 + i * 58
    p += [T(384, y + 33, a, "mono", a="end"), box(396, y, 96, 46, v, c, "mono b")]
    if n:
        p.append(T(504, y + 33, n, "mono"))
p += [T(504, 261, "頂端"), T(504, 319, "SP 指這格", "muted sm", 22),
      T(152, 398, "抽象：程式看到的", "b", a="middle"), T(469, 398, "實作：真正存在哪", "b", a="middle"),
      T(6, 434, "黃色那行是下一條要執行的指令", "muted")]
svg("02", p)
card("02-emulator-screen", stage="機制", title="VM 模擬器的畫面怎麼看", highlight="怎麼看",
     subtitle="像同時看點菜單和廚房監視器",
     life={"emoji": "🧾📹", "lines": ["左邊：現在做到哪一道", "右邊：廚房櫃子的變化", "每走一步，兩邊都看"],
           "lookup": {"title": "重點", "rows": ["右邊就是你的", "asm 要做出的效果"]}},
     tech="02.svg",
     body=["左半是**抽象**：指令、堆疊、區段。右半是**實作**：同一份資料在 RAM 的哪裡。",
           "一次走一步，記下右半哪幾格變了，那就是你的 `.asm` 要做到的事。"],
     example=["這是 BasicTest 剛做完 `pop argument 2` 的畫面（投影片 p43）",
              "RAM[257] 還留著 22，但 SP = 257，所以它已經不在堆疊裡"])

# ---------- 03 腳本 ----------
p = []
for i, (c, n, f) in enumerate([("load  BasicTest.asm", "載入程式", "purple"), ("output-file  compare-to", "結果檔、標準答案", "white"),
                               ("set RAM[0] 256", "初始化 SP 和基底", "yellow"), ("repeat 600 {ticktock;}", "固定跑 600 週期", "apricot"),
                               ("output-list RAM[256]…", "選出要看的格子", "white"), ("output;", "寫一列，立刻比對", "mint")]):
    y = 8 + i * 64
    p += [box(6, y, 372, 50, c, f, "mono b"), T(392, y + 34, n)]
    if i < 5:
        p.append(arrow(190, y + 52, 190, y + 63, "thin").replace(' marker-end="url(#arrow)"', ""))
p += [T(6, 424, "VM 模擬器版：載入 .vm，改用 vmstep", "muted")]
svg("03", p)
card("03-test-script", stage="機制", title="測試腳本在做什麼", highlight="測試腳本",
     subtitle="像考官手上的流程表：擺好桌子、開始、收卷、對答案",
     life={"emoji": "📋⏱️", "lines": ["先把考場布置好", "計時開始作答", "時間到，收卷對答案"],
           "lookup": {"title": "考官只看", "rows": ["指定的那幾題"]}},
     tech="03.svg",
     body=["`.tst` 替你做好三件事：**初始化指標、推動時脈、比對答案**。",
           "所以 p7 的翻譯器不用寫啟動碼，只要翻譯 VM 指令。"],
     example=["BasicTest 設 SP = 256、LCL = 300、ARG = 400、THIS = 3000、THAT = 3010",
              "最後只比對 8 格 RAM，其他格子錯了它不會知道"])

# ---------- 04 沒初始化 ----------
def initrow(name, cells, note):
    q = []
    for i, (a, v, c) in enumerate(cells):
        x = 6 + i * 156
        q += [T(x + 70, 32, a, "mono", a="middle"), box(x, 44, 140, 50, v, c, "mono b")]
    svg(name, q + [T(6, 136, note, "b")], 470, 160)


initrow("04a", [("RAM[0]", "257", "yellow"), ("RAM[256]", "15", "blue"), ("RAM[257]", "8", "cream")], "堆疊住在 256 起，答案正確")
initrow("04b", [("RAM[0]", "8", "yellow"), ("RAM[7]", "8", "blue"), ("RAM[256]", "0", "cream")], "堆疊蓋掉 SP 自己，7 不見了")
card("04-no-init", type="compare", stage="陷阱", title="不設 SP，直接跑會怎樣？", highlight="不設 SP",
     subtitle="同一份 SimpleAdd.asm，只差腳本有沒有先設 RAM[0]",
     life={"items": [{"emoji": "🏷️", "name": "有便條", "color": "mint", "line": "從 256 號空位開始放"},
                     {"emoji": "🌀", "name": "沒便條", "color": "apricot", "line": "盤子壓在便條上"}]},
     rows=[{"name": "有設", "color": "mint", "tech": "04a.svg"}, {"name": "沒設", "color": "apricot", "tech": "04b.svg"}],
     body=["SP 是 0 時，`push constant 7` 會把 7 寫進 RAM[0]，也就是**SP 自己的格子**，接著 SP 再加 1 變成 8。",
           "7 就這樣被蓋掉，後面全部跟著錯。"],
     example=["接著 push 8：RAM[8] = 8，SP = 9；add 算的是 RAM[7] + 8 = 0 + 8",
              "自己寫腳本時，第一件事就是 `set RAM[0] 256`"])

# ---------- 05 BasicTest ----------
p = [T(6, 32, "先 pop：每個值放到哪", "b")]
for i, (a, v, c) in enumerate([("300", "10", "mint"), ("401", "21", "mint"), ("402", "22", "mint"), ("3006", "36", "mint"),
                               ("3012", "42", "mint"), ("3015", "45", "mint"), ("11", "510", "apricot")]):
    x = 6 + i * 88
    p += [T(x + 41, 72, a, "mono sm", 22, "middle"), box(x, 82, 82, 48, v, c, "mono b")]
p += [T(6, 174, "再 push 回來計算：", "b")]
for i, (e, r, n) in enumerate([("10 + 45", "55", "local 0、that 5"), ("55 - 21", "34", "argument 1"),
                               ("34 - 72", "-38", "this 6 + this 6"), ("-38 + 510", "472", "temp 6")]):
    y = 188 + i * 62
    p += [T(6, y + 34, e, "mono"), arrow(160, y + 25, 200, y + 25), box(212, y, 100, 50, r, "yellow" if i == 3 else "blue", "mono b"),
          T(330, y + 34, n, "muted")]
svg("05", p)
card("05-basic-test", stage="實戰", title="BasicTest 的 472 怎麼來", highlight="472",
     subtitle="先把值放進各區段的櫃子，再一個個拿出來算",
     life={"emoji": "🗄️🧮", "lines": ["7 個值放進 7 格", "照門牌再拿出來", "算到最後只剩一個"],
           "lookup": {"title": "放錯一格", "rows": ["不是總和錯", "就是那一格錯"]}},
     tech="05.svg",
     body=["前 14 條指令把 7 個值存進五個區段，後 11 條把它們取回來算。",
           "`argument 2` 和 `that 2` 沒有參與計算，所以腳本另外直接檢查那兩格。"],
     example=["25 條指令做完：RAM[256] = 472，SP 回到 257",
              "把 sub 的兩個數弄反，會得到 616（實測）"])

# ---------- 06 cycle ----------
def bar(y, label, a, b, la, lb, cb):
    s = 8.2
    q = [T(6, y, label, "b"), box(6, y + 14, a * s, 50, la, "purple", "b")]
    if b:
        q.append(box(6 + a * s, y + 14, b * s, 50, lb, cb, ""))
    return q


p = bar(34, "正常：19 條指令", 19, 41, "程式", "空 ROM，什麼都不變", "cream")
p += bar(152, "太肥：62 條指令", 60, 0, "跑了 60 個週期，答案還沒寫進去", "", "")
p += ['<line x1="498" y1="22" x2="498" y2="250" class="line dash"/>', T(508, 70, "repeat 60", "b sm", 22), T(508, 98, "到此為止", "sm", 22),
      T(508, 210, "還差 2 條", "b sm", 22),
      T(6, 284, "各測試平均每條 VM 指令可用的週期", "b")]
for i, (n, v) in enumerate([("Simple", "20"), ("Stack", "26"), ("Basic", "24"), ("Pointer", "30"), ("Static", "18")]):
    x = 6 + i * 124
    p += [box(x, 302, 114, 50, v, "yellow" if v == "18" else "white", "mono b"), T(x + 57, 386, n, "", 26, "middle")]
p += [T(6, 428, "StaticTest 最緊：200 ÷ 11 ≈ 18", "muted")]
svg("06", p)
card("06-cycle-budget", stage="陷阱", title="repeat 的次數是時間上限", highlight="時間上限",
     subtitle="像考試鈴響就收卷，沒寫完的題目算錯",
     life={"emoji": "⏰📝", "lines": ["早寫完：坐著等鈴響", "寫太慢：答案沒寫上去", "時間不會因你延長"],
           "lookup": {"title": "一個週期", "rows": ["做一條 Hack 指令"]}},
     tech="06.svg",
     body=["早跑完沒關係：PC 繼續走過空的 ROM，A、D、RAM 都不變。",
           "每條 VM 指令翻得太長才有事，程式會**還沒跑完就被比對**。"],
     example=["實測：前面塞 43 條空指令，湊成 62 條，RAM[256] 停在 7，比對失敗",
              "官方公開的 `push constant i` 是 7 條 Hack 指令，離上限很遠"])

# ---------- 07 static ----------
def srow(name, cells, note):
    q = []
    for i, (a, v, n) in enumerate(cells):
        x = 6 + i * 156
        q += [T(x + 70, 30, a, "mono", a="middle"), box(x, 40, 140, 46, v, "apricot", "mono b"),
              T(x + 70, 114, n, "muted sm", 22, "middle")]
    svg(name, q + [T(6, 152, note, "b")], 470, 160)


srow("07a", [("RAM[17]", "111", "static 1"), ("RAM[19]", "333", "static 3"), ("RAM[24]", "888", "static 8")], "位置 = 16 + i")
srow("07b", [("RAM[16]", "888", "static 8"), ("RAM[17]", "333", "static 3"), ("RAM[18]", "111", "static 1")], "位置 = 出現的先後")
card("07-static-address", type="compare", stage="陷阱", title="static 位址不同，不是錯", highlight="不是錯",
     subtitle="StaticTest 在兩台模擬器的 RAM 長得不一樣",
     life={"items": [{"emoji": "🔢", "name": "照編號", "color": "blue", "line": "8 號就放第 8 格"},
                     {"emoji": "🚶", "name": "照先後", "color": "purple", "line": "先到先放第一格"}]},
     rows=[{"name": "VM", "color": "blue", "tech": "07a.svg"}, {"name": "CPU", "color": "purple", "tech": "07b.svg"}],
     body=["翻譯器把 static 寫成有名字的**符號**，載入時從 RAM[16] 起照出現順序分配。程式先 `pop static 8`，所以它拿到 16。",
           "只要每個名字對到固定的一格，計算就正確。"],
     example=["兩邊都算 333 - 111 + 888，RAM[256] 都是 1110",
              "所以 StaticTest 只比對 RAM[256]，不比對 static 住在哪裡"])

# ---------- 08 全過不代表正確 ----------
p = [T(6, 32, "翻譯器 X：pop 時借用 RAM[5] 暫存", "b")]
for i, n in enumerate(["SimpleAdd", "StackTest", "BasicTest", "PointerTest", "StaticTest"]):
    x = 6 + (i % 3) * 208
    y = 48 + (i // 3) * 60
    p.append(box(x, y, 196, 48, n, "mint", "mono"))
p += [T(432, 141, "五支全過", "b"),
      '<line x1="6" y1="176" x2="620" y2="176" class="line thin dash"/>',
      T(6, 214, "補測：先 pop temp 0，再 pop local 2", "b"),
      T(148, 254, "RAM[5] = temp 0", "", a="start"), T(6, 302, "應該是"), box(148, 272, 110, 46, "10", "mint", "mono b"),
      T(6, 362, "翻譯器 X"), box(148, 332, 110, 46, "302", "apricot", "mono b"), arrow(264, 355, 306, 355),
      T(318, 350, "被暫存值蓋掉"), T(318, 384, "302 = 300 + 2", "mono"),
      T(6, 426, "借用 RAM[13]–RAM[15] 就不會踩到 temp", "muted")]
svg("08", p)
card("08-green-but-wrong", stage="陷阱", title="五支全過，也可能有錯", highlight="也可能有錯",
     subtitle="像考卷只出了幾題，沒考到的地方沒人知道",
     life={"emoji": "💯🕳️", "lines": ["考卷只出 92 題", "temp 只考了第 6 格", "沒考到的自己要練"],
           "lookup": {"title": "官方也說", "rows": ["這只是部分測試"]}},
     tech="08.svg",
     body=["五支測試合計 92 條指令，`temp` 只用過 `temp 6`，其他七格沒人檢查。",
           "**測試通過代表考過的地方對**，其餘要自己補測。"],
     example=["補測做法：temp 0–7 放 10–17，`pop local 2`，再檢查 RAM[5]–RAM[12]",
              "正確是 10 到 17 都還在，temp 0 + temp 7 = 27"])

# ---------- 09 失敗畫面 ----------
card("09-read-failure", type="terminal", stage="實戰", title="比對失敗時，先看 SP", highlight="先看 SP",
     subtitle="兩種故意改壞的翻譯器，各跑一次 SimpleAdd 的真實結果",
     command="tail -n 1 SimpleAdd.cmp push-bug.out pop-bug.out",
     output=["==> SimpleAdd.cmp <==", {"text": "|     257  |      15  |", "mark": 1}, "",
             "==> push-bug.out <==", {"text": "|     255  |       8  |", "mark": 2, "hl": True}, "",
             "==> pop-bug.out <==", {"text": "|     258  |      15  |", "mark": 3, "hl": True}],
     notes=[{"mark": 1, "title": "標準答案", "lines": ["左欄 RAM[0]，右欄 RAM[256]"]},
            {"mark": 2, "title": "push 忘記 SP++", "lines": ["推入兩次，SP 少了 2"]},
            {"mark": 3, "title": "pop 忘記 SP--", "lines": ["值剛好對，SP 卻多 1"]}],
     body=["先看 **RAM[0]**：它差多少，就是 SP 少做或多做了幾次加減。",
           "SP 正確之後再看值；只看 15 對不對，會漏掉第三種錯。"])

# ---------- 10 總覽 ----------
card("10-overview", type="flow", stage="總覽", title="每支測試怎麼走一遍？", highlight="走一遍",
     subtitle="一支過了再做下一支，順序照官方給的",
     steps=[{"icon": "📂", "action": "複製測試檔", "result": "不弄髒官方檔", "color": "white"},
            {"icon": "👩‍🍳", "action": "VM 模擬器", "result": "看正確行為", "color": "blue"},
            {"icon": "📝", "action": "記下變化", "result": "哪幾格變了", "color": "yellow"},
            {"icon": "🗣️", "action": "跑翻譯器", "result": "產生 .asm", "color": "purple"},
            {"icon": "👀", "action": "檢查 .asm", "result": "先抓明顯的錯", "color": "purple", "note": "有錯 → 回 4"},
            {"icon": "🧑‍⚖️", "action": "CPU 模擬器", "result": "跑 .tst 比對", "color": "apricot"},
            {"icon": "🔍", "action": "讀 .out", "result": "先 SP，再看值", "color": "yellow", "note": "失敗 → 回 4"},
            {"icon": "🧪", "action": "自己補測", "result": "官方沒考的", "color": "mint"}],
     body=["步驟 2、3 決定**你知不知道正確答案**，跳過它們，後面只能猜。",
           "步驟 7 看到 successfully，也只代表考過的地方正確。"],
     example=["SimpleAdd 成功的樣子：RAM[0] = 257、RAM[256] = 15",
              "五支都過之後，備份一份翻譯器，p8 要接著改"])
