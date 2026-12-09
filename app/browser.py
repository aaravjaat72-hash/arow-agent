from urllib.parse import urlparse
from fastapi import HTTPException
from playwright.async_api import async_playwright
from app.config import settings

def validate_url(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or not host:
        raise HTTPException(status_code=400, detail="Only HTTPS URLs are permitted")
    allowed = settings.allowed_hosts
    if not any(host == item or host.endswith("." + item) for item in allowed):
        raise HTTPException(status_code=403, detail="This host is not in BROWSER_ALLOWED_HOSTS")
    return url

async def inspect_page(url: str) -> dict:
    safe_url = validate_url(url)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=settings.browser_headless)
        page = await browser.new_page()
        try:
            await page.goto(safe_url, wait_until="domcontentloaded", timeout=30000)
            result = {"url": page.url, "title": await page.title(),
                      "text": (await page.locator("body").inner_text())[:12000]}
            return result
        finally:
            await browser.close()
