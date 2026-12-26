"""官方測試沒考到的情況，八個類別都用自己的。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。"""
import random
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import attempt, build, report
from emulator import KEYBOARD, Script, copy_tools, pixels, screen_text
from shapes import draw

work = Path(tempfile.mkdtemp(prefix="p12_corner_"))
RESULT = 4000   # 結果從這裡開始放。自己的 alloc 從 heap 尾端借，不會用到這麼前面
VALUES = [-32768, -32767, -20000, -16384, -182, -10, -3, -1, 0, 1, 2, 3, 7, 10, 181, 256, 16384, 20000, 32766, 32767]


def wrap(value):
    """超過 16 位元就繞回去。"""
    return (value + 32768) % 65536 - 32768


def literal(value):
    return str(value) if value >= 0 else "(-32767 - 1)" if value == -32768 else f"(-{-value})"


def program(body, variables="", others="", statics=""):
    return {"Main": f"class Main {{ {statics} function void main() {{ var Array r; {variables} let r = {RESULT}; {body} return; }} {others} }}"}


def run(name, source, count=0, keys=None, mine=None):
    script = Script()
    if keys:
        keys(script)
    script.finish()
    script.read(range(RESULT, RESULT + max(count, 1)))
    script.read_screen()
    folder = build(work / name, source) if mine is None else build(work / name, source, mine)
    return script.run(folder)


def check(name, cases, variables="", setup="", others=""):
    """cases 是 [(Jack 運算式, 答案)]。"""
    body = setup + "".join(f"let r[{i}] = {expression};\n" for i, (expression, _) in enumerate(cases))
    values = run(name, program(body, variables, others), len(cases))[0]
    wrong = [f"{e} 應該是 {a}，卻是 {v}" for (e, a), v in zip(cases, values) if v != a]
    return "；".join(wrong[:3]) or None


