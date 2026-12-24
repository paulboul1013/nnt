"""和官方編譯器逐一比對每個函式的每一條指令，沒有執行到的地方也比得到。

用法：python3 check_equivalent.py JackCompiler.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。

兩邊的寫法本來就有四處不同，結果一樣，所以先換成同一種樣子再比：
  1. true      這裡是 1、neg；官方是 0、not。都是 -1。
  2. if        這裡先 not 再跳；官方 if-goto 後面接一個 goto。
  3. a[i]      這裡先放 a 再放 i；官方相反。都是接著 add，相加不分先後。
  4. 標籤      名字不同，換成出現的順序。
另外，官方編譯器會吃掉字串裡的反斜線（當成跳脫字元），所以給它的那份寫成兩個。
做法是假裝執行：堆疊上放的不是數字，而是「這個值怎麼來的」，例如 (add, local 0, constant 1)。
"""
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import ROOT, SUITE, compile_jack, compile_official, copy_program, report

BINARY = {"add", "sub", "eq", "gt", "lt", "and", "or"}
TRUE = ("true",)


def functions(folder):
    """函式名稱 → 指令。"""
    result = {}
    for path in sorted(folder.glob("*.vm")):
        for line in path.read_text().splitlines():
            words = line.split()
            if words and words[0] == "function":
                body = result[words[1]] = [words]
            elif words:
                body.append(words)
    return result


def rewrite_if(commands):
    """官方的 if：if-goto X、goto Y、label X → not、if-goto Y"""
    result, i = [], 0
    while i < len(commands):
        three = commands[i:i + 3]
        if [c[0] for c in three] == ["if-goto", "goto", "label"] and three[0][1] == three[2][1]:
            result += [["not"], ["if-goto", three[1][1]]]
            i += 3
        else:
            result.append(commands[i])
            i += 1
    return result


def simplify(commands):
    """假裝執行一遍，列出每個動作和它用到的值。"""
    stack, actions = [], []
    for op, *arguments in commands:
        if op == "push":
            stack.append(tuple(arguments))
        elif op in ("neg", "not"):
            value = stack.pop()
            stack.append(TRUE if (op, value) in (("neg", ("constant", "1")), ("not", ("constant", "0"))) else (op, value))
        elif op in BINARY:
            right, left = stack.pop(), stack.pop()
            pair = sorted((left, right), key=repr) if op == "add" else (left, right)
            stack.append((op, *pair))
        elif op == "call":
            count = int(arguments[1])
            values = [stack.pop() for _ in range(count)][::-1]
            stack.append(("call", arguments[0], *values))
            actions.append(("call", arguments[0], *values))   # 呼叫有副作用，先後順序也要一樣
        elif op == "pop":
            actions.append(("pop", *arguments, stack.pop()))
        elif op == "if-goto":
            actions.append(("jump-if", stack.pop(), arguments[0]))
        elif op == "return":
            actions.append(("return", stack.pop()))
        else:   # function、label、goto
            actions.append((op, *arguments))
        if stack and op in ("label", "goto", "if-goto", "return"):
            raise ValueError(f"{op} 的時候堆疊上還有東西")
    if stack:
        raise ValueError("函式結束時堆疊上還有東西")
    return actions


def rename_labels(actions):
    """拿掉「跳到下一行」的 goto 和沒有人用的標籤；相鄰的標籤當成同一個；最後照出現順序編號。"""
    kept = []
    for i, action in enumerate(actions):
        following = i + 1
        while following < len(actions) and actions[following][0] == "label":
            following += 1
        if action[0] == "goto" and ("label", action[1]) in actions[i + 1:following]:
            continue
        kept.append(action)
    used = {a[-1] for a in kept if a[0] in ("goto", "jump-if")}
    names, result = {}, []
    for action in kept:
        if action[0] != "label":
            result.append(action)
        elif action[1] in used:
            if not result or result[-1][0] != "label":
                result.append(("label", len(set(names.values()))))
            names[action[1]] = result[-1][1]
    return [(*a[:-1], names[a[-1]]) if a[0] in ("goto", "jump-if") else a for a in result]


def compare(name, source):
    folder = work / name.replace("/", "_")
    mine, official = copy_program(source, folder / "mine"), copy_program(source, folder / "official")
    done = compile_jack(compiler, mine)
    if done.returncode:
        return "無法編譯", done.stderr.strip()[-150:]
    for path in official.glob("*.jack"):
        path.write_text(path.read_text(encoding="utf-8").replace("\\", "\\\\"), encoding="utf-8")
    compile_official(official)
    ours, theirs = functions(mine), functions(official)
    count = sum(map(len, ours.values()))
    note = f"{len(theirs)} 個函式，{count} 條指令"
    if list(ours) != list(theirs):
        return note, "函式的名稱或順序不同"
    for function in theirs:
        try:
            a, b = (rename_labels(simplify(commands)) for commands in (ours[function], rewrite_if(theirs[function])))
        except (ValueError, IndexError) as error:
            return note, f"{function}：{error or '堆疊上的值不夠'}"
        if a != b:
            different = next((pair for pair in zip(a, b) if pair[0] != pair[1]), (len(a), len(b)))
            return note, f"{function}：{str(different[0])[:70]}，官方是 {str(different[1])[:70]}"
    return note, None


compiler = Path(sys.argv[1]).resolve()
sources = {f"{path.parent.parent.name}/{path.parent.name}": path.parent
           for path in sorted(SUITE.glob("projects/*/*/Main.jack")) if path.parent.parent.name in ("9", "11", "12")}
sources |= {name: ROOT.parent / "p9_project" / name for name in ("snake", "snake_auto")} | {"corner": Path(__file__).parent / "corner"}
with tempfile.TemporaryDirectory(prefix="p11_equivalent_") as temporary, ThreadPoolExecutor(8) as pool:
    work = Path(temporary)
    for name, result in zip(sources, pool.map(lambda item: compare(*item), sources.items())):
        report(name, *result)
