"""拿官方的完整程式來測，沒有現成的 .xml 答案，所以用三種方法互相對照。

1. 每個標籤裡面的內容，都符合投影片的文法（下面的 GRAMMAR 照抄，和分析器的程式碼無關）。
2. .xml 由左到右的 token，和 T.xml 完全相同。
3. 把 .xml 的 token 還原成 .jack，用官方編譯器編譯，.vm 和原版一字不差。

用法：python3 check_programs.py JackAnalyzer.py 官方套件的資料夾。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import TOKEN_TAGS, analyze, leaves, read_xml, report, value

analyzer, suite = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()

GRAMMAR = r"""
class:           'class' identifier '{' classVarDec* subroutineDec* '}'
classVarDec:     ('static' | 'field') type identifier (',' identifier)* ';'
subroutineDec:   ('constructor' | 'function' | 'method') ('void' | type) identifier '(' parameterList ')' subroutineBody
parameterList:   ((type identifier) (',' type identifier)*)?
subroutineBody:  '{' varDec* statements '}'
varDec:          'var' type identifier (',' identifier)* ';'
statements:      (letStatement | ifStatement | whileStatement | doStatement | returnStatement)*
letStatement:    'let' identifier ('[' expression ']')? '=' expression ';'
ifStatement:     'if' '(' expression ')' '{' statements '}' ('else' '{' statements '}')?
whileStatement:  'while' '(' expression ')' '{' statements '}'
doStatement:     'do' subroutineCall ';'
returnStatement: 'return' expression? ';'
expression:      term (op term)*
term:            integerConstant | stringConstant | keywordConstant | identifier | identifier '[' expression ']'
                 | subroutineCall | '(' expression ')' | unaryOp term
expressionList:  (expression (',' expression)*)?
"""
NO_TAG = {   # 沒有標籤的規則，直接展開
    "type": "'int' | 'char' | 'boolean' | identifier",
    "subroutineCall": "identifier '(' expressionList ')' | identifier '.' identifier '(' expressionList ')'",
    "op": "'+' | '-' | '*' | '/' | '&' | '|' | '<' | '>' | '='",
    "unaryOp": "'-' | '~'",
    "keywordConstant": "'true' | 'false' | 'null' | 'this'"}


def to_regex(rule):
    """文法記號和正規表示式幾乎一樣，只要換掉引號裡的字和規則名。每個元素後面固定接一個空格。"""
    def replace(match):
        literal, name = match.groups()
        if name in NO_TAG:
            return f"(?:{to_regex(NO_TAG[name])})"
        return f"(?:{re.escape(literal or name)} )" if literal or name else ""
    return re.sub(r"'([^']+)'|(\w+)|\s+", replace, rule)


RULES = {name: re.compile(to_regex(rule)) for name, rule in re.findall(r"^(\w+):(.*(?:\n .*)*)", GRAMMAR, re.M)}


def grammar_error(node):
    if node.tag in TOKEN_TAGS:
        return None
    if node.tag not in RULES:
        return f"不該有 <{node.tag}>"
    content = "".join((value(n) if n.tag in ("keyword", "symbol") else n.tag) + " " for n in node)
    if not RULES[node.tag].fullmatch(content):
        return f"<{node.tag}> 的內容不合文法：{content}"
    return next(filter(None, map(grammar_error, node)), None)


def compile_official(folder):
    """回傳 {檔名: .vm 內容}。"""
    subprocess.run(["sh", str(suite / "tools/JackCompiler.sh"), str(folder)], capture_output=True, timeout=60)
    return {p.stem: p.read_bytes() for p in folder.glob("*.vm")}


def check(program, work):
    original, rebuilt = work / "original" / program, work / "rebuilt" / program
    original.mkdir(parents=True)
    rebuilt.mkdir(parents=True)
    sources = sorted((suite / "projects" / program).glob("*.jack"))
    for source in sources:
        shutil.copy(source, original)
    for mode in ([], ["--tokens"]):
        done = analyze(analyzer, *mode, original)
        if done.returncode:
            return done.stderr.strip()[-200:], 0
    count = 0
    for source in sources:
        tree = read_xml(original / f"{source.stem}.xml")
        tokens = leaves(tree)
        count += len(tokens)
        problem = grammar_error(tree)
        if problem:
            return f"{source.name} {problem}", count
        if tokens != leaves(read_xml(original / f"{source.stem}T.xml")):
            return f"{source.name} 的 token 和 T.xml 不同", count
        text = "\n".join(f'"{text}"' if kind == "stringConstant" else text for kind, text in tokens)
        (rebuilt / source.name).write_text(text, encoding="utf-8")
    expected = compile_official(original)
    if len(expected) != len(sources):
        return "官方編譯器沒有編完原版", count
    return (None if compile_official(rebuilt) == expected else "還原後編譯出的 .vm 不同"), count


# projects/11 的其他程式和 projects/9 只差在註解和空白
programs = sorted({str(p.parent.relative_to(suite / "projects")) for pattern in ("9/*/*.jack", "11/Seven/*.jack", "11/ConvertToBin/*.jack", "12/*Test/*.jack")
                   for p in (suite / "projects").glob(pattern)})
if not programs:
    sys.exit(f"{suite} 裡沒有官方程式")
with tempfile.TemporaryDirectory(prefix="p10_programs_") as work, ThreadPoolExecutor(min(8, os.cpu_count())) as pool:
    results = pool.map(lambda program: check(program, Path(work)), programs)
    for program, (problem, count) in zip(programs, results):
        report(program, f"{count} 個 token", problem)
