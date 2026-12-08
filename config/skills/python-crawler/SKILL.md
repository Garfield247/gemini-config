---
name: python-crawler
description: >-
  Python 3.10+ 网络爬虫、逆向解析、反反爬对抗与大规模数据采集工程规范技能。
  当任务涉及网页抓取、接口协议逆向、httpx/curl_cffi 采集、Playwright 动态渲染或反爬代理池对抗时自动激活。
  涵盖协议逆向优先原则、httpx 异步连接池与并发限流 (Semaphore)、Playwright 动态渲染与资源拦截优化、
  TLS/JA3 指纹伪装 (curl_cffi)、代理池轮换、传输层瞬态退避重试 (Tenacity 白名单) 及强制 Docstring 请求/响应样例工程红线。
---

# Python 3.10+ 网络爬虫与数据采集工程规范 (Python Crawler Mastery Skill)

本技能定义了构建高并发、高弹性、抗反爬 Python 网络爬虫流水线时的架构准则、质量红线与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **逆向协议优先原则 (Reverse-Engineering First)**：
   - 抓包分析 XHR/Fetch/WebSocket 协议**优先于**解析 HTML，更优先于 Headless 浏览器渲染；
   - 杜绝在未抓包分析 API 前盲目拉起 Playwright/Selenium。
2. 🚨 **强制 Docstring 携带真实请求/响应样例 (Sample Rule)**：
   - 所有封装网络请求与数据提取的函数，**必须在 Docstring 中包含真实的 Request Sample 与 Response Sample**；
   - 字段变动时以 Docstring 中的标准报文为唯一核对仲裁依据。
3. 🚨 **异步连接池、并发限流与传输层重试白名单门禁**：
   - 严禁每次请求新建 `httpx.AsyncClient`，必须复用单例保持长连接热活并配置显式超时；
   - 必须通过 `asyncio.Semaphore` 限制并发窗口；
   - **重试白名单边界**：`tenacity` 指数退避重试**仅限捕获网络传输层瞬态异常与明确频控（`httpx.TransportError` / `TimeoutException` / HTTP `429, 502, 503, 504`，最大重试 ≤ 3 次）**；**严禁对 HTTP 400/401/404 或 Pydantic 数据解析/业务校验异常进行自动重试或静默吞异常**。
4. 🚨 **Playwright 降载与防御性解析**：
   - 使用 Playwright 时**必须挂载路由拦截**，阻断图片、媒体、字体等无关资源（降低 70%+ 负载）；
   - 页面等待严禁无脑 `networkidle`（防持续心跳挂死）；数据提取统一使用 `selectolax` + Pydantic 强类型校验解析。

---

## 2. 标准开发工作流 (Standard Workflow)

1. **抓包勘测**：通过 DevTools 锁定目标数据真实的 XHR/JSON 接口与入参加密逻辑；
2. **契约记录**：在抓取函数顶部 Docstring 中记录标准 Request/Response 样例；
3. **异步封装**：使用 `httpx.AsyncClient` + `Semaphore` 实现带限流与传输层白名单重试的采集器；
4. **防御提取**：利用 `selectolax` 解析并转录为 Pydantic 强类型 Item（校验失败立即抛出暴露，不静默兜底）；
5. **风控应对**：遇 TLS 阻断切换至 `curl_cffi`，遇动态混淆加密接入 Playwright + Stealth。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

根据具体涉及的业务场景，**按需查阅 `references/` 目录下的专门规约**，禁止一次性全量加载：

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **选型矩阵与契约样例** | [01_technology_matrix_and_docstrings.md](references/01_technology_matrix_and_docstrings.md) | • HTTP / 指纹伪装 / Headless 浏览器选型矩阵<br>• 强制 Docstring 请求与响应真实样例范式 |
| **异步并发与退避重试** | [02_async_concurrency_and_tenacity.md](references/02_async_concurrency_and_tenacity.md) | • `httpx.AsyncClient` 连接池与超时配置<br>• `asyncio.Semaphore` 信号量精准限流<br>• Tenacity 传输层瞬态异常白名单退避重试 |
| **Playwright 优化与隐身**| [03_playwright_optimization_and_stealth.md](references/03_playwright_optimization_and_stealth.md) | • 静态资源拦截削减 70%+ 资源负载<br>• 自动化驱动标记抹除与 Stealth 隐身机制<br>• `domcontentloaded` + 选择器显式等待 |
| **防御性解析与布隆判重** | [04_defensive_parsing_and_bloom_filter.md](references/04_defensive_parsing_and_bloom_filter.md) | • `selectolax` C 内核安全提取与 Pydantic 清洗<br>• Redis 布隆过滤器千万级判重与断点续爬检查点 |
| **反反爬排障速查武器库** | [05_anti_scraping_troubleshooting.md](references/05_anti_scraping_troubleshooting.md) | • HTTP 403 (TLS/JA3)、429 频控速查<br>• Playwright 超时挂死排障矩阵 |
