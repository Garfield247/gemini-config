# 数据库存储、goctl sqlx、GORM 与迁移治理参考手册

## 1. 持久层选型：`goctl + sqlx` vs `GORM / GORM Gen`

go-zero 持久层遵循**“高并发基建”**与**“复杂业务编排”**动静分流架构：

| 维度 | 流派 A：`goctl model + sqlx` (内置官方) | 流派 B：`GORM / GORM Gen` (生态扩展) |
| :--- | :--- | :--- |
| **核心优势** | **极致性能、零反射、原生自带行级缓存一致性** (`sqlc`) | **链式查询、开发效率高、强类型代码生成、富关联加载** |
| **最适场景** | **C 端高并发核心链路**：消息管道、网关接入、状态机流转、高频计数 | **B 端复杂业务**：管理后台动态组合筛选、报表统计、批量导入导出 |
| **架构实践** | **双轨协同制 (Hybrid)**：C 端高并发核心读写走 `sqlx`；复杂后台走 `GORM Gen`，共享 MySQL 连接池。 |

---

## 2. `goctl model + sqlx` 企业级工程标杆

### 2.1 临时目录前缀剥离与重命名规范 (`scripts/gen_model.sh`)
带业务前缀的表（如 `myproj_sessions`）通过临时目录重命名消除无下划线丑陋文件名，且**仅覆盖 `_gen.go`，严格保护已有 `_model.go`**：
```bash
tmp_dir=$(mktemp -d)
goctl model mysql datasource -url="${DB_DSN}" -table="${full_table}" -dir="${tmp_dir}" -c --home="${TEMPLATE_DIR}"
mv "${tmp_dir}/${raw_name}model_gen.go" "pkg/model/${clean_name}_model_gen.go"
sed -i '' 's/^package .*/package model/' "pkg/model/${clean_name}_model_gen.go"
if [ ! -f "pkg/model/${clean_name}_model.go" ]; then
    mv "${tmp_dir}/${raw_name}model.go" "pkg/model/${clean_name}_model.go"
fi
rm -rf "${tmp_dir}"
```

### 2.2 缓存一致性多 Key 双删与跨 Model 事务 (`InTx`)
```go
// 1. 显式收集多 Key 传入 ExecCtx 执行自动双删
idKey := fmt.Sprintf("%s%v", cacheSessionsIdPrefix, session.Id)
sessionKey := fmt.Sprintf("%s%v", cacheSessionsSessionIdPrefix, sessionId)
_, err = m.ExecCtx(ctx, func(ctx context.Context, conn sqlx.SqlConn) (sql.Result, error) {
    query := fmt.Sprintf("UPDATE %s SET `status` = ?, `updated_at` = ? WHERE `id` = ?", m.table)
    return conn.ExecCtx(ctx, query, status, time.Now(), session.Id)
}, idKey, sessionKey)

// 2. 跨 Model 事务原子绑定 (显式透传 sqlx.Session)
err := l.svcCtx.SessionsModel.TransactCtx(ctx, func(ctx context.Context, session sqlx.Session) error {
    if err := l.svcCtx.SessionsModel.UpdateStatusInTx(ctx, session, sessionId, newStatus); err != nil {
        return err
    }
    return l.svcCtx.LatestProjectionModel.UpsertInTx(ctx, session, projectionData)
})
```

### 2.3 CAS 乱序消息乐观守卫
高并发长连接乱序到达场景，利用 MySQL 原子 `IF` 表达式无锁守卫：
```sql
INSERT INTO user_entry_latest_sessions (company_id, user_id, latest_session_id, last_msg_time)
VALUES (?, ?, ?, ?)
ON DUPLICATE KEY UPDATE
    latest_session_id = IF(VALUES(last_msg_time) >= last_msg_time, VALUES(latest_session_id), latest_session_id),
    last_msg_time = IF(VALUES(last_msg_time) >= last_msg_time, VALUES(last_msg_time), last_msg_time),
    updated_at = NOW();
```

---

## 3. GORM / GORM Gen 黄金守则

