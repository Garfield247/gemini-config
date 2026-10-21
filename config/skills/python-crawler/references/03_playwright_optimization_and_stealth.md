# Playwright 动态渲染降本优化与反反爬 Stealth (Playwright Optimization)

## 1. 资源拦截优化（削减 70%+ 无效带宽与 CPU 开销）

当必须通过 Playwright 驱动渲染执行 JS 解密时，必须安装路由拦截器阻断无关图片、字体与上报打点：

```python
from playwright.async_api import async_playwright, Route, Request

async def handle_route_intercept(route: Route, request: Request):
    # 阻断静态图片、字体、音视频与埋点请求
    if request.resource_type in ["image", "media", "font", "stylesheet"]:
        await route.abort()
    elif "analytics" in request.url or "tracker" in request.url:
        await route.abort()
    else:
        await route.continue_()
```

---

## 2. 自动化特征抹除与 Stealth 隐身挂载

```python
async def render_dynamic_content(target_url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled", # 抹除驱动标记
                "--disable-dev-shm-usage"
            ]
        )
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        # 抹除 window.navigator.webdriver 标志位
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = { runtime: {} };
        """)

        await page.route("**/*", handle_route_intercept)
        # 严禁盲目使用 networkidle，优先使用 domcontentloaded + wait_for_selector
        await page.goto(target_url, wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_selector("div.target-content", timeout=10000)
        content = await page.content()
        await browser.close()
        return content
```
