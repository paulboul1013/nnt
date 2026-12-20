"""在官方網頁版模擬器測試 chips/*.hdl，截圖存到 screenshots/。"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
URL = "https://nand2tetris.github.io/web-ide/chip"
OK = "Simulation successful: The output file is identical to the compare file"
CHIPS = "Not And Or Xor Mux DMux Not16 And16 Or16 Mux16 Or8Way Mux4Way16 Mux8Way16 DMux4Way DMux8Way".split()

async def select(page, chip):
    await page.wait_for_selector('[data-testid="chip-picker"]')
    await page.wait_for_timeout(1500)
    await page.select_option('[data-testid="chip-picker"]', label=chip)
    await page.wait_for_timeout(800)

async def shoot(browser, n, chip, sem):
    async with sem:
        ctx = await browser.new_context(viewport={"width": 1500, "height": 1500})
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
            await panel.locator('[data-tooltip="Run"]').click()
            await page.get_by_text(OK).wait_for(timeout=25000)
            await panel.get_by_text("Output File").click()
            await page.mouse.move(700, 5)
            await page.wait_for_timeout(700)
            await page.screenshot(path=ROOT / "screenshots" / f"{n:02d}_{chip}.png")
            return f"PASS  {chip}"
        except Exception as e:
            await page.screenshot(path=ROOT / "screenshots" / f"FAIL_{chip}.png")
            return f"FAIL  {chip}: {str(e)[:200]}"
        finally:
            await ctx.close()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        sem = asyncio.Semaphore(4)
        res = await asyncio.gather(*(shoot(browser, i, c, sem) for i, c in enumerate(CHIPS, 1)))
        await browser.close()
    print(*res, sep="\n")
    sys.exit(any(r.startswith("FAIL") for r in res))

asyncio.run(main())