1. **防 SQL 注入**：严禁 `Where(fmt.Sprintf(...))`，强制参数化 `Where("user_id = ?", id)`；
2. **防零值丢失**：更新 `0 / false / ""` 必须通过 `Select("field")` 或 `map[string]any`；
3. **独立生成器**：代码生成器入口置于 `cmd/gen/generate.go`，避免污染生产依赖；
4. **标准闭包事务**：`db.WithContext(ctx).Transaction(func(tx *gorm.DB) error { ... })`。

---

## 4. 数据库迁移 (Migration) 与存量洗数红线

### 4.1 `deploy/migrations/` 三层管控架构
- `schema/`：结构变更 DDL（`*.up.sql` / `*.down.sql`），严格纳入 Git 追踪与 CI/CD 自动化应用；
- `data/`：历史数据清洗补丁（`*.sql`）；
- `README.md`：记录数据库变更版本日志。

### 4.2 存量数据清洗四大绝命红线
1. 🚨 **严禁单条大事务更新**：严禁无游标 `UPDATE users SET ...`，必引发从库复制延迟与锁表；
2. 🚨 **主键游标分批 (Chunking)**：每次仅更新 500~1000 条（`WHERE id >= ? AND id < ?`）；
3. 🚨 **批次微休止 (Throttling)**：批次间强制 `sleep 50ms` 让路在线流量；
4. 🚨 **必须可重入 (Idempotency)**：必须带未清洗状态过滤（`WHERE is_migrated = 0`），中断重跑零副作用。

---

## 5. 软删除与唯一键冲突“原子复活 (Revival)”协议

> 🚨 **核心红线**：严禁为了避让软删除而删除物理唯一键 (`UNIQUE KEY`)！

### 5.1 冲突原子复活 SOP
1. **保留物理唯一索引**：表结构强制保留物理唯一键兜底并发防重；
2. **捕获 1062 判定**：新建时捕获 MySQL 1062 冲突：
   - 冲突行 `is_deleted == 0`：说明业务真实重复，抛出业务错误；
   - 冲突行 `is_deleted == 1`：判定为历史已删数据冲突，**触发原子复活**；
3. **复活与责任人流转**：
   - 抹除删除状态：`is_deleted = 0`, `deleted_at = NULL`；
   - 覆写最新属性：更新为当前请求配置；
   - 审计流转：**保留原始 `created_at` 与 `created_by`，当前操作人记为 `updated_by`，`updated_at = NOW()`**。

### 5.2 核心主实体“审计六件套”标准 DDL
```sql
`created_at`  datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
`created_by`  bigint unsigned NOT NULL DEFAULT 0 COMMENT '创建人ID',
`updated_at`  datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
`updated_by`  bigint unsigned NOT NULL DEFAULT 0 COMMENT '更新人ID',
`deleted_at`  datetime DEFAULT NULL COMMENT '软删除时间戳',
`is_deleted`  tinyint unsigned NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0正常, 1已删除',
KEY `idx_is_deleted` (`is_deleted`)
```

---

## 6. 按月动态分表与自愈机制 (Monthly Sharding)

1. **统一工具计算表名**：`GetOpLogTableName(t time.Time)` 格式化物理表名（如 `operation_logs_202610`）；
2. **预建 + 写入自愈**：每月 25 日预建下月表；写入捕获 `Error 1146 (Table doesn't exist)` 异常时自动补建表并重试；
3. **跨月查询约束**：跨月查询采用 `UNION ALL`，业务层强制限制跨度不超过 3 个月。

---

## 7. 领域枚举强类型三层映射体系 (Domain Enums Architecture)

### 7.1 三层映射架构拓扑与核心原则
全系统严格遵循**“底层存储数值化、代码层强类型化、外层传输语义化”**的三层转换设计：

```mermaid
flowchart LR
    A["MySQL 8.0 数据库<br/>(tinyint unsigned)<br/>存储紧凑 / 索引高效"] <-->|"sql.Scanner / driver.Valuer<br/>(pkg/enums/)"| B["Go 微服务内存模型<br/>(强类型 type Xxx uint8)<br/>具备类型安全与高内聚领域谓词"]
    B <-->|"json.Marshaler / json.Unmarshaler<br/>(pkg/enums/)"| C["HTTP / WebSocket 协议<br/>(语义化 string)<br/>前端易读 / 调试友好"]
```

