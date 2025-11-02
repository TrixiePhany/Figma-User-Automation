import asyncio, os, time
from playwright.async_api import async_playwright

class ExecutionLayer:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._ctx = None
        self.page = None

    async def __aenter__(self):
        self.pw = await async_playwright().start()
        browser = await self.pw.chromium.launch(headless=self.headless)
        self._ctx = await browser.new_context()
        self.page = await self._ctx.new_page()
        return self

    async def __aexit__(self, *exc):
        await self._ctx.close()
        await self.pw.stop()

    async def login(self, url, email_sel, pass_sel, submit_sel, email, password):
        await self.page.goto(url)
        await self.page.fill(email_sel, email)
        await self.page.fill(pass_sel, password)
        await self.page.click(submit_sel)
        # MFA: human-in-the-loop pause (or integrate TOTP/Push handlers)
        if os.getenv("MFA_PAUSE") == "1":
            print("🔒 Waiting for MFA… (press Enter to continue)")
            input()
        await self.page.wait_for_load_state("networkidle")

    async def click(self, selector):
        await self.page.click(selector)

    async def fill(self, selector, text):
        await self.page.fill(selector, text)

    async def select_dropdown_by_text(self, text):
        # Generic dropdown open and select by text
        await self.page.keyboard.press("Enter")  # open if focused
        await self.page.locator(f'text="{text}"').first.click()

    async def wait_for_any_text(self, texts, timeout=8000):
        for t in texts:
            try:
                await self.page.get_by_text(t, exact=False).wait_for(timeout=timeout)
                return t
            except:
                continue
        return None

    async def inner_html(self):
        return await self.page.content()

    async def screenshot(self, path):
        await self.page.screenshot(path=path, full_page=True)

    async def find_and_click_text_any(self, candidates):
        for t in candidates:
            loc = self.page.get_by_text(t, exact=False).first
            if await loc.count() > 0:
                await loc.click()
                return True
        return False
#(Playwright) + secure login