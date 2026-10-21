# 数据库存储、goctl sqlx、GORM 与迁移治理参考手册

## 1. 持久层架构选型：`goctl + sqlx` vs `GORM / GORM Gen`

在 go-zero 生态中，持久层遵循**“高并发基建”**与**“复杂业务编排”**的动静分流架构：

| 维度 | 流派 A：`goctl model + sqlx` (内置官方) | 流派 B：`GORM / GORM Gen` (生态扩展) |
| :--- | :--- | :--- |
| **核心优势** | **极致性能、零反射、原生自带行级缓存一致性** (`sqlc`) | **链式查询、开发效率高、强类型代码生成、富关联加载** |
| **最大痛点** | 动态拼接复合查询（如后台复杂筛选列表）极其繁琐 | 反射有轻微性能损耗；无法直接享受开箱即用的自动缓存同步 |
| **最适合场景** | **C 端高并发核心链路**：<br/>• 消息管道、网关接入、订单状态变更、计数器<br/>• 高频单表按主键/唯一索引读写<br/>• 强依赖 Redis Cache-Aside 自动防穿透/击穿 | **B 端管理后台 / 复杂业务流**：<br/>• 多条件动态搜索、按需分页排序<br/>• 多表关联、复杂聚合统计、批量操作<br/>• 变动频繁的 SaaS 业务逻辑层 |
| **生产级架构** | **双轨协同制 (Hybrid)**：高并发核心读写走 `sqlx`；复杂管理后台走 `GORM Gen`。共享同一个 MySQL 连接池。 |

---

## 2. `goctl model + sqlx` 企业级工程标杆

### 2.1 临时目录前缀剥离与重命名规范 (`scripts/gen_model.sh`)
当数据表带有项目前缀（如 `myproj_sessions`）时，裸调 `goctl` 会生成无下划线的怪异文件名。生产级最佳实践是采用**临时目录生成 + 蛇形重命名**外挂脚本：
```bash
# 核心生成逻辑：临时目录生成 -> 剥离前缀 -> 移动覆盖 _gen.go -> 保护已有 _model.go
tmp_dir=$(mktemp -d)
goctl model mysql datasource -url="${DB_DSN}" -table="${full_table}" -dir="${tmp_dir}" -c --home="${TEMPLATE_DIR}"

# 仅覆盖更新只读生成代码
mv "${tmp_dir}/${raw_name}model_gen.go" "pkg/model/${clean_name}_model_gen.go"
sed -i '' 's/^package .*/package model/' "pkg/model/${clean_name}_model_gen.go"

# 保护业务手写逻辑：若自定义 _model.go 已存在则绝不覆盖
if [ ! -f "pkg/model/${clean_name}_model.go" ]; then
    mv "${tmp_dir}/${raw_name}model.go" "pkg/model/${clean_name}_model.go"
fi
rm -rf "${tmp_dir}"
```

### 2.2 缓存一致性与多 Key 精准双删范式
在 `*_model.go` 手写自定义更新方法时，必须严密遵循 `sqlc.CachedConn` 范式，显式收集行级缓存 Key 并执行双删：
```go
func (m *customSessionsModel) UpdateStatusAndAccount(ctx context.Context, sessionId uint64, status uint64, accountId uint64) error {
    session, err := m.FindOneBySessionId(ctx, sessionId)
    if err != nil {
        return err
    }

    // 1. 精准收集主键 Key 与业务唯一索引 Key
    idKey := fmt.Sprintf("%s%v", cacheSessionsIdPrefix, session.Id)
    sessionKey := fmt.Sprintf("%s%v", cacheSessionsSessionIdPrefix, sessionId)

    // 2. 传入 m.ExecCtx 自动执行缓存双删与 DB 更新闭环
    _, err = m.ExecCtx(ctx, func(ctx context.Context, conn sqlx.SqlConn) (sql.Result, error) {
        query := fmt.Sprintf("UPDATE %s SET `status` = ?, `account_id` = ?, `updated_at` = ? WHERE `id` = ?", m.table)
        return conn.ExecCtx(ctx, query, status, accountId, time.Now(), session.Id)
    }, idKey, sessionKey)
    return err
}
```