1. **数据库底层**：强制采用 `tinyint unsigned`，严禁无注释裸数字；
2. **外部传输层 (HTTP / WS JSON)**：强制使用英文小写语义化字符串（`string`），前端调试自明；
3. **Go 核心代码层**：必须收敛至 `pkg/enums/`，按业务领域拆分独立源文件（禁止堆砌巨型 `enums.go`）。

---

### 7.2 零值安全与数值划分黄金准则 (Zero-Value Safety Law)

| 枚举分类 | 典型场景 | 取值与零值规约 | 设计初衷与防御目标 |
| :--- | :--- | :--- | :--- |
| **二元状态 / 开关启停** | `is_deleted`, `status` 启用停用, `is_guest` | 严格使用 **`0` 与 `1`**<br/>• `0`：否 / 关 / 停用 / 默认无<br/>• `1`：是 / 开 / 启用 / 存在 | 符合直觉，天然对齐 Go 结构体零值默认安全（如未显式配置时默认为未删除/未启用）。 |
| **多元领域枚举 / 业务分类 / 状态机** | `SenderType`, `SessionStatus`, `MessageType` | **业务有效值必须从 `1` 开始递增**<br/>• **`0` 强制预留为 `Unknown` / `None` 占位** | **坚决防范零值穿透**：防止因 DTO 未传值、JSON 反序列化遗漏或内存默认零值时意外击穿为有效业务状态（如避免未赋值误判为正常状态）。 |

---

### 7.3 标准枚举“六件套”生产级代码范式 (`pkg/enums/`)

以会话状态机 `SessionStatus` 为例，落地标准方法六件套：

```go
package enums

import (
	"database/sql/driver"
	"encoding/json"
	"fmt"
	"strconv"
)

// SessionStatus 会话生命周期状态枚举
type SessionStatus uint8

const (
	// SessionStatusUnknown 未知状态 (0 必须预留为 Unknown 占位，防零值穿透)
	SessionStatusUnknown SessionStatus = 0

	// SessionStatusQueueing 排队中
	SessionStatusQueueing SessionStatus = 1

	// SessionStatusInProgress 接待进行中
	SessionStatusInProgress SessionStatus = 2

	// SessionStatusEnded 会话已结单结束
	SessionStatusEnded SessionStatus = 3

	// SessionStatusAiHandling AI 智能接待中
	SessionStatusAiHandling SessionStatus = 4
)

// 1. String 转换为 API 传输层语义化小写字符串
func (s SessionStatus) String() string {
	switch s {
	case SessionStatusQueueing:
		return "queuing"
	case SessionStatusInProgress:
		return "in_progress"
	case SessionStatusEnded:
		return "ended"
	case SessionStatusAiHandling:
		return "ai_handling"
	default:
		return "unknown"
	}
}

// 2. Desc 返回枚举业务中文描述
func (s SessionStatus) Desc() string {
	switch s {
	case SessionStatusQueueing:
		return "排队中"
	case SessionStatusInProgress:
		return "接待中"
	case SessionStatusEnded:
		return "已结单"
	case SessionStatusAiHandling:
		return "AI处理中"
	default:
		return "未知状态"
	}
}

// 3. ParseSessionStatus 多模宽容解析器 (支持语义化字符串与整型字符串，兜底 Unknown)
func ParseSessionStatus(str string) SessionStatus {
	switch str {
	case "queuing", "queueing":
		return SessionStatusQueueing
	case "in_progress":
		return SessionStatusInProgress
	case "ended":
		return SessionStatusEnded
	case "ai_handling":
		return SessionStatusAiHandling
	default:
		if val, err := strconv.Atoi(str); err == nil {
			return SessionStatus(val)
		}
		return SessionStatusUnknown
	}
}

// 4. MarshalJSON 序列化为语义化英文字符串 (如 "in_progress")
func (s SessionStatus) MarshalJSON() ([]byte, error) {
	return json.Marshal(s.String())
}

// 5. UnmarshalJSON 双模反序列化 (宽容兼容前端传入字符串 "in_progress" 或历史数字 2)
func (s *SessionStatus) UnmarshalJSON(data []byte) error {
	var str string
	if err := json.Unmarshal(data, &str); err == nil {
		*s = ParseSessionStatus(str)
		return nil
	}
	var val uint8
	if err := json.Unmarshal(data, &val); err == nil {
		*s = SessionStatus(val)
		return nil
	}
	return fmt.Errorf("invalid SessionStatus: %s", string(data))
}

// 6. Value 实现 driver.Valuer，写入 MySQL 时转换为 tinyint
func (s SessionStatus) Value() (driver.Value, error) {
	return int64(s), nil
}

// Scan 实现 sql.Scanner，从 MySQL 读取 tinyint/bytes 恢复强类型枚举
func (s *SessionStatus) Scan(value any) error {
	if value == nil {
		*s = SessionStatusUnknown
		return nil
	}
	switch v := value.(type) {
	case int64:
		*s = SessionStatus(v)
	case []byte:
		val, err := strconv.Atoi(string(v))
		if err != nil {
			return fmt.Errorf("cannot scan bytes %q into SessionStatus: %w", string(v), err)
		}
		*s = SessionStatus(val)
	default:
		return fmt.Errorf("cannot scan type %T into SessionStatus", value)
	}
	return nil
}
```

