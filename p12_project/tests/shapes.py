"""照定義算出每個圖形該有哪些點，和 Screen.jack 的做法無關（斜線除外，見 line）。"""


def line(x1, y1, x2, y2):
    """水平、垂直線照定義。斜線照投影片 p81–86 走階梯，再檢查它真的是一條線：
    兩端都有畫到、每一步只走一格、離理想的直線不到 1 點。"""
    if x1 == x2 or y1 == y2:
        return rectangle(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
    if x1 > x2:
        x1, y1, x2, y2 = x2, y2, x1, y1
    dx, dy, step = x2 - x1, abs(y2 - y1), 1 if y2 > y1 else -1
    a = b = 0
    path = []
    while a <= dx and b <= dy:
        path.append((a, b))
        if a * dy < b * dx:
            a += 1
        else:
            b += 1
    assert path[-1] == (dx, dy) and len(path) == dx + dy + 1
    assert all((a * dy - b * dx) ** 2 <= dx * dx + dy * dy for a, b in path), (dx, dy)
    return {(x1 + a, y1 + b * step) for a, b in path}


def rectangle(x1, y1, x2, y2):
    return {(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)}


def circle(x, y, r):
    return {(x + a, y + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= r * r}


def draw(commands):
    """依序執行 (函式名稱, 參數…)，回傳最後的黑點。"""
    shapes = {"drawPixel": lambda x, y: {(x, y)}, "drawLine": line, "drawRectangle": rectangle, "drawCircle": circle}
    black, color = set(), True
    for name, *arguments in commands:
        if name == "setColor":
            [color] = arguments
        elif name == "clearScreen":
            black = set()
        elif color:
            black |= shapes[name](*arguments)
        else:
            black -= shapes[name](*arguments)
    return black
