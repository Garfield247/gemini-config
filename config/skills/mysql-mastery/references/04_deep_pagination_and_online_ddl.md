# 深分页优化与大表无锁 DDL 热变更 (Pagination & DDL)

## 1. 深分页延迟关联与游标优化

- **子查询延迟关联 (Deferred Join)**：
  ```sql
  -- 先走覆盖索引查出 ID，再通过内连接主键回表取 20 条
  SELECT o.* FROM orders o
  INNER JOIN (
      SELECT id FROM orders WHERE uid = 100 ORDER BY id LIMIT 1000000, 20
  ) tmp ON o.id = tmp.id;
  ```
- **游标分页 (Seek Method)**：
  ```sql
  -- 记录上次查询最大 ID，直接索引定位
  SELECT * FROM orders WHERE uid = 100 AND id > 1000000 ORDER BY id ASC LIMIT 20;
  ```

---

## 2. 大表无锁 DDL 热变更规范

单表行数超过 500 万行或物理文件大于 5GB 时：
- **严禁直接执行 `ALTER TABLE`**（避免长时间锁表和主从复制延迟）；
- 必须使用成熟的无锁热更工具：**`gh-ost`**（基于 Binlog 监听，主库负载低）或 **`pt-online-schema-change`**。
