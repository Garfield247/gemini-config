# 领域枚举强类型三层映射与零值安全体系

## 1. 三层映射架构拓扑

全系统严格遵循**“底层存储数值化、代码层强类型化、外层传输语义化”**的三层转换设计：

```mermaid
flowchart LR
    A["MySQL 8.0 数据库<br/>(tinyint unsigned)<br/>存储紧凑 / 索引高效"] <-->|"sql.Scanner / driver.Valuer<br/>(pkg/enums/)"| B["Go 内存模型<br/>(type Xxx uint8)<br/>具备类型安全与高内聚谓词"]
    B <-->|"json.Marshaler / json.Unmarshaler<br/>(pkg/enums/)"| C["HTTP / WS JSON 协议<br/>(语义化 string)<br/>前端易读 / 调试友好"]
```

1. **数据库底层**：强制采用 `tinyint unsigned`，严禁无注释裸数字；
2. **外部协议层**：HTTP/WebSocket API 强制输出英文小写语义化字符串（如 `"online"`、`"in_progress"`）；
3. **Go 代码层**：统一收敛在 `pkg/enums/`，按业务领域拆分独立源文件（严禁单文件堆砌）。

---

## 2. 零值安全与数值划分法则 (Zero-Value Safety)

| 枚举分类 | 典型场景 | 取值规约 | 防御机理 |
| :--- | :--- | :--- | :--- |
| **二元状态 / 启停开关** | `is_deleted`, `status` 启用停用, `is_guest` | **`0` 与 `1`**<br/>• `0`: 否 / 关 / 停用 / 默认无<br/>• `1`: 是 / 开 / 启用 / 存在 | 符合直觉，天然对齐 Go 结构体零值默认安全（如未显式配置时默认为未删除/未启用）。 |
| **多元枚举 / 业务分类 / 状态机** | `SenderType`, `SessionStatus`, `MessageType` | **业务有效值必须从 `1` 开始递增**<br/>• **`0` 强制预留为 `Unknown` / `None` 占位** | **坚决防范零值穿透**：防止因 DTO 漏传、反序列化缺失或变量未初始化时意外击穿为有效业务状态。 |

---

## 3. 标准枚举精炼标杆范式 (`pkg/enums/`)

以坐席在线状态 `AccountStatus` 为例，落地标准六件套（支持 JSON 双模与 SQL 驱动）：

```go
package enums

type AccountStatus uint8

const (
	AccountStatusUnknown AccountStatus = 0 // 0 必须保留为 Unknown 占位，防零值穿透
	AccountStatusOnline  AccountStatus = 1
	AccountStatusBusy    AccountStatus = 2
	AccountStatusOffline AccountStatus = 3
)

// 1. 语义化标识与中文释义
func (a AccountStatus) String() string {
	switch a {
	case AccountStatusOnline: return "online"
	case AccountStatusBusy:   return "busy"
	default:                  return "unknown"
	}
}
func (a AccountStatus) Desc() string { return map[AccountStatus]string{1: "在线", 2: "忙碌"}[a] }

// 2. 多模宽容解析器 (支持 "online" 字符串与数字 "1")
func ParseAccountStatus(str string) AccountStatus {
	if str == "online" { return AccountStatusOnline }
	if val, err := strconv.Atoi(str); err == nil { return AccountStatus(val) }
	return AccountStatusUnknown
}

// 3. API 传输层 JSON 序列化 (输出英文 string) 与反序列化 (兼容 string 与 int)
func (a AccountStatus) MarshalJSON() ([]byte, error) { return json.Marshal(a.String()) }
func (a *AccountStatus) UnmarshalJSON(data []byte) error {
	var str string
	if err := json.Unmarshal(data, &str); err == nil { *a = ParseAccountStatus(str); return nil }
	var val uint8
	if err := json.Unmarshal(data, &val); err == nil { *a = AccountStatus(val); return nil }
	return fmt.Errorf("invalid AccountStatus: %s", string(data))
}

// 4. 数据库存储驱动 (driver.Valuer 写入 tinyint, sql.Scanner 读取 int64/[]byte)
func (a AccountStatus) Value() (driver.Value, error) { return int64(a), nil }
func (a *AccountStatus) Scan(value any) error {
	switch v := value.(type) {
	case int64:  *a = AccountStatus(v)
	case []byte: n, _ := strconv.Atoi(string(v)); *a = AccountStatus(n)
	default:     *a = AccountStatusUnknown
	}
	return nil
}
```

---

## 4. 高内聚业务谓词封装 (Domain Predicates)

> 🚨 **核心红线**：严禁在 Logic 业务中书写裸数值比较（如 `if status == 1 || status == 2` ❌）！

```go
// 必须在 enums 就地封装领域业务判定方法
func (a AccountStatus) CanAcceptSession() bool { return a == AccountStatusOnline }
func (a AccountStatus) IsAvailable() bool       { return a == AccountStatusOnline || a == AccountStatusBusy }
```

---

## 5. 全局枚举字典统一出口 (`/common/enums`)

为解耦前端硬编码，通用模块提供 `{value, name, desc}` 元数据输出：

```go
// CommonEnumsResp
resp = &types.CommonEnumsResp{
	AccountStatuses: []types.EnumItem{
		{Value: int(enums.AccountStatusOnline), Name: enums.AccountStatusOnline.String(), Desc: enums.AccountStatusOnline.Desc()},
		{Value: int(enums.AccountStatusBusy), Name: enums.AccountStatusBusy.String(), Desc: enums.AccountStatusBusy.Desc()},
	},
}
```

---

## 6. 单元测试验证门禁 (`enums_test.go`)

新增枚举必须提供覆盖五大维度的自动化测试：
1. `String()` 与 `Desc()` 映射完整性测试；
2. 业务谓词方法（Predicate Methods）布尔逻辑覆盖；
3. `ParseXxx` 对合法字符与非法字符（兜底 `Unknown`）的兼容性；
4. `json.Marshal` 与 `json.Unmarshal` 双模反序列化（String 与 Int 均可正确恢复）；
5. `driver.Valuer` 写入与 `sql.Scanner` 读取（`int64` 及 `[]byte`）准确性。
