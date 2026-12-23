"""小程式配上手寫的預期結果，專測官方測試檔沒有的寫法。

用法：python3 check_trees.py JackAnalyzer.py。每行印出「PASS 或 FAIL、名稱、說明」，用 Tab 分開。
預期結果的寫法：T(…) 是 term、E(…) 是 expression、L(…) 是 expressionList、S(…) 是 statements，
其他標籤寫全名，token 直接寫內容，字串保留雙引號。
"""
import sys
import tempfile
from pathlib import Path

from common import TOKEN_TAGS, analyze, read_xml, report, value

analyzer = Path(sys.argv[1]).resolve()
SHORT = {"term": "T", "expression": "E", "expressionList": "L", "statements": "S"}


def show(node):
    if node.tag in TOKEN_TAGS:
        return f'"{value(node)}"' if node.tag == "stringConstant" else value(node)
    return f"{SHORT.get(node.tag, node.tag)}({' '.join(map(show, node))})"


def run(sources):
    """sources 是 .jack 的內容；全部放進一個資料夾分析，回傳每一份的 XML（沒有產生就是 None）。"""
    with tempfile.TemporaryDirectory(prefix="p10_trees_") as folder:
        for i, source in enumerate(sources):
            data = source if isinstance(source, bytes) else source.encode()
            Path(folder, f"C{i:02}.jack").write_bytes(data)
        error = analyze(analyzer, folder).stderr.strip().split("\n")[-1]
        files = [Path(folder, f"C{i:02}.xml") for i in range(len(sources))]
        return [read_xml(f) if f.exists() else None for f in files], error


def check(name, note, cases, wrap, find):
    """wrap 把片段放進完整的類別，find 從結果取出要比對的節點。"""
    trees, error = run([wrap(code) for code, _ in cases])
    for (code, expected), tree in zip(cases, trees):
        got = f"沒有輸出，{error}" if tree is None else show(tree.find(find))
        if got != expected:
            return report(name, note, f"{code!r} 應該是 {expected}，卻是 {got}")
    report(name, f"{note}，{len(cases)} 例")


def expressions(name, note, cases):
    check(name, note, [(code, f"E({tree})") for code, tree in cases],
          lambda code: f"class A {{ function int f() {{ return {code}; }} }}", ".//returnStatement/expression")


def statements(name, note, cases):
    check(name, note, [(code, f"S({tree})") for code, tree in cases],
          lambda code: f"class A {{ function void f() {{ {code} }} }}", ".//statements")


expressions("Operators", "連續運算子平排，沒有優先順序", [
    ("a + b * c - d", "T(a) + T(b) * T(c) - T(d)"),
    ("a<b&c>d|e=f/g", "T(a) < T(b) & T(c) > T(d) | T(e) = T(f) / T(g)"),
    ("a + (b * c)", "T(a) + T(( E(T(b) * T(c)) ))"),
    ("((x))", "T(( E(T(( E(T(x)) ))) ))")])
expressions("Unary", "一元運算子只管後面那一個 term", [
    ("-a + b", "T(- T(a)) + T(b)"), ("a - -b", "T(a) - T(- T(b))"), ("~~x", "T(~ T(~ T(x)))"),
    ("-(a + b)", "T(- T(( E(T(a) + T(b)) )))"), ("-a[i]", "T(- T(a [ E(T(i)) ]))"), ("-32767", "T(- T(32767))")])
expressions("Lookahead", "名字後面接 [、(、. 或其他", [
    ("a[b[i]]", "T(a [ E(T(b [ E(T(i)) ])) ])"),
    ("f()", "T(f ( L() ))"),
    ("f(1, g(), a.h(x))", "T(f ( L(E(T(1)) , E(T(g ( L() ))) , E(T(a . h ( L(E(T(x))) )))) ))"),
    ("y + a[5] - p.get(r) * f()", "T(y) + T(a [ E(T(5)) ]) - T(p . get ( L(E(T(r))) )) * T(f ( L() ))")])
