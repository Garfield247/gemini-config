# 建表与字段设计黄金军规 (Schema Design Standards)

## 1. 存储引擎、字符集与基础规约

```mermaid
graph TD
    A["新建数据库表"] --> B["1. 存储引擎: 强制 InnoDB"]
    A --> C["2. 字符集与排序规则: utf8mb4 / utf8mb4_unicode_ci"]
    A --> D["3. 主键铁律: 无符号自增整型 bigint unsigned (聚簇索引)"]
    A --> E["4. 字段强约束: 强制 NOT NULL + 业务默认值 DEFAULT"]
    A --> F["5. 审计三件套: id, created_at, updated_at"]
```

1. **命名与外键**：小写蛇形 `snake_case`，复数表名；**严禁物理外键约束 (`FOREIGN KEY`)**，关联一律在业务层保证，杜绝高并发级联死锁；
2. **主键铁律**：主键必须为单列自增 `bigint unsigned`，**绝对禁止使用无序 UUID / MD5 字符串作为主键**（防止频繁触发 B+ 树剧烈页面分裂与磁盘碎片）。

---

## 2. 字段选型与空值规约

1. **强制声明 `NOT NULL` 与默认值**：
   - 所有字段**必须显式声明 `NOT NULL DEFAULT ''` 或 `DEFAULT 0`**；
   - 允许为 `NULL` 的列会导致额外空值标记位、索引统计算法失效与三值逻辑陷阱；
2. **金额与数值精确性**：
   - 金额**强制使用 `decimal(18, 4)` 或转为“分/厘”存储为 `bigint`**，严禁使用 `float`/`double`（防浮点精度丢失）；
3. **审计时间戳三件套**：
   ```sql
   `created_at` datetime(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
   `updated_at` datetime(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间'
   ```
