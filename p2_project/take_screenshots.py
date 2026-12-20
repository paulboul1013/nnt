"""在官方網頁版模擬器測試 chips/*.hdl，截圖存到 screenshots/。

用法：python3 take_screenshots.py [測試名稱...]，不給名稱則全部執行。
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
URL = "https://nand2tetris.github.io/web-ide/chip"
OK = "Simulation successful: The output file is identical to the compare file"
# (晶片, 測試腳本；None 表示只有一個)
JOBS = [("HalfAdder", None), ("FullAdder", None), ("Add16", None), ("Inc16", None),
        ("ALU", "ALU-basic"), ("ALU", "ALU")]

async def select(page, chip):
    await page.wait_for_selector('[data-testid="project-picker"]')
    await page.wait_for_timeout(1500)
    await page.select_option('[data-testid="project-picker"]', value="02")
    await page.wait_for_timeout(500)
    await page.select_option('[data-testid="chip-picker"]', label=chip)
    await page.wait_for_timeout(800)

async def shoot(browser, n, chip, test):
    name = test or chip
    height = 2700 if chip == "ALU" else 1500
    ctx = await browser.new_context(viewport={"width": 1500, "height": height})
    page = await ctx.new_page()
    try:
        hdl = (ROOT / "chips" / f"{chip}.hdl").read_text()
        # 純文字編輯器用來填入 HDL（自動存入瀏覽器），再切回完整編輯器測試
        await page.goto(URL + "?monaco=0")
        await select(page, chip)
        await page.get_by_role("button", name="Reject").click()
        await page.locator('[data-testid="editor-hdl"]').fill(hdl)
        await page.wait_for_timeout(1000)
        await page.goto(URL)
        await select(page, chip)
        await page.wait_for_selector(".monaco-editor")
        assert not await page.get_by_role("switch", name="Builtin").is_checked()
        panel = page.locator("article._test_panel")
        if test and test != chip:  # 網頁版沒有 ALU 的測試選單，要從資料夾按鈕載入
            await panel.get_by_text("📂").click()
            dialog = page.locator("article.file-select")
            await dialog.locator(".files-container button", has_text="02").dblclick()
            await dialog.locator(".files-container button", has_text=f"{test}.tst").click()
            await dialog.get_by_role("button", name="Select", exact=True).click()
            await page.wait_for_timeout(800)
        if test:
            await panel.get_by_text(f"File name: {test}.tst").wait_for(timeout=5000)
        await panel.locator('[data-tooltip="Run"]').click()
        await page.get_by_text(OK).wait_for(timeout=35000)
        await panel.get_by_text("Output File").click()
        if chip == "ALU":  # HDL 較長，捲到 PARTS
            await page.mouse.move(400, 500)
            await page.mouse.wheel(0, 5000)
            await page.wait_for_timeout(1500)
        await page.mouse.move(700, 5)
        await page.wait_for_timeout(700)
        await page.screenshot(path=ROOT / "screenshots" / f"{n:02d}_{name}.png")
        return f"PASS  {name}"
    except Exception as e:
        await page.screenshot(path=ROOT / "screenshots" / f"FAIL_{name}.png")
        return f"FAIL  {name}: {str(e)[:300]}"
    finally:
        await ctx.close()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        res = await asyncio.gather(*(shoot(browser, i, *j) for i, j in enumerate(JOBS, 1)
                                     if not sys.argv[1:] or (j[1] or j[0]) in sys.argv[1:]))
        await browser.close()
    print(*res, sep="\n")
    sys.exit(any(r.startswith("FAIL") for r in res))

asyncio.run(main())