expressions("Strings", "字串裡的空白、註解符號、特殊符號", [
    ('"http://a.b"', 'T("http://a.b")'), ('"/* x */"', 'T("/* x */")'), ('""', 'T("")'), ('"  a  b "', 'T("  a  b ")'),
    ('"<b> & \'c\'"', 'T("<b> & \'c\'")'), ('"&lt;"', 'T("&lt;")'), ('"{"', 'T("{")'), ('"中文"', 'T("中文")')])
expressions("Names", "名稱開頭剛好是 keyword，或是含底線、數字", [
    ("doSomething", "T(doSomething)"), ("iffy + this", "T(iffy) + T(this)"), ("_x1 + class_2", "T(_x1) + T(class_2)"),
    ("Let + null", "T(Let) + T(null)")])
expressions("Comments", "註解出現在任何位置，除號不是註解", [
    ("x/y/2", "T(x) / T(y) / T(2)"), ("x/**/+/***/1", "T(x) + T(1)"), ("x / /* a */ y /* b */", "T(x) / T(y)"),
    ("x // a */ /* b\n + 1", "T(x) + T(1)"), ("x /* a\n * // b\n **/ + 1", "T(x) + T(1)")])
statements("Statements", "巢狀的 if、else、while，空的大括號", [
    ("if (a) { if (b) {} else {} }",
     "ifStatement(if ( E(T(a)) ) { S(ifStatement(if ( E(T(b)) ) { S() } else { S() })) })"),
    ("if (a) { if (b) {} } else {}",
     "ifStatement(if ( E(T(a)) ) { S(ifStatement(if ( E(T(b)) ) { S() })) } else { S() })"),
    ("while (a) { while (b) {} return; }",
     "whileStatement(while ( E(T(a)) ) { S(whileStatement(while ( E(T(b)) ) { S() }) returnStatement(return ;)) })"),
    ("let a[i+1] = a[j]; do f(); do A.g(1);",
     "letStatement(let a [ E(T(i) + T(1)) ] = E(T(a [ E(T(j)) ])) ;) doStatement(do f ( L() ) ;)"
     " doStatement(do A . g ( L(E(T(1))) ) ;)"),
    ("", "")])
check("Structure", "空類別，多個變數，類別當型別", [
    ("", "class(class A { })"),
    ("static A a, b; field char c; method A f(A x, boolean y) { var int i, j; var A k; }",
     "class(class A { classVarDec(static A a , b ;) classVarDec(field char c ;)"
     " subroutineDec(method A f ( parameterList(A x , boolean y) )"
     " subroutineBody({ varDec(var int i , j ;) varDec(var A k ;) S() })) })")],
    lambda code: f"class A {{ {code} }}", ".")

plain = "class A {\n  function int f() {\n    var int x;\n    let x = 1;\n    return x;\n  }\n}\n"
variants = {"CRLF": plain.replace("\n", "\r\n"), "Tab": plain.replace("  ", "\t"), "BOM": "\ufeff" + plain,
            "檔尾是註解": plain + "// end", "開頭是註解": "/** a */ // b\n" + plain, "擠成一行": " ".join(plain.split()),
            "註解有非 UTF-8 字元": plain.encode() + b"// caf\xe9\n"}
(base, *trees), error = run([plain, *variants.values()])
bad = [name for name, tree in zip(variants, trees) if tree is None or base is None or show(tree) != show(base)]
report("Formats", "換行、縮排、BOM 不同，結果都一樣" + ("" if bad else f"，{len(variants)} 種"), bad and f"{bad} {error}")

sys.path.insert(0, str(analyzer.parent))
from CompilationEngine import CompilationEngine  # noqa: E402
from JackTokenizer import JackTokenizer  # noqa: E402

counts = {}
with tempfile.TemporaryDirectory(prefix="p10_count_") as folder:
    for code in (")", "1)", "a, f(b, c), (d))"):   # 右括號不屬於 expressionList，用來讓它知道哪裡停
        path = Path(folder, "A.jack")
        path.write_text(code)
        with open(Path(folder, "A.xml"), "w") as output:
            counts[code] = CompilationEngine(JackTokenizer(path), output).compileExpressionList()
report("ListCount", "compileExpressionList 回傳個數（p11 要用）", list(counts.values()) != [0, 1, 3] and counts)
