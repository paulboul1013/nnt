#!/usr/bin/env python3
"""產生「語法分析」圖卡的 JSON 與 SVG，再用 draw-concept-cards 的 render.mjs 出圖。"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
W, H = 628, 440

# 固定配色：紫 = keyword、藍 = identifier、薄荷 = integerConstant、杏 = stringConstant、白 = symbol
#           奶油 = 文法規則（非終端符號）、黃 = 目前看到的位置或重點
# 主例貫穿全系列：while (count < 100) { let count = count + 1; }


def T(x, y, s, cls="", size=26, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{a}" xml:space="preserve">{escape(str(s))}</text>'


def R(x, y, w, h, fill="white", rx=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box f-{fill}"/>'


def box(x, y, w, h, s, fill="white", cls="mono b", size=26, rx=10):
    return R(x, y, w, h, fill, rx) + T(x + w / 2, y + h / 2 + size * 0.35, s, cls, size, "middle")


def arrow(x1, y1, x2, y2, cls=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}" marker-end="url(#arrow)"/>'


def line(x1, y1, x2, y2, cls="thin"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="line {cls}"/>'


KW = {"let", "while", "if", "do", "return"}


def kind(t):
    return "purple" if t in KW else "mint" if t.isdigit() else "blue" if t[0].isalpha() else "white"


def tw(t):
    return max(40, round(len(t) * 15.7 + 22))


def strip(x, y, toks, h=46, gap=8, fill=None):
    """一排 token；回傳 (圖形, 每格中心 x)。"""
    p, c = [], []
    for i, t in enumerate(toks):
        w = tw(t)
        p.append(box(x, y, w, h, t, fill(i) if fill else kind(t), "mono b", rx=6))
        c.append(x + w / 2)
        x += w + gap
    return p, c


def svg(name, parts, w=W, h=H):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n' + "\n".join(parts) + "\n</svg>\n")


def card(name, **kw):
    d = {"type": "concept", "section": "語法分析", **kw}
    (OUT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


# ---------- 01 位置 ----------
p = [box(51, 0, 170, 48, "Main.jack", "purple"), arrow(136, 52, 136, 92), T(236, 33, "一長串字元", "muted"),
     R(8, 96, 612, 176, "cream"), T(26, 132, "語法分析器（p10）", "b"),
     box(26, 156, 220, 60, "切字", "yellow", "b"), T(136, 252, "tokenizer", "mono muted", a="middle"),
     arrow(252, 186, 360, 186), T(304, 170, "token", "mono", 26, "middle"),
     box(368, 156, 234, 60, "看懂結構", "yellow", "b"), T(485, 252, "parser", "mono muted", a="middle"),
     arrow(300, 276, 190, 322), box(8, 330, 276, 56, "Main.xml", "mint"), T(146, 424, "p10 用它檢查對不對", "muted", a="middle"),
     arrow(400, 276, 462, 322, "dash"), box(344, 330, 276, 56, "Main.vm", "blue"), T(482, 424, "p11 才產生", "muted", a="middle")]
svg("01", p)
card("01-analyzer", stage="直覺", title="語法分析器：先看懂再翻譯", highlight="看懂", subtitle="像翻譯員：先弄懂句子結構，才動筆翻",
     life={"emoji": "📖🧑‍🏫", "lines": ["先把句子切成字", "再看誰是動詞、", "誰是受詞"],
           "lookup": {"title": "還沒開始翻", "rows": ["只是確認看懂了"]}},
     tech="01.svg",
     body=["p10 只做編譯器的前半段：讀進 `.jack`，把它的**結構**寫成 XML。",
           "XML 不是最後要的東西，而是用來證明「我真的看懂了」，方便單獨測試。"],
     example=["`Square.jack` 進去，`Square.xml` 出來，再跟官方答案比對",
              "p11 會留下看懂的部分，把「印 XML」換成「印 VM 指令」"])

# ---------- 02 切 token ----------
s, c = strip(56, 176, ["let", "count", "=", "count", "+", "1", ";"])
p = [T(8, 32, "原始碼：一長串字元", "b"), R(8, 48, 612, 54, "cream"), T(26, 84, "let count = count + 1;", "mono b"),
     T(392, 84, "// 加一", "mono faint"),
     arrow(314, 108, 314, 164), T(332, 146, "切開，丟掉空白和註解", "muted")] + s
p += [T(8, 278, "輸出：一個 token 一行", "b"),
      T(26, 322, "<keyword> let </keyword>", "mono"),
      T(26, 360, "<identifier> count </identifier>", "mono"),
      T(26, 398, "<symbol> = </symbol>", "mono"), T(26, 432, "…共 7 行", "muted")]
svg("02", p)
card("02-token", stage="直覺", title="Token：切到不能再切的字", highlight="Token", subtitle="像讀中文時，先在心裡把字詞斷開",
     life={"emoji": "✂️📜", "lines": ["「我明天去學校」", "切成四塊：", "我／明天／去／學校"],
           "lookup": {"title": "空白和眉批", "rows": ["不算字，丟掉"]}},
     tech="02.svg",
     body=["**Tokenizer** 把一長串字元切成 token，一次交出一個，並說明它是哪一類。",
           "後面的步驟只跟 token 打交道，再也不用煩惱空白、換行和註解。"],
     example=["`count` 是一個 token，不是五個字母",
              "`count+1` 沒有空白，也要切成三個：`count`、`+`、`1`"])

# ---------- 03 五種 token ----------
rows = [("keyword", "purple", "let  while  class", "固定 21 個，查表就知道"),
        ("symbol", "white", "{ } ( ) = + < ;", "固定 19 個，都是一個字元"),
        ("integerConstant", "mint", "0  100  32767", "全是數字，沒有負數"),
        ("stringConstant", "apricot", '"negative"', "雙引號包住，不能換行"),
        ("identifier", "blue", "count  Main  x1", "自己取的名字，不能數字開頭")]
p = []
for i, (n, c, ex, note) in enumerate(rows):
    y = 6 + i * 88
    p += [box(8, y + 8, 262, 56, n, c), T(290, y + 30, ex, "mono b"), T(290, y + 66, note, "muted")]
    if i < 4:
        p.append(line(8, y + 80, 620, y + 80, "thin dash"))
svg("03", p)
card("03-five-types", stage="機制", title="Token 只有五種", highlight="五種", subtitle="像國文課用五種顏色的筆標詞性",
     life={"emoji": "🖍️📚", "lines": ["看到「的」：查表", "看到「123」：數字", "看到引號：別人的話"],
           "lookup": {"title": "剩下沒見過的", "rows": ["就是人名、地名"]}},
     tech="03.svg",
     body=["多數時候，看**第一個字元**就能縮小範圍：數字、引號、符號，或是字母。",
           "字母開頭的要**先讀完整個字**再查表：是 keyword 還是自己取的名字。"],
     example=["`do` 是 keyword，`double` 卻是 identifier，不能只比對開頭",
              "五個英文名稱就是 XML 標籤名，大小寫要一模一樣"])

# ---------- 04 文法 ----------
names = ["'let'", "varName", "'='", "expression", "';'"]
ws = [104, 134, 70, 184, 70]
ok = ["let", "count", "=", "count + 1", ";"]
bad = ["let", "5", "=", "count", ";"]
p = [T(8, 32, "規則 letStatement", "b")]
x = 16
for i, (n, w) in enumerate(zip(names, ws)):
    p.append(box(x, 48, w, 52, n, "cream", "mono"))
    p.append(arrow(x + w / 2, 104, x + w / 2, 146, "thin"))
    f = kind(ok[i]) if i != 3 else "cream"
    p.append(box(x, 154, w, 52, ok[i], f))
    p.append(box(x, 266, w, 52, bad[i], "yellow" if i == 1 else kind(bad[i])))
    x += w + 10
p += [T(16, 240, "✓ 每格都對得上", "b"), T(16, 354, "✗ 5 是數字，不是名字", "b"),
      line(8, 376, 620, 376, "thin dash"),
      T(16, 422, "x*", "mono b"), T(56, 422, "可重複", "muted"), T(178, 422, "x?", "mono b"), T(218, 422, "可省略", "muted"),
      T(340, 422, "x | y", "mono b"), T(428, 422, "二選一", "muted")]
svg("04", p)
card("04-grammar", stage="機制", title="文法：一張句型規則表", highlight="句型規則表", subtitle="像造句練習的填空格，每格只能填對的詞性",
     life={"emoji": "📝✅", "lines": ["＿＿ 吃 ＿＿", "「狗吃骨頭」可以", "「吃狗跑」不行"],
           "lookup": {"title": "只看句型", "rows": ["不管狗愛不愛吃"]}},
     tech="04.svg",
     body=["有引號的要**一字不差**照寫；沒引號的，是另一條規則，要再往下查。",
           "規則能用到別條規則，甚至繞回自己，所以幾十條就能描述所有程式。"],
     example=["`while (g = 100) let x = x - rx; }` 不合文法：`)` 後面少了 `{`",
              "`let count = size;` 只要排法對就通過，變數有沒有宣告這裡不管"])

# ---------- 05 parse tree ----------
def rowboxes(cx, y, items, gap=6, h=46):
    """items = [(文字, 是否規則)]，以 cx 為中心排一排。"""
    wl = [(round(len(t) * 15 + 22) if r else max(36, round(len(t) * 15.7 + 20))) for t, r in items]
    x = cx - (sum(wl) + gap * (len(items) - 1)) / 2
    out, cs = [], []
    for (t, r), w in zip(items, wl):
        out.append(box(x, y, w, h, t, "cream" if r else kind(t), "b" if r else "mono b", rx=20 if r else 6))
        cs.append(x + w / 2)
        x += w + gap
    return out, cs


def fan(cx, y, cs, y2):
    return [line(cx, y, c, y2) for c in cs]


r, _ = rowboxes(314, 4, [("whileStatement", 1)])
l2, c2 = rowboxes(314, 100, [("while", 0), ("(", 0), ("expression", 1), (")", 0), ("{", 0), ("statements", 1), ("}", 0)])
l3, c3 = rowboxes(c2[2], 196, [("count", 0), ("<", 0), ("100", 0)])
l3b, c3b = rowboxes(c2[5], 196, [("letStatement", 1)])
l4, c4 = rowboxes(400, 292, [("let", 0), ("count", 0), ("=", 0), ("expression", 1), (";", 0)])
l5, c5 = rowboxes(c4[3], 388, [("count", 0), ("+", 0), ("1", 0)])
p = (r + fan(314, 50, c2, 100) + l2 + fan(c2[2], 146, c3, 196) + l3 + fan(c2[5], 146, c3b, 196) + l3b
     + fan(c3b[0], 242, c4, 292) + l4 + fan(c4[3], 338, c5, 388) + l5
     + [T(8, 392, "圓角：規則", "muted"), T(8, 428, "方角：token", "muted")])
svg("05", p)
card("05-parse-tree", stage="機制", title="解析樹：畫出誰包著誰", highlight="解析樹", subtitle="像國文課的句子結構圖，一層拆成一層",
     life={"emoji": "🌳🔎", "lines": ["整句拆成", "主詞＋述語", "述語再拆成", "動詞＋受詞"],
           "lookup": {"title": "拆到最底", "rows": ["就是一個個的字"]}},
     tech="05.svg",
     body=["**Parsing** 就是檢查 token 合不合文法，同時找出這棵**解析樹**（parse tree）。",
           "樹的最底層由左讀到右，正好就是原本的 token，順序完全沒變。"],
     example=["原始碼：`while (count < 100) { let count = count + 1; }`",
              "為了好讀，圖中省略 statement 和 term 這兩層"])

# ---------- 06 規則 = 方法 ----------
pairs = [("'while'", 'process("while")', 0), ("'('", 'process("(")', 0), ("expression", "compileExpression()", 1),
         ("')'", 'process(")")', 0), ("'{'", 'process("{")', 0), ("statements", "compileStatements()", 1), ("'}'", 'process("}")', 0)]
p = [T(103, 32, "規則", "b", a="middle"), T(436, 32, "compileWhile()", "mono b", a="middle")]
for i, (a, b, r) in enumerate(pairs):
    y = 52 + i * 55
    p += [box(8, y, 190, 44, a, "yellow" if r else "white", "mono b" if r else "mono"), arrow(204, y + 22, 244, y + 22, "thin"),
          box(252, y, 368, 44, b, "yellow" if r else "white", "mono b" if r else "mono")]
svg("06", p)
card("06-rule-to-method", stage="機制", title="一條規則，寫成一個方法", highlight="一個方法", subtitle="像照著檢查表，由上到下一項一項打勾",
     life={"emoji": "📋✔️", "lines": ["小項目：自己打勾", "大項目：交給", "專門負責的人"],
           "lookup": {"title": "順序", "rows": ["跟表上完全一樣"]}},
     tech="06.svg",
     body=["規則裡有引號的字，用 `process` 核對；提到**別條規則**，就呼叫那條的方法。",
           "所以文法就是程式的藍圖：規則怎麼排，程式就照順序怎麼寫。"],
     example=["規則有 `*` 就寫成迴圈；有 `?` 就先看一眼，再決定做不做",
              "開頭和結尾各印一次 `<whileStatement>`、`</whileStatement>`"])

# ---------- 07 process ----------
toks = ["while", "(", "count", "<", "100", ")"]
snaps = [('print("<whileStatement>")', 0, "<whileStatement>", "指標不動"),
         ('process("while")', 1, "<keyword> while </keyword>", "前進一格"),
         ('process("(")', 2, "<symbol> ( </symbol>", "前進一格")]
p = []
for k, (call, cur, out, note) in enumerate(snaps):
    y = 2 + k * 148
    s, c = strip(8, y + 44, toks, 44, 8, lambda i, cur=cur: "yellow" if i == cur else "mint" if i < cur else "white")
    p += [T(8, y + 30, call, "mono b")] + s + [T(456, y + 75, note, "b"), T(8, y + 122, "印出", "muted"), T(74, y + 122, out, "mono")]
    if k < 2:
        p.append(line(8, y + 140, 620, y + 140, "thin dash"))
svg("07", p)
card("07-process", stage="細節", title="process：核對、印出、前進", highlight="前進", subtitle="像用手指著課文，念完一個字才移到下一個",
     life={"emoji": "👆📖", "lines": ["手指指著一個字", "念對了就往後移", "一次只移一格"],
           "lookup": {"title": "寫標題時", "rows": ["手指停著不動"]}},
     tech="07.svg",
     body=["`process` 做三件事：**核對**目前的 token、**印出**它、**前進**到下一個。",
           "印規則的標籤時，並沒有用掉 token，所以指標停在原地。"],
     example=["圖中黃色是目前的 token，薄荷色是已經處理完的",
              "約定：每個方法結束時，指標剛好停在下一個還沒處理的 token"])

# ---------- 08 遞迴 ----------
calls = [(0, "compileWhile", "整個 while 句子", ""), (1, "compileExpression", "count < 100", "mono"),
         (2, "compileTerm ×2", "count、100", ""), (1, "compileStatements", "大括號裡的句子", ""),
         (2, "compileLet", "let count = count + 1;", "mono"), (3, "compileExpression", "count + 1", "mono")]
p = []
par = {}
for i, (d, n, t, cl) in enumerate(calls):
    x, y, w = 8 + d * 40, 6 + i * 74, round(len(n) * 15.7 + 20)
    p += [box(x, y, w, 50, n, ["cream", "blue", "mint", "yellow"][d]), T(x + w + 14, y + 34, t, cl)]
    par[d] = (x + 18, y + 50)
    if d:
        px, py = par[d - 1]
        p.append(f'<path d="M {px} {py} V {y + 25} H {x - 6}" class="line thin"/>')
svg("08", p)
card("08-recursive-descent", stage="細節", title="遞迴下降：一層一層往下交代", highlight="遞迴下降", subtitle="像主管分派工作：各做各的一段，做完交回來",
     life={"emoji": "👩‍💼📂", "lines": ["主管接到整份案子", "拆開交給組長", "組長再交給組員"],
           "lookup": {"title": "做完了", "rows": ["回報上一層，繼續"]}},
     tech="08.svg",
     body=["每個方法只處理**自己那一段**，遇到別條規則就交給別人，等它做完再往下。",
           "`while` 裡面還能再放 `while`，靠的就是方法繞一圈，又叫到自己。"],
     example=["呼叫的層層關係，就是解析樹的形狀，不必另外把樹存起來",
              "圖中省略 `compileLet` 裡，`compileExpression` 再叫的 `compileTerm`"])

# ---------- 09 lookahead ----------
p = [T(98, 142, "目前的 token", "muted", a="middle"), box(8, 160, 180, 60, "identifier", "blue"), T(98, 258, "光看它分不出來", "", 26, "middle"),
     T(300, 26, "下一個", "b", a="middle"), T(500, 26, "它是……", "b", a="middle")]
for i, (n, m, ex) in enumerate([("[", "陣列元素", "arr[5]"), ("(", "直接呼叫", "count()"), (".", "加點的呼叫", "p.get(row)"), ("其他", "普通變數", "y")]):
    y = 42 + i * 101
    p += [line(190, 190, 262, y + 42), box(264, y + 14, 72, 56, n, "yellow", "b" if n == "其他" else "mono b"), arrow(340, y + 42, 372, y + 42),
          R(382, y, 238, 86, "white"), T(400, y + 36, m, "b"), T(400, y + 72, ex, "mono")]
svg("09", p)
card("09-lookahead", stage="細節", title="term 要多看一個 token", highlight="多看一個", subtitle="像看到「長」字：後面接「大」或「度」，念法不同",
     life={"emoji": "👀➡️", "lines": ["看到「長」先別念", "偷看下一個字", "長大？長度？"],
           "lookup": {"title": "看一個就夠", "rows": ["不必讀完整句"]}},
     tech="09.svg",
     body=["其他地方看**目前的** token 就知道走哪條規則，這種文法叫 **LL(1)**。",
           "只有 term 以名字開頭時例外：先記住這個名字，再看下一個 token。"],
     example=["`y + arr[5] - p.get(row) * count()` 裡，四種情況都有",
              "`p.get` 和 `Math.sqrt` 走同一條路，這裡不必分辨物件或類別"])

# ---------- 10 平的 vs 有層次 ----------
toks = ["let", "count", "=", "count", "+", "1", ";"]
p = [T(76, 28, "T.xml", "mono b", a="middle"), T(435, 28, "Xxx.xml", "mono b", a="middle"),
     R(240, 42, 380, 394, "cream"), T(604, 80, "letStatement", "b", a="end"),
     R(300, 206, 306, 168, "blue"), T(592, 300, "expression", "b", a="end"),
     R(312, 212, 208, 48, "mint"), T(504, 245, "term", "b", a="end"), R(312, 320, 208, 48, "mint"), T(504, 353, "term", "b", a="end")]
for i, t in enumerate(toks):
    y = 48 + i * 55
    w = tw(t)
    p += [box(76 - w / 2, y, w, 40, t, kind(t), rx=6), arrow(140, y + 20, 226, y + 20, "thin dash"),
          box({3: 318, 4: 318, 5: 318}.get(i, 254), y, w, 40, t, kind(t), rx=6)]
svg("10", p)
card("10-flat-vs-nested", stage="實戰", title="同一句話，兩份輸出", highlight="兩份輸出", subtitle="先交一排單字卡，再交一張句子結構圖",
     life={"emoji": "🗂️🪆", "lines": ["單字卡：排成一排", "結構圖：盒中有盒"],
           "lookup": {"title": "字一樣多", "rows": ["只是多了盒子"]}},
     tech="10.svg",
     body=["Tokenizer 的 `T.xml` 是**平的**；parser 的 `.xml` 多了一層層的規則標籤。",
           "token 的內容和順序都一樣，差別只在有沒有標出「誰包著誰」。"],
     example=["原始碼：`let count = count + 1;`，兩份都有 7 個 token",
              "先把 `T.xml` 做對，後面出錯時就知道問題出在 parser"])

# ---------- 11 有無標籤 ----------
def tags(items, fill):
    out, x, y = [], 8, 8
    for t in items:
        w = round(len(t) * 15.7 + 24)
        if x + w > 456:
            x, y = 8, y + 52
        out.append(box(x, y, w, 42, t, fill, "mono"))
        x += w + 10
    return out


svg("11a", tags(["letStatement", "expression", "statements", "term"], "mint") + [T(8, 140, "…共 15 種，頭尾都要印", "muted")], 460, 147)
svg("11b", tags(["type", "varName", "statement", "subroutineCall"], "apricot") + [T(8, 140, "只印裡面的 token，不加外框", "muted")], 460, 147)
card("11-tags", type="compare", stage="陷阱", title="不是每條規則都有標籤", highlight="標籤", subtitle="同樣是文法規則，有的要印外框，有的不印",
     life={"items": [{"emoji": "📁", "name": "有標籤", "color": "mint", "line": "資料夾：要貼名稱"},
                     {"emoji": "🏷️", "name": "沒標籤", "color": "apricot", "line": "只是口頭的叫法"}]},
     rows=[{"name": "有標籤", "color": "mint", "tech": "11a.svg"}, {"name": "沒標籤", "color": "apricot", "tech": "11b.svg"}],
     body=["簡單的判斷：**有自己的 compile 方法，就有標籤**，剛好 15 對 15。",
           "多印或少印一個標籤，比對就會失敗；拿不準時直接翻官方的 `.xml`。"],
     example=["`do game.run();` 不會出現 `<subroutineCall>`",
              "`compileSubroutine` 印的標籤是 `<subroutineDec>`，名字不同"])

# ---------- 12 四個格式陷阱 ----------
PW, PH = 437, 142
svg("12a", [box(20, 10, 90, 52, "<", "white"), arrow(120, 36, 200, 36), box(212, 10, 200, 52, "&lt;", "white"),
             box(20, 80, 90, 52, "&", "white"), arrow(120, 106, 200, 106), box(212, 80, 200, 52, "&amp;", "white")], PW, PH)
svg("12b", [R(20, 14, 397, 112, "white"), T(40, 60, "<parameterList>", "mono b"), T(40, 104, "</parameterList>", "mono b")], PW, PH)
svg("12c", [T(100, 36, "原始碼", "", 26, "middle"), T(337, 36, "stringConstant", "mono", 22, "middle").replace('class="mono"', 'class="mono sm"'),
             box(20, 56, 160, 66, '"yes "', "white"), arrow(190, 89, 250, 89), box(262, 56, 150, 66, "yes␣", "white")], PW, PH)
svg("12d", [T(70, 36, "原始碼", "", 26, "middle"), T(252, 36, "symbol", "", 26, "middle"), T(362, 36, "整數", "", 26, "middle"),
             box(20, 56, 100, 66, "-2", "white"), arrow(130, 89, 200, 89), box(212, 56, 80, 66, "-", "white"), box(312, 56, 100, 66, "2", "mint")], PW, PH)
card("12-xml-traps", type="points", stage="陷阱", title="四個最容易錯的格式", highlight="最容易錯", subtitle="程式邏輯都對，比對還是不過，先查這四個",
     points=[{"icon": "🔣", "heading": "特殊符號要換寫", "color": "yellow", "tech": "12a.svg",
              "lines": ["`<` `>` `&` 在 XML 另有用途，", "`&` 要最先換，才不會換兩次。"]},
             {"icon": "📭", "heading": "空的也要印", "color": "blue", "tech": "12b.svg",
              "lines": ["沒有參數，標籤還是要有，", "而且頭尾分成兩行。"]},
             {"icon": "💬", "heading": "字串去掉引號", "color": "apricot", "tech": "12c.svg",
              "lines": ["只拿掉外面的雙引號，", "裡面的空白（␣）要留著。"]},
             {"icon": "➖", "heading": "負號是分開的", "color": "purple", "tech": "12d.svg",
              "lines": ["`-2` 是兩個 token：", "先是符號，再接一個 term。"]}],
     body=["前三項是**輸出格式**，最後一項是**切字規則**，官方答案裡都找得到例子。",
           "小括號印在 `parameterList` 標籤的**外面**，也很常放錯位置。"])

# ---------- 13 優先順序 ----------
def terms(x, y, items):
    out = []
    for t in items:
        if t.isdigit():
            out += [box(x, y, 52, 48, t, "mint")]
            x += 62
        else:
            out += [T(x + 8, y + 33, t, "mono b", 26, "middle")]
            x += 26
    return out


svg("13a", [T(8, 30, "1 + 2 * 3", "mono b")] + terms(8, 48, ["1", "+", "2", "*", "3"]) + [T(8, 136, "三個 term 平平排開，看不出誰該先算", "muted")], 460, 147)
svg("13b", [T(8, 30, "1 + (2 * 3)", "mono b")] + terms(8, 48, ["1", "+"]) + [R(100, 44, 236, 56, "yellow"), T(120, 81, "(", "mono b", 26, "middle")]
    + terms(142, 48, ["2", "*", "3"]) + [T(312, 81, ")", "mono b", 26, "middle"), T(8, 136, "括號整包算一個 term", "muted")], 460, 147)
card("13-priority", type="compare", stage="陷阱", title="文法裡沒有先乘除後加減", highlight="沒有", subtitle="同一串數字，有沒有括號，解析樹的形狀就不同",
     life={"items": [{"emoji": "📏", "name": "沒括號", "color": "apricot", "line": "排成一排，不分大小"},
                     {"emoji": "🎁", "name": "有括號", "color": "mint", "line": "先包成一包再排"}]},
     rows=[{"name": "沒括號", "color": "apricot", "tech": "13a.svg"}, {"name": "有括號", "color": "mint", "tech": "13b.svg"}],
     body=["`expression` 的規則只說「一個 term，後面可接很多組**運算子＋term**」。",
           "所以寫 p10 時不必處理優先順序，照順序讀、照順序印就好。"],
     example=["規則：`term (op term)*`，用一個迴圈就能寫完",
              "官方測試檔沒有一層裡連用兩個運算子的例子，要自己補測"])

# ---------- 14 總覽 ----------
st = [("✂️", "寫 tokenizer", "切出五種 token", "yellow", None), ("🔍", "比對 T.xml", "全部都測", "yellow", "不合 → 回 1"),
      ("📋", "寫句子結構", "先不管運算式", "blue", None), ("🔍", "測簡化版", "Expressionless", "blue", "不合 → 回 3"),
      ("🧮", "加上運算式", "term 多看一個", "mint", None), ("🗄️", "加上陣列", "多看有沒有 [", "mint", None),
      ("🔍", "測完整版", "Square", "apricot", "不合 → 回 5"), ("🏁", "測陣列版", "ArrayTest", "apricot", None)]
card("14-overview", type="flow", stage="總覽", title="語法分析器要怎麼一步步做？", highlight="一步步做", subtitle="先切字，再看結構，最後補上最難的運算式",
     steps=[{k: v for k, v in zip(("icon", "action", "result", "color", "note"), s) if v} for s in st],
     body=["每加一種能力，就馬上跟**官方答案**比對，壞了就知道是剛加的那段。",
           "簡化版的運算式全換成單一變數，程式沒意義，但很適合先練結構。"],
     example=["`Square/Main.jack` 也用到陣列，所以第 6 步要在測 Square 之前"])
