# 爬虫技术选型矩阵与 Docstring 契约样例铁律 (Selection & Docstring Rule)

## 1. 采集技术选型矩阵

| 业务场景需求 | 推荐架构方案 | 核心库 / 工具 | 禁用 / 淘汰方案 |
| :--- | :---: | :--- | :--- |
| **标准 REST/JSON 接口** | 纯异步 HTTP 客户端 | `httpx.AsyncClient` | `requests` (同步阻塞事件循环) |
| **强反爬 / TLS 指纹校验** | 浏览器 TLS 指纹伪装 | `curl_cffi` (模拟 Chrome/Safari TLS 握手) | 默认 Python `urllib` / `ssl` |
| **复杂前端加密 / 动态渲染** | 异步 Headless 浏览器 | `playwright.async_api` | `selenium` (笨重且特征明显易被识破) |
| **HTML/XML DOM 高速解析** | C 语言内核快速解析 | `selectolax` (Lexbor) / `lxml` | 纯正则表达式解析复杂动态 HTML |
| **容错与退避重试** | 随机抖动指数退避 | `tenacity` | 裸 `while True` 死循环重试 |

---

## 2. 🚨 强制 Docstring 携带真实请求与响应样例 (Sample Rule)

所有封装网络请求与数据解析的方法，**必须在函数注释中附带完整的 Request Sample 与 Response Sample**，以便页面结构变动时快速核对：

```python
async def fetch_product_detail(item_id: str, client: httpx.AsyncClient) -> dict:
    """获取商品详情与实时库存价格
    
    Request Sample:
        Method: GET
        URL: https://api.example.com/v1/products/detail?id=P100293&lang=zh_CN
        Headers:
            User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36
            Accept: application/json
            X-Client-Version: 2.4.0

    Response Sample:
        Status: 200 OK
        Body:
        {
            "code": 0,
            "msg": "success",
            "data": {
                "id": "P100293",
                "title": "无线降噪耳机 Pro",
                "price": 299.00,
                "stock": 142
            }
        }
    """
    url = "https://api.example.com/v1/products/detail"
    params = {"id": item_id, "lang": "zh_CN"}
    resp = await client.get(url, params=params)
    resp.raise_for_status()
    return resp.json()
```
