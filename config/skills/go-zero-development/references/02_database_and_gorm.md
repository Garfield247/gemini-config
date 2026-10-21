# 数据库存储、GORM 与分表自愈参考手册

# 4. 领域枚举与强类型转换规范 (`pkg/enums/`)

### 4.1 核心三层映射架构
在微服务数据流转中，枚举必须建立严密的三层映射机制：

```text
数据库底层 (MySQL)   Go 业务代码层 (Logic/Model)   外部网络传输 (HTTP/WS JSON)
   tinyint unsigned  ←───────────────→  Go 强类型枚举  ←─────────────────→  英文语义化字符串 (string)
  (1, 2, 3...)                       (StatusActive)                         ("active", "disabled")
```

1. **数据库底层**：强制使用 **`tinyint unsigned`**（`0` 预留为 Unknown，有效业务值从 `1` 开始，禁止魔法数字）；
2. **Go 代码层**：统一收敛在 `pkg/enums/` 下定义强类型（如 `type UserStatus uint8`），实现 `json.Marshaler` / `json.Unmarshaler` 以及 `sql/driver` 的 `Value` / `Scan` 接口，实现自动无感双向转换；
3. **外部传输 (HTTP / WS JSON)**：强制对外呈现为 **英文语义化字符串（`string`）**，易读且防止枚举数值调整破坏前端解析；
4. **严禁魔法数字与魔法字符串**：业务代码中严禁出现 `if status == "active"` 或 `if status == 1`，必须使用强类型枚举方法（如 `userStatus.IsActive()`、`orderStatus.CanCancel()`）。

---


---

# 13. 数据库与持久化规范 - MySQL

1. **字符集与 Emoji 原生支持**：
   - 数据表字符集必须设为 **`utf8mb4`**，排序规则为 **`utf8mb4_unicode_ci`**，确保各类 Emoji 表情无损存储；
2. **主键与审计字段标准**：
   - 主键统一采用 `id bigint unsigned NOT NULL AUTO_INCREMENT PRIMARY KEY`；
   - 业务表必须包含标准审计字段：`created_at`, `updated_at`, `deleted_at`；
3. **统一持久化选型**：严格使用项目既有抽象（GORM 或 go-zero 内置 sqlc/model），严禁在同一模块混用多套 ORM；
4. **所有表和字段必须具备详尽的中文注释**。

---


---

# 14. GORM / GORM Gen 工程规范

### 14.1 防 SQL 注入与参数化查询
```go
// 正确：参数化查询
db.WithContext(ctx).Where("user_id = ?", userID).First(&user)

// 严禁：字符串拼接防注入漏洞！
db.Where(fmt.Sprintf("user_id = %d", userID)) // 绝对禁止！
```

### 14.2 零值陷阱与精准更新
- GORM 使用 Struct 更新时默认会**忽略所有零值字段**（`0`, `false`, `""`）：
  ```go
  // 正确：明确指定 Select 字段或使用 map
  db.Model(&user).Select("Age", "Status").Updates(User{Age: 0, Status: false})
  // 或
  db.Model(&user).Updates(map[string]any{"age": 0, "status": false})
  ```

### 14.3 杜绝无条件全表更新或删除
执行 `Delete` 或 `Update` 必须确保带有明确的 `Where` 条件，防范全表被误清空。

### 14.4 事务标准闭包范式
```go
err := db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
    if err := tx.Create(&order).Error; err != nil {
        return fmt.Errorf("create order: %w", err)
    }
    if err := tx.Model(&inventory).Where("item_id = ? AND stock >= ?", itemID, num).
        UpdateColumn("stock", gorm.Expr("stock - ?", num)).Error; err != nil {
        return fmt.Errorf("deduct stock: %w", err)
    }
    return nil
})
```
- **严禁**将单次读操作包装在事务中（无意义消耗 DB 连接池与锁资源）。

---


---

# 15. 数据库按月分表规范与自愈机制 (Monthly Sharding)

针对日志、流水等单调持续膨胀的大数据量表：
1. **动态表名计算**：通过统一工具函数（如 `GetOpLogTableName(t time.Time)`）按月格式化物理表名（如 `operation_logs_202609`）；
2. **定时预建 + 写入自愈**：
   - 后台 Worker 每月 25 日预建下月物理表；
   - 写入层捕获 MySQL `Error 1146 (Table doesn't exist)` 异常时，自动触发 DDL 补建表并执行重试自愈；
3. **跨月查询约束**：跨月多表查询采用 `UNION ALL` 拼接，业务层必须强制限制跨度（通常不超过 3 个月）。

---


---

# 16. MongoDB 规范

- 所有 MongoDB 操作首个参数必须显式传递 `ctx`；
- 正确区分“数据不存在”与“系统故障”，将 `mongo.ErrNoDocuments` 转化为明确的业务 NotFound 状态。

---