### 2.3 跨 Model 事务原子协调范式 (`InTx` 模式)
微服务中多表联动（如会话主表与物化投影表同频更新）必须保证原子性，通过扩展 `*InTx` 方法显式透传 `sqlx.Session`：
```go
// 1. 在 Model 接口中暴露事务执行器与 InTx 方法
type SessionsModel interface {
    TransactCtx(ctx context.Context, fn func(ctx context.Context, session sqlx.Session) error) error
    UpdateStatusInTx(ctx context.Context, session sqlx.Session, sessionId uint64, status int) error
}

// 2. Logic 层跨 Model 编排事务
err := l.svcCtx.SessionsModel.TransactCtx(ctx, func(ctx context.Context, session sqlx.Session) error {
    if err := l.svcCtx.SessionsModel.UpdateStatusInTx(ctx, session, sessionId, newStatus); err != nil {
        return err
    }
    return l.svcCtx.LatestProjectionModel.UpsertInTx(ctx, session, projectionData)
})
```

### 2.4 原生 SQL 并发守卫 (CAS 乐观更新)
在高并发乱序数据流场景下，充分发挥原生 SQL 的原子性：
```sql
INSERT INTO myproj_user_entry_latest_sessions (company_id, user_id, latest_session_id, last_msg_time)
VALUES (?, ?, ?, ?)
ON DUPLICATE KEY UPDATE
    latest_session_id = IF(VALUES(last_msg_time) >= last_msg_time, VALUES(latest_session_id), latest_session_id),
    last_msg_time = IF(VALUES(last_msg_time) >= last_msg_time, VALUES(last_msg_time), last_msg_time),
    updated_at = NOW();
```

---

## 3. GORM / GORM Gen 工程规范

### 3.1 GORM Gen 代码生成器规范 (`cmd/gen/generate.go`)
生成器置于 `cmd/gen/`，避免污染生产依赖：
```go
package main

import (
	"gorm.io/driver/mysql"
	"gorm.io/gen"
	"gorm.io/gorm"
)

func main() {
	g := gen.NewGenerator(gen.Config{
		OutPath:      "pkg/query",
		ModelPkgPath: "pkg/model",
		Mode:         gen.WithDefaultQuery | gen.WithQueryInterface,
	})
	db, _ := gorm.Open(mysql.Open("root:pass@tcp(127.0.0.1:3306)/my_db?charset=utf8mb4&parseTime=True&loc=Local"))
	g.UseDB(db)
	g.ApplyBasic(g.GenerateAllTable()...)
	g.Execute()
}
```

### 3.2 GORM 生产防踩坑黄金守则
1. **防 SQL 注入**：严禁 `db.Where(fmt.Sprintf("user_id = %d", id))`，强制参数化 `db.Where("user_id = ?", id)`；
2. **零值更新陷阱**：GORM 默认忽略 Struct 零值，更新 `0/false/""` 必须通过 `Select("field")` 或 `map[string]any`；
3. **事务标准闭包**：
   ```go
   err := db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
       if err := tx.Create(&order).Error; err != nil {
           return fmt.Errorf("create order: %w", err)
       }
       return nil
   })
   ```

---

## 4. 数据库迁移 (Migration) 与数据清洗工程规范

### 4.1 生产级三层管控架构 (`deploy/migrations/`)
```text
deploy/migrations/
├── schema/                     🔥 结构变更 (DDL)：严格纳入 Git 追踪，CI/CD 自动流水线应用
│   ├── 20261021000001_create_users_table.up.sql
│   ├── 20261021000001_create_users_table.down.sql
│   └── 20261021000002_add_snowflake_index.up.sql
│
├── data/                       🧹 历史数据清洗与回填 (Data Patch)：
│   ├── 20261021_D01_init_system_roles.sql
│   └── 20261021_D02_fix_user_snowflake_id.sql
│
└── README.md                   # 变更履历与版本记录
```

### 4.2 Makefile 自动化指令封装
```makefile
MIGRATE ?= migrate
DB_DSN_MIGRATE ?= "mysql://root:password@tcp(127.0.0.1:3306)/my_db"

.PHONY: migrate-create migrate-up migrate-down
migrate-create:
	@$(MIGRATE) create -ext sql -dir deploy/migrations/schema -seq $(NAME)

migrate-up:
	@$(MIGRATE) -path deploy/migrations/schema -database "$(DB_DSN_MIGRATE)" up

migrate-down:
	@$(MIGRATE) -path deploy/migrations/schema -database "$(DB_DSN_MIGRATE)" down 1
```

