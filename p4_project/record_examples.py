"""在官方網頁版 IDE 錄製範例程式：輸入原始碼 -> 翻譯 -> 載入 CPU 模擬器 -> 單步執行，存成 gifs/*.gif。

用法：python3 record_examples.py [add max rect mult]，不給名稱則全部錄製。
每支程式跑完都會核對 RAM 的結果，不符就報錯。
"""
import asyncio, io, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
URL = "https://nand2tetris.github.io/web-ide/asm"
FONT = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 24)
# 名稱: (檔案, 說明, 執行前設定的 RAM, 單步次數, 預期結果)
JOBS = {
    "add": ("examples/Add.asm", "01_Add_加法", "R0 = 2 + 3", {}, 6, {0: 5}),
    "max": ("examples/Max.asm", "02_Max_取較大值", "R2 = max(R0, R1)", {0: 7, 1: 12}, 14, {0: 7, 1: 12, 2: 12}),
    "rect": ("examples/Rect.asm", "03_Rect_畫長方形", "在左上角畫寬 16、高 R0 的長方形", {0: 16}, 222, {0: 16, 16: 0}),
    "mult": ("mult/Mult.asm", "04_Mult_乘法", "R2 = R0 × R1", {0: 6, 1: 3}, 48, {0: 6, 1: 3, 2: 18}),
}

async def record(browser, key):
    path, out, goal, init, steps, want = JOBS[key]
    page = await browser.new_page(viewport={"width": 1500, "height": 860})
    frames, times = [], []

    async def snap(text, ms):
        im = Image.open(io.BytesIO(await page.screenshot())).convert("RGB")
        new = Image.new("RGB", (im.width, im.height + 44), "#10171c")
        ImageDraw.Draw(new).text((14, 4), text, font=FONT, fill="white")
        new.paste(im, (0, 44))
        frames.append(new.resize((1200, 723), Image.LANCZOS).quantize(64, dither=Image.Dither.NONE))
        times.append(ms)

    async def ram(a):
        return page.locator(".RAM code:nth-child(2) > div").nth(a)

    await page.goto(URL)
    await page.wait_for_selector(".monaco-editor")
    await page.wait_for_timeout(1500)
    await page.get_by_text("Reject", exact=True).click()
    # 1. 輸入原始碼（省略檔頭 4 行版權註解）
    lines = (ROOT / "programs" / path).read_text().strip().split("\n")[5:]
    await page.locator(".monaco-editor").first.click()
    name = Path(path).name
    for i, line in enumerate(lines):
        await page.keyboard.insert_text(line.strip() + ("\n" if i < len(lines) - 1 else ""))
        await page.wait_for_timeout(60)
        await snap(f"{name}：{goal}｜1. 輸入組合語言", 160)
    times[-1] = 1200
    # 2. 翻譯成機器碼
    await page.locator('[data-tooltip="Translate all"]').dispatch_event("click")
    await page.get_by_text("Translation done.").wait_for(timeout=20000)
    await snap("2. 翻譯：右邊是每條指令對應的 16 位元機器碼", 2500)
    # 3. 載入 CPU 模擬器，設定輸入
    await page.locator('[data-tooltip="Load in CPU Emulator"]').dispatch_event("click")
    await page.wait_for_selector(".CpuPage")
    await page.wait_for_timeout(800)
    await snap("3. 載入 CPU 模擬器，黃色是下一條要執行的指令", 1800)
    for a, v in init.items():
        await (await ram(a)).click()
        await page.keyboard.press("Control+A")
        await page.keyboard.type(str(v))
        await page.keyboard.press("Enter")
        await page.wait_for_timeout(200)
        await snap(f"設定輸入：RAM[{a}] = {v}", 1200)
    # 4. 單步執行
    step = page.locator('[data-tooltip="Step Code"]')
    for i in range(1, steps + 1):
        await step.dispatch_event("click")  # 不移動滑鼠，避免工具提示蓋住 RAM[0]
        await page.wait_for_timeout(40)
        if i <= 60 or i % 13 == 0:  # 後面的迴圈重複，每圈只留一格
            await snap(f"4. 單步執行：第 {i} 步", 600 if i <= 14 else 150)
    got = {a: int(await (await ram(a)).inner_text()) for a in want}
    text = "、".join(f"RAM[{a}] = {v}" for a, v in got.items())
    await snap(f"{'完成' if got == want else '結果不符'}：{text}", 3500)
    await page.close()
    frames[0].save(ROOT / "gifs" / f"{out}.gif", save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=False)
    return f"{'PASS' if got == want else 'FAIL'}  {key}: {got}，{len(frames)} 格"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        res = await asyncio.gather(*(record(browser, k) for k in sys.argv[1:] or JOBS), return_exceptions=True)
        await browser.close()
    print(*res, sep="\n")
    sys.exit(not all(str(r).startswith("PASS") for r in res))

asyncio.run(main())