---

### 7.4 高内聚业务谓词封装规约 (Domain Predicates)

> 🚨 **核心红线**：坚决禁止在业务逻辑或 Handler/Logic 中手写裸数值判定（如 `if s == 1 || s == 2` ❌）！

必须在 `pkg/enums/` 的枚举定义中就地提供高内聚的业务谓词方法：

```go
// CanAcceptMessage 当前状态是否允许继续收发消息
func (s SessionStatus) CanAcceptMessage() bool {
	return s == SessionStatusInProgress || s == SessionStatusAiHandling
}

// IsActive 是否处于活跃服务态 (排队中、接待中或 AI 处理中)
func (s SessionStatus) IsActive() bool {
	return s == SessionStatusQueueing || s == SessionStatusInProgress || s == SessionStatusAiHandling
}

// IsClosed 是否处于已终结关闭状态
func (s SessionStatus) IsClosed() bool {
	return s == SessionStatusEnded
}
```

---

### 7.5 全局枚举字典统一出口 (`/common/enums`)

为解耦前端硬编码与实现下拉筛选框自愈，必须在通用模块提供全系统枚举元数据接口：

1. **接口契约结构 (`common.api`)**：
```api
type (
	EnumItem {
		Value int    `json:"value"` // 数据库整型值 (如 1)
		Name  string `json:"name"`  // 传输语义标识 (如 "in_progress")
		Desc  string `json:"desc"`  // 中文展示标签 (如 "接待中")
	}

	CommonEnumsResp {
		SessionStatuses []EnumItem `json:"session_statuses"`
		SenderTypes     []EnumItem `json:"sender_types"`
		MessageTypes    []EnumItem `json:"message_types"`
	}
)
```

2. **Logic 组装实现 (`common_enums_logic.go`)**：
```go
resp = &types.CommonEnumsResp{
	SessionStatuses: []types.EnumItem{
		{Value: int(enums.SessionStatusQueueing), Name: enums.SessionStatusQueueing.String(), Desc: enums.SessionStatusQueueing.Desc()},
		{Value: int(enums.SessionStatusInProgress), Name: enums.SessionStatusInProgress.String(), Desc: enums.SessionStatusInProgress.Desc()},
		{Value: int(enums.SessionStatusEnded), Name: enums.SessionStatusEnded.String(), Desc: enums.SessionStatusEnded.Desc()},
	},
}
```

---

### 7.6 单元测试验证门禁 (`enums_test.go`)

新增或扩展枚举时，必须提供覆盖五大维度的自动化单元测试：
1. `String()` 与 `Desc()` 映射完整性测试；
2. 领域谓词（Predicate Methods）布尔逻辑验证；
3. `ParseXxx` 对合法字符与非法字符（兜底 `Unknown`）的兼容性；
4. `json.Marshal` 与 `json.Unmarshal` 双模反序列化（String 与 Int 均可正确恢复）；
5. `driver.Valuer` 写入与 `sql.Scanner` 读取（`int64` 及 `[]byte`）准确性。