def arithmetic():
    """每兩個數都乘一次、除一次，和 Python 算的比對。"""
    table = "".join(f"let v[{i}] = {literal(v)};\n" for i, v in enumerate(VALUES))
    size = len(VALUES)
    body = f"""let v = Array.new({size}); {table}
        while (i < {size}) {{ let j = 0;
            while (j < {size}) {{
                let r[k] = v[i] * v[j];
                if (~(v[j] = 0)) {{ let r[k + 1] = v[i] / v[j]; }}
                let k = k + 2; let j = j + 1; }}
            let i = i + 1; }}"""
    got = run("arithmetic", program(body, "var Array v; var int i, j, k;"), size * size * 2)[0]
    for i, (x, y) in enumerate((x, y) for x in VALUES for y in VALUES):
        quotient = wrap(abs(x) // abs(y) * (1 if (x < 0) == (y < 0) else -1)) if y else None
        for sign, value, answer in [("*", got[i * 2], wrap(x * y)), ("/", got[i * 2 + 1], quotient)]:
            if answer is not None and value != answer:
                return f"{x} {sign} {y} 應該是 {answer}，卻是 {value}"


def roots():
    """0 到 1023，加上每個完全平方數和它的前一個數，還有最大值。"""
    body = f"""while (i < 1024) {{ let r[i] = Math.sqrt(i); let i = i + 1; }}
        let i = 1;
        while (i < 182) {{ let r[1022 + (i * 2)] = Math.sqrt(i * i); let r[1023 + (i * 2)] = Math.sqrt((i * i) - 1); let i = i + 1; }}
        let r[1022 + (i * 2)] = Math.sqrt(32767);"""
    got = run("roots", program(body, "var int i;"), 1387)[0]
    expected = [int(n ** 0.5) for n in range(1024)] + [v for i in range(1, 182) for v in (i, i - 1)] + [181]
    return None if got == expected else "有些平方根不對"


def reuse():
    """借走剛好等於空地大小的一塊、還回去再借，都要拿到預期的位置。"""
    return check("reuse", [
        ("b - a", -12), ("c - b", -3), ("d", 2050), ("e - a", 0), ("f - a", 0), ("g - a", 2), ("Memory.peek(2048)", 0),
        ("Memory.peek(2049) - full", 0)],
        "var int a, b, c, d, e, f, g, full;", """
        let full = Memory.peek(2049);
        let a = Memory.alloc(20); let b = Memory.alloc(10); let c = Memory.alloc(1);
        let d = Memory.alloc(Memory.peek(2049));      // 剩下的整塊借光，空地名單變成空的
        do Memory.deAlloc(a); let e = Memory.alloc(20);   // 大小剛好
        do Memory.deAlloc(e); let f = Memory.alloc(19);   // 多 1 格，不夠再切，整塊給
        do Memory.deAlloc(f); let g = Memory.alloc(18);   // 多 2 格，剛好切成兩塊
        do Memory.deAlloc(c); do Memory.deAlloc(d); do Memory.deAlloc(g); do Memory.deAlloc(b);
        """)


def stress():
    """隨機借還 1500 次。每塊都寫滿自己的記號，歸還前檢查有沒有被別人蓋掉；最後要合併回原本的一大塊。"""
    others = """
        function int random(int limit) {
            let seed = (seed * 109) + 89;
            return (seed & 32767) - (((seed & 32767) / limit) * limit); }"""
    body = """
        let block = Array.new(50); let size = Array.new(50); let full = Memory.peek(2049);
        while (step < 1550) {
            if (step < 1500) { let i = Main.random(50); } else { let i = step - 1500; }
            if (block[i] = 0) {
                if (step < 1500) {
                    let size[i] = 1 + Main.random(300); let b = Memory.alloc(size[i]); let block[i] = b;
                    let j = 0; while (j < size[i]) { let b[j] = (i * 256) + j; let j = j + 1; }
                    let borrowed = borrowed + 1; }
            } else {
                let b = block[i];
                let j = 0; while (j < size[i]) { if (~(b[j] = ((i * 256) + j))) { let damaged = damaged + 1; } let j = j + 1; }
                do Memory.deAlloc(b); let block[i] = 0; let returned = returned + 1; }
            let step = step + 1; }"""
    # 這個程式會把 heap 用到很前面，結果改放在螢幕記憶體
    source = program("let r = 16384;" + body + """
        let r[0] = damaged; let r[1] = borrowed - returned; let r[2] = Memory.peek(2048); let r[3] = Memory.peek(2049) - full;
        let r[4] = borrowed;""", "var Array block, size, b; var int i, j, step, damaged, borrowed, returned, full;", others, "static int seed;")
    damaged, left, following, lost, borrowed = (wrap(v) for v in run("stress", source)[1][:5])
    if damaged or left or borrowed < 500:
        return f"{damaged} 格被蓋掉，{left} 塊沒還，總共借了 {borrowed} 次"
    return f"沒有合併回一整塊，少了 {-lost} 格" if following or lost else None


def fragments():
    """投影片版的 alloc 只從尾端切、歸還又不合併，借還同樣大小 3000 次就會用完。"""
    body = "while (i < 3000) { let a = Array.new(3); do a.dispose(); let i = i + 1; } let r[0] = i;"
    return None if run("fragments", program(body, "var Array a; var int i;"), 1)[0] == [3000] else "記憶體用完了"


def strings():
    return check("strings", [
        ("Main.set(s, -32767 - 1)", 6), ("s.charAt(0)", 45), ("s.charAt(5)", 56), ("s.intValue()", -32768),
        ("Main.set(s, 0)", 1), ("s.charAt(0)", 48), ("Main.set(s, 100)", 3), ("s.charAt(2)", 48),
        ('Main.value("12ab")', 12), ('Main.value("-7 8")', -7), ('Main.value("")', 0), ('Main.value("-")', 0),
        ('Main.value("+5")', 0), ('Main.value("007")', 7), ('Main.value("a1")', 0), ("s.appendChar(65) = s", -1),
        ("s.length()", 4), ("empty.length()", 0), ("empty.intValue()", 0)],
        "var String s, empty;", "let s = String.new(6); let empty = String.new(0);",
        """function int set(String s, int v) { do s.setInt(v); return s.length(); }
           function int value(String s) { var int v; let v = s.intValue(); do s.dispose(); return v; }""")


def text():
    """游標的各種移動，和官方 OS 的整個螢幕比對。"""
    source = program("""
        do Output.printString("left"); do Output.moveCursor(0, 1);            // 擦掉 e，左右的字留著
        do Output.moveCursor(5, 62); do Output.printString("wrap");           // 印滿一行接到下一行
        do Output.moveCursor(7, 0); do Output.backSpace(); do Output.printChar(60);   // 退到上一行的最後面
        do Output.moveCursor(9, 3); do Output.printChar(200); do Output.printChar(31); do Output.printChar(-1);   // 印不出來的字
        do Output.moveCursor(22, 60); do Output.printInt(-32767);         // 右下角繞回左上角
        do Output.moveCursor(0, 0); do Output.backSpace(); do Output.printChar(62);   // 左上角退到右下角
        do Output.moveCursor(12, 0); do Output.printInt(0); do Output.printChar(128); do Output.printInt(32767);
        do Output.printChar(129); do Output.printChar(129); do Output.printInt(5);
        do Output.moveCursor(22, 5); do Output.println(); do Output.printString("top");""")
    mine, official = run("text", source)[1], run("text_official", source, mine=[])[1]
    return None if mine == official else f"和官方 OS 不同：{screen_text(mine)}"


def shapes(name, commands):
    """畫完以後，每個點都要符合定義。"""
    calls = "".join(f"do Screen.{f}({', '.join(str(a).lower() for a in args)});\n" for f, *args in commands)
    # 一個函式太長，官方編譯器也能接受，但拆開比較好除錯
    wrong = pixels(run(name, program(calls))[1]) ^ draw(commands)
    return f"{len(wrong)} 個點不對，例如 {sorted(wrong)[:3]}" if wrong else None


def edges():
    """長方形的左右邊界落在每一種位元位置，四個角落，還有 0 度到 360 度的線。"""
    commands = [("drawRectangle", x, x, x + w, x) for x, w in [(i, i * 7 % 40) for i in range(48)]]
    commands += [("drawPixel", x, y) for x in (0, 15, 16, 511) for y in (0, 255)]
    commands += [("drawLine", 300, 128, 300 + a, 128 + b) for a, b in
                 [(90, 0), (90, 40), (60, 60), (30, 90), (0, 90), (-30, 90), (-60, 60), (-90, 40), (-90, 0),
                  (-90, -40), (-60, -60), (-30, -90), (0, -90), (30, -90), (60, -60), (90, -40), (0, 0), (1, 1), (100, 1), (-1, 100)]]
    commands += [("drawLine", 0, 0, 511, 255), ("drawLine", 511, 0, 0, 255), ("drawCircle", 60, 180, 0),
                 ("drawCircle", 80, 180, 1), ("drawCircle", 110, 180, 12)]
    return shapes("edges", commands)


def biggest():
    """最大的圓，再用白色挖洞；清除畫面後顏色不變。"""
    return shapes("biggest", [("drawRectangle", 0, 0, 511, 255), ("clearScreen",), ("drawCircle", 256, 127, 127),
                              ("setColor", False), ("drawCircle", 256, 127, 60), ("drawLine", 129, 0, 383, 254),
                              ("drawPixel", 200, 60), ("drawRectangle", 250, 0, 262, 255)])


def random_shapes():
    """隨機 120 個圖形，黑白交錯。"""
    dice, commands = random.Random(12), []
    for _ in range(120):
        x1, x2, y1, y2 = *sorted(dice.sample(range(512), 2)), *sorted(dice.sample(range(256), 2))
        r = dice.randrange(1 + min(x1, 511 - x1, y1, 255 - y1, 40))
        commands += [("setColor", dice.random() < 0.6),
                     dice.choice([("drawRectangle", x1, y1, min(x2, x1 + 60), min(y2, y1 + 40)), ("drawCircle", x1, y1, r),
                                  ("drawLine", x1, y1, x2, y2), ("drawLine", x2, y1, x1, y2), ("drawPixel", x1, y2)])]
    return shapes("random", commands)


def typing():
    """空的時候按倒退鍵不會擦到提示；超過 80 個字不會出錯；非數字的地方停止。"""
    def keys(script):
        for key in [129, 129, *b"-7", 129, *b"45x", 128, *b"q" * 83, 128, ord("k")]:
            script.enter("Keyboard.keyPressed")
            script.set(KEYBOARD, key)
            script.steps(3000)
            script.set(KEYBOARD, 0)
            script.steps(3000)
    source = program("""let r[0] = Keyboard.readInt("N? "); let s = Keyboard.readLine(""); let r[1] = s.length();
        let r[2] = Keyboard.readChar();""", "var String s;")
    values, cells = run("typing", source, 3, keys)
    if values != [-45, 80, 107]:
        return f"應該讀到 -45、80 個字、k（107），卻是 {values}"
    lines = screen_text(cells)
    return None if lines == ["N? -45x", "q" * 64, "q" * 16, "k"] else f"畫面是 {lines}"


CASES = [("Multiply", f"{len(VALUES) ** 2} 組乘法和除法，包含溢位、負數、-32768 和 32767", arithmetic),
         ("Sqrt", "0 到 1023，每個平方數和它的前一個數，還有 32767", roots),
         ("Reuse", "剛好、多 1 格、多 2 格、整個借光；全部還完又是一整塊", reuse),
         ("Stress", "隨機借還 1500 次，內容沒被蓋掉，最後合併回一整塊", stress),
         ("Fragments", "同樣大小借還 3000 次，記憶體不會用完", fragments),
         ("Strings", "-32768、0、讀到非數字就停、空字串…共 19 例", strings),
         ("Cursor", "繞回、倒退、擦字、印不出來的字，和官方 OS 的畫面相同", text),
         ("Edges", "每種位元位置、螢幕角落、各方向的線", edges),
         ("Circles", "半徑 127 的圓、白色挖洞、清除畫面", biggest),
         ("RandomShapes", "隨機 120 個圖形，每個點都符合定義", random_shapes),
         ("Typing", "刪到空、超過 80 個字、數字後面有別的字", typing)]

copy_tools(work)
with ThreadPoolExecutor(3) as pool:
    for job in [pool.submit(attempt, *case) for case in CASES]:
        report(*job.result())
shutil.rmtree(work)
