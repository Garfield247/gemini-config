# 反反爬对抗排障速查与诊断武器库 (Anti-Scraping Troubleshooting)

## 1. 常见封禁现象与根本原因排查矩阵

| 现象状态 | 根本原因剖析 (RCA) | 诊断与处置武器 |
| :--- | :--- | :--- |
| **HTTP 403 Forbidden** | 触发 Cloudflare/Akamai WAF 规则，或 TLS/JA3 指纹特征被识别 | 切换至 `curl_cffi` 模拟真实浏览器 TLS 握手；检查 UA 与 Client Hints 矩阵是否一致 |
| **HTTP 429 Too Many Requests** | 触发针对单 IP / Token 的滑动窗口频控阈值 | 调小 `asyncio.Semaphore` 信号量；加入 Tenacity 指数抖动退避；轮换代理 IP 池 |
| **HTTP 200 返回滑块/风控挑战** | 行为模式触发防刷风控（如鼠标轨迹缺失、请求过于匀速） | 抓包逆向滑块参数，或接入 Playwright 驱动执行自动化轨迹模拟 |
| **Playwright `networkidle` 挂死** | 目标站点包含持续心跳轮询或埋点请求，网络永远无法进入 Idle | 降级为 `wait_until="domcontentloaded"`，配合 `page.wait_for_selector` 显式等待 |
| **提取字段全部返回空值/None** | 目标页面前端升级，Class 名称被混淆更替 | 核对函数 Docstring 中的 Response Sample，重新定位 CSS 选择器 |
