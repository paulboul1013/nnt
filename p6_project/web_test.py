"""在官方網頁版組譯器測試：載入 .asm 翻譯，再載入自製組譯器翻的 .hack 按 Compare，截圖存到 screenshots/。

用法：python3 web_test.py [Add Pong ...]，不給名稱則全部。需要網路、Playwright 和 Chrome。
網頁版的 Compare 有個缺陷：只有第 0 行不同時會誤報成功。所以另外下載它翻的 .hack，在這裡再逐行比一次。
"""
import asyncio, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
SUITE = ROOT / "../p1_project/downloads/nand2tetris/projects/6"
URL = "https://nand2tetris.github.io/web-ide/asm"
OFFICIAL = ["Add", "MaxL", "RectL", "PongL", "Max", "Rect", "Pong"]
EXTRA = ["AllC", "Predefined", "AllC-DM"]   # 沒有 Format：網頁版不接受指令中間有空格
CONTROL = "對照組"                           # 故意改錯一個位元的 Rect，應該要失敗
NAMES = OFFICIAL + EXTRA + [CONTROL]


def prepare(work):
    """把原始檔放進 work，用自製組譯器翻好。"""
    for path in SUITE.glob("*/*.asm"):
        (work / path.name).write_bytes(path.read_bytes())
    subprocess.run([sys.executable, ROOT / "tests/make_coverage.py", work], check=True)
    # 桌面版不收 DM、ADM，只有網頁版能拿來對答案
    lines = (work / "AllC.asm").read_text().splitlines(keepends=True)
    (work / "AllC-DM.asm").write_text("".join(
        line.replace("AMD=", "ADM=").replace("MD=", "DM=") for line in lines if line.startswith(("MD=", "AMD="))))
    (work / f"{CONTROL}.asm").write_bytes((work / "Rect.asm").read_bytes())
    for name in NAMES:
        subprocess.run([sys.executable, ROOT / "assembler/HackAssembler.py", work / f"{name}.asm"], check=True)
    broken = (work / f"{CONTROL}.hack").read_text().splitlines()
    broken[16] = broken[16][:-1] + "1"   # D=D+A 的最後一個位元
    (work / f"{CONTROL}.hack").write_text("\n".join(broken) + "\n")


async def load(page, button, path):
    await button.click()
    async with page.expect_file_chooser() as chooser:
        await page.get_by_role("button", name="Select local file").click()
    await (await chooser.value).set_files(path)


async def check(browser, work, number, name):
    context = await browser.new_context(viewport={"width": 1500, "height": 860})   # 各自獨立的瀏覽器儲存空間
    page = await context.new_page()
    await page.goto(URL)
    await page.wait_for_selector(".monaco-editor")
    await page.get_by_text("Reject", exact=True).click()
    await load(page, page.locator('[data-tooltip="Load file"]'), work / f"{name}.asm")
    await page.get_by_text(f"{name}.asm").first.wait_for()
    await page.locator('[data-tooltip="Execution speed"]').fill("4" if name.startswith(("Pong", "AllC")) else "3")
    await page.locator('[data-tooltip="Translate all"]').dispatch_event("click")
    await page.get_by_text("Translation done.").wait_for(timeout=60000)

    async with page.expect_download() as download:
        await page.locator('[data-tooltip="Download"]').last.dispatch_event("click")
    official = Path(await (await download.value).path()).read_text().splitlines()
    mine = (work / f"{name}.hack").read_text().splitlines()

    await load(page, page.locator(".compare button").first, work / f"{name}.hack")
    await page.get_by_text(f": {name}.hack").wait_for()
    await page.get_by_role("button", name="Compare", exact=True).click()
    status = page.get_by_text("Comparison ").last
    await status.wait_for()
    message = (await status.inner_text()).strip()
    await page.mouse.move(700, 600)
    await page.wait_for_timeout(500)
    shot = f"web_{number:02}_{name}.png"
    await page.screenshot(path=ROOT / "screenshots" / shot)
    await context.close()

    different = [i for i, (a, b) in enumerate(zip(official, mine)) if a != b]
    same = len(official) == len(mine) and not different
    if name == CONTROL:
        ok = not same and message == "Comparison failure: Line 16"
    else:
        ok = same and message == "Comparison successful"
    detail = "逐行相同" if same else f"不同的行：{different[:5]}，行數 {len(official)}／{len(mine)}"
    return f"{'PASS' if ok else 'FAIL'}  {name:<11} 網頁版 {len(official)} 行，{detail}；網頁顯示「{message}」"


async def main():
    selected = sys.argv[1:] or NAMES
    with tempfile.TemporaryDirectory(prefix="p6_") as folder:
        work = Path(folder)
        prepare(work)
        async with async_playwright() as p:
            browser = await p.chromium.launch(channel="chrome")
            results = await asyncio.gather(
                *(check(browser, work, NAMES.index(n) + 1, n) for n in selected), return_exceptions=True)
            await browser.close()
    results = [r if isinstance(r, str) else f"FAIL  {n}: {r}" for n, r in zip(selected, results)]
    passed = sum(r.startswith("PASS") for r in results)
    print(*results, f"-- {passed}/{len(results)} 符合預期（對照組的預期是比對失敗）", sep="\n")
    sys.exit(passed != len(results))


asyncio.run(main())
