# 防御性数据解析与大规模去重检查点 (Defensive Extraction & Checkpoint)

## 1. `selectolax` 高性能防御性解析范式

```python
from selectolax.parser import HTMLParser
from pydantic import BaseModel, Field

class ArticleItem(BaseModel):
    title: str = Field(..., description="文章标题")
    author: str = Field(default="未知作者", description="作者名称")
    read_count: int = Field(default=0, description="阅读量")

def parse_article_html(html_text: str) -> list[ArticleItem]:
    tree = HTMLParser(html_text)
    articles: list[ArticleItem] = []

    for node in tree.css("div.article-card"):
        # 安全防御提取：通过安全导航获取文本，节点缺失时不崩溃
        title_node = node.css_first("h2.title")
        if not title_node:
            continue
        title = title_node.text(strip=True)

        author_node = node.css_first("span.author-name")
        author = author_node.text(strip=True) if author_node else "未知作者"

        read_node = node.css_first("span.views")
        raw_views = read_node.text(strip=True) if read_node else "0"
        read_count = int(raw_views) if raw_views.isdigit() else 0

        articles.append(ArticleItem(title=title, author=author, read_count=read_count))

    return articles
```

---

## 2. 大规模判重与断点续爬检查点

1. **Redis 布隆判重 (Bloom Filter)**：面对千万级采集，严禁在 Python 内存维护大 `set`（防 OOM），统一接入 RedisBloom 对 URL 进行判重；
2. **任务检查点 (Checkpointing)**：每消费完一个批次向 Redis 记录游标 Cursor，服务宕机后无缝断点续跑。