### 4.3 历史数据清洗脚本【四大绝命生产红线】
在千万级存量数据清洗时（如雪花 ID 回填）：
1. 🚨 **严禁单条大事务更新**：严禁 `UPDATE users SET ...`，必引发主从延迟、锁表卡死；
2. 🚨 **主键游标分批推进 (Chunking)**：每次仅更新 500~1000 条（`WHERE id >= ? AND id < ?`）；
3. 🚨 **批次微休止 (Throttling)**：批次间强制 `sleep 50ms`，释放锁资源让路在线流量；
4. 🚨 **必须可重入 (Idempotency)**：必须包含未清洗状态判定（`WHERE is_migrated = 0`），网络中断重跑零副作用。

---

## 5. 数据库按月分表规范与自愈机制 (Monthly Sharding)

针对日志、流水等单调持续膨胀的大数据量表：
1. **动态表名计算**：通过统一工具函数（如 `GetOpLogTableName(t time.Time)`）按月格式化物理表名（如 `operation_logs_202609`）；
2. **定时预建 + 写入自愈**：
   - 后台 Worker 每月 25 日预建下月物理表；
   - 写入层捕获 MySQL `Error 1146 (Table doesn't exist)` 异常时，自动触发 DDL 补建表并重试自愈；
3. **跨月查询约束**：跨月多表查询采用 `UNION ALL` 拼接，业务层限制跨度（不超过 3 个月）。

---

## 6. MongoDB 规范

1. **显式 Context 传递**：所有 MongoDB 操作首个参数必须传递 `ctx`；
2. **状态语义转换**：正确区分“数据不存在”与“系统故障”，将 `mongo.ErrNoDocuments` 转化为明确的业务 NotFound 状态。

---

## 7. 软删除、唯一键冲突与“原子复活 (Revival)”协议

> 🚨 **核心工程铁律**：**严禁因为存在逻辑软删除就私自删除数据库物理唯一索引 (`UNIQUE KEY`)！新建实体若命中唯一键 1062 冲突且历史数据已软删除，必须触发“原子复活 (Revival)”协议！**

### 7.1 冲突根因与架构选型机理
- **MySQL 物理死锁矛盾**：在 InnoDB 中，`UNIQUE KEY` 是建立在物理行上的二级索引约束。若业务仅标记 `is_deleted = 1`，历史数据依然占用唯一索引槽位；
- **业务死锁灾难**：当用户删除某条数据后，后续尝试重新创建同名实体时，MySQL 必将抛出 `Error 1062 (23000): Duplicate entry ... for key 'uk_...'`。用户在已删列表中看不到该数据，却无法重新创建，导致业务功能永久报废。

### 7.2 原子复活协议 (Revival Protocol) 实施 SOP
1. **防并发穿透硬防线**：表结构强制保留物理唯一索引（如 `uk_company_username(company_id, username)`），严禁移除物理唯一约束；
2. **新建冲突智能捕获**：
   - 插入数据时捕获 MySQL 1062 错误（`mysql.MySQLError.Number == 1062`）；
   - 按唯一键反查命中冲突的物理行：
     - 若该行 `is_deleted == 0`：说明业务真实重复，向用户抛出明确的“名称/编号已存在”业务错误；
     - 若该行 `is_deleted == 1`：判定为**历史软删除冲突，立即激活“原子复活”协议**；
3. **原子复活与属性覆写**：
   - 抹除删除状态：设置 `is_deleted = 0`, `deleted_at = NULL`；
   - 覆写最新业务字段：更新为当前请求的属性与配置；
   - 审计责任人流转：**保留原始 `created_at` 与 `created_by`，将当前操作人记为 `updated_by`，`updated_at = NOW()`**。

### 7.3 核心实体“审计六件套”标准 DDL
```sql
`created_at`  datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
`created_by`  bigint unsigned NOT NULL DEFAULT 0 COMMENT '创建人ID',
`updated_at`  datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
`updated_by`  bigint unsigned NOT NULL DEFAULT 0 COMMENT '更新人ID',
`deleted_at`  datetime DEFAULT NULL COMMENT '软删除时间戳',
`is_deleted`  tinyint unsigned NOT NULL DEFAULT 0 COMMENT '逻辑删除标记: 0正常, 1已删除',
KEY `idx_is_deleted` (`is_deleted`)
```

