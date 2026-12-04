import asyncio
import os
from contextlib import asynccontextmanager
from typing import Optional
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
from playwright.async_api import async_playwright, Browser, Page, Playwright

playwright: Optional[Playwright] = None
browser: Optional[Browser] = None
page: Optional[Page] = None
browser_lock = asyncio.Lock()
browser_error: Optional[str] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global playwright, browser, page, browser_error
    try:
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(
            headless=False,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-networking",
                "--window-size=1440,900",
            ],
        )
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()
        await page.goto("about:blank")
        browser_error = None
    except Exception as exc:
        browser_error = f"{type(exc).__name__}: {exc}"
    yield
    if browser:
        await browser.close()
    if playwright:
        await playwright.stop()


app = FastAPI(title="Remote Browser Control", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="/app/app/static"), name="static")


class NavigateRequest(BaseModel):
    url: HttpUrl


def require_token(authorization: Optional[str] = Header(default=None)):
    expected = os.getenv("BROWSER_API_TOKEN", "")
    if not expected:
        raise HTTPException(status_code=503, detail="BROWSER_API_TOKEN is not configured")
    if authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Invalid or missing bearer token")


def get_page() -> Page:
    if browser is None or page is None or browser.is_connected() is False:
        raise HTTPException(status_code=503, detail=browser_error or "Browser is not ready")
    return page


@app.get("/health")
async def health():
    return {"ok": True, "service": "remote-browser-control"}


@app.get("/")
async def dashboard():
    return FileResponse("/app/app/static/index.html")


@app.get("/api/status", dependencies=[Depends(require_token)])
async def status():
    current = get_page()
    return {
        "browser": "chromium",
        "connected": browser.is_connected() if browser else False,
        "title": await current.title(),
        "url": current.url,
        "error": browser_error,
    }


@app.post("/api/navigate", dependencies=[Depends(require_token)])
async def navigate(body: NavigateRequest):
    global page
    target = str(body.url)
    parsed = urlparse(target)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise HTTPException(status_code=400, detail="Only public HTTP and HTTPS URLs are supported")
    async with browser_lock:
        current = get_page()
        try:
            await current.goto(target, wait_until="domcontentloaded", timeout=45000)
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Navigation failed: {type(exc).__name__}")
        return {"ok": True, "url": current.url, "title": await current.title()}


@app.post("/api/back", dependencies=[Depends(require_token)])
async def go_back():
    async with browser_lock:
        current = get_page()
        await current.go_back(wait_until="domcontentloaded", timeout=30000)
        return {"ok": True, "url": current.url, "title": await current.title()}


@app.post("/api/reload", dependencies=[Depends(require_token)])
async def reload():
    async with browser_lock:
        current = get_page()
        await current.reload(wait_until="domcontentloaded", timeout=30000)
        return {"ok": True, "url": current.url, "title": await current.title()}


@app.get("/api/screenshot", dependencies=[Depends(require_token)])
async def screenshot():
    async with browser_lock:
        current = get_page()
        image = await current.screenshot(type="png", full_page=False)
        return Response(content=image, media_type="image/png")
