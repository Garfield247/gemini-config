# API 契约、路由设计与代码生成参考手册

# 5. go-zero API 接口与路由设计规范

## 5.1 API 定义为单一事实来源 (Source of Truth)

- 所有 HTTP 接口的输入、输出、路径及路由分组由 `.api` 文件唯一定义；
- **契约生成标准开发顺序**：修改 `.api` 契约文件 ➔ 检索 Makefile 确认目标 ➔ **执行 `make <target>` 标准化生成（🚨 坚决禁止直接敲 `goctl api go`）** ➔ 编写 Logic 业务实现；
- **严禁手动编辑由 goctl 生成的 Handler / Types / Routes 文件**（缺失字段或注解必须通过修改 `.api` 文件重新 `make` 生成）。

## 5.2 路由分层与路径规范
- **外部公网路由**：面向外部终端、前端应用，统一携带版本前缀，如：
  ```
  /web-api/v1/{module}/{action}
  ```
- **内部微服务集群路由**：面向微服务间专用调用管道，强制以内部前缀隔离，如：
  ```
  /inner-api/v1/{service}/{module}/{action}
  ```
  - 严禁向外部公网网关暴露 `/inner-api/v1/*` 路由；
  - 内部接口必须携带 `X-Request-ID` 等上下文跟踪头。
- **路径命名风格**：路由路径中的短语统一使用小写中划线连接 **`/xxxx-xxxx/`**（如 `/user-group/detail`），严禁使用下划线、驼峰或中文拼音。

## 5.3 基础动作动词规范 (Action Verbs)
| 动作动词 | 语义与适用场景 | 外部路由示例 | 内部路由示例 |
| :--- | :--- | :--- | :--- |
| **`index`** | **分页列表查询** | `/web-api/v1/user-group/index` | - |
| **`list`** | **全量列表/字典查询 (不分页)** | `/web-api/v1/common/enums` | `/inner-api/v1/user/list` |
| **`detail` / `info`** | **单个详情查询** | `/web-api/v1/user-group/detail` | `/inner-api/v1/user/info` |
| **`create` / `start`** | **新建资源 / 开启任务** | `/web-api/v1/user-group/create` | `/inner-api/v1/task/start` |
| **`update`** | **更新已有资源** | `/web-api/v1/user-group/update` | - |
| **`delete` / `close`** | **删除 / 结束关闭** | `/web-api/v1/user-group/delete` | `/inner-api/v1/task/close` |
| **`status`** | **状态更新/启停用切换** | `/web-api/v1/user/status` | - |

## 5.4 禁止在 URL Path 中传递业务动态 ID (核心红线)
- **查询类接口（GET）**：业务标识统一使用 Query 参数传递：
  - ✅ 正确：`/web-api/v1/user/detail?user_id=1001`
  - ❌ 严禁：`/web-api/v1/user/detail/1001` 或 `/users/{id}`
- **变更类接口（POST / PUT / DELETE）**：业务 ID 必须包裹在请求 JSON Body 中：
  - ✅ 正确：`POST /web-api/v1/user/update`，Body 为 `{"user_id": "1001", "name": "Alice"}`
  - ❌ 严禁：`PUT /web-api/v1/user/update/1001`

## 5.5 64 位长整型传输与 JS 精度防丢 (方案: `json:",string"`)
- **精度截断风险**：JavaScript 的 `Number.MAX_SAFE_INTEGER` 为 $2^{53} - 1$（16 位），而雪花 ID 与 64 位大整型为 19~20 位。若直接输出数字给前端，前端解析将发生低位截断（末位变 0）。
- **规范标准**：
  - 底层数据库与 Go 结构体统一采用强类型的 `int64 / uint64`；
  - 在 `.api` 定义与对外 DTO 结构体中，长整型 ID 字段 Tag 显式追加 **`,string`**（例如 `json:"id,string"`、`json:"user_id,string"`）；
  - WebSocket 广播与长连接推送帧中，涉及 64 位整型 ID 必须格式化为字符串输出；
  - **短数值字段约束**：普通业务状态码、分页参数（`page`, `page_size`, `status`）严禁盲目加 `,string`。

---

## 5.6 API 契约文件按领域单一职责拆分标准 (Modular .api Architecture)

> 🚨 **核心工程铁律**：**严禁在单个 `.api` 文件中堆砌全部业务契约（上帝契约反模式）！必须遵循“入口纯导入 + 按端分目录 + 按领域单一职责”的三层模块化架构。**

### 1. 契约工程分层拓扑标杆
```text
app/{service}/
├── api.api                                    🔥 [主入口聚合根] (仅承载 syntax、info 与 import 语句)
└── desc/                                      📁 [契约领域目录]
    ├── common/                                ├── 公共字典与基础枚举结构 (common.api)
    ├── admin/                                 ├── 管理后台领域 (按聚合根: account.api, report.api, phrase.api)
    ├── account/                               ├── 坐席/员工工作台领域 (session.api, chat.api, settings.api)
    ├── user/                                  ├── 访客/C 端用户领域 (chat.api, track.api)
    ├── inner/                                 ├── 集群内部服务间调用契约 (company.api)
    └── open/                                  └── 开放平台 OpenAPI 契约 (open.api)
```

### 2. 主入口文件纯导入原则 (Import-Only Pattern)
主入口文件（如 `app/api-server/api.api`）必须保持极其轻量（行数通常 < 30 行），**严禁在主入口声明任何具体的 `type (...)` 结构体或 `service { ... }` 路由块**：
```protobuf
syntax = "v1"

info (
    title:   "统一 RESTful API 契约中枢"
    desc:    "多端契约聚合入口，严禁在此文件手写业务接口与结构体"
    version: "v1.0.0"
)

import "desc/common/common.api"
import "desc/admin/account.api"
import "desc/admin/report.api"
import "desc/account/session.api"
import "desc/user/chat.api"
import "desc/inner/company.api"
```

### 3. 子契约按领域单一职责设计
每一个 `desc/{端}/{domain}.api` 文件只负责单一聚合根业务，且包含其**专属 DTO 结构体**与**独立的 `@server` 配置**：
```protobuf
syntax = "v1"

// 专属领域 DTO 类型定义
type (
    AccountDetailReq {
        AccountId uint64 `json:"account_id,string"`
    }
    AccountDetailResp {
        AccountId   uint64 `json:"account_id,string"`
        Username    string `json:"username"`
        JobNumber   string `json:"job_number"`
    }
)

// 必须配置 group，且 group 命名必须严格与目录镜像对齐
@server (
    group:  admin_account
    prefix: /web-api/v1/admin/account
    jwt:    Auth
)
service api-server {
    @doc "获取客服坐席详情"
    @handler Detail
    get /detail (AccountDetailReq) returns (AccountDetailResp)
}
```

### 4. `@server(group)` 镜像映射铁律与架构收益
1. **源码物理目录 1:1 镜像对齐**：`group: admin_account` 强制决定了 `goctl` 代码生成路径：
   - `internal/handler/admin_account/detail_handler.go`
   - `internal/logic/admin_account/detail_logic.go`
   彻底终结了根目录下散落几百个 Handler 的“扁平混乱灾难”；
2. **零 URL 破坏扇区 (Zero URL Blast Radius)**：业务变更只改动对应的 `desc/{端}/{domain}.api` 单一文件，多人并行协作 0 冲突，代码审查一眼即知；
3. **安全易重构**：如需废弃或迁移某个子模块，只需注释主入口中对应的 `import` 即可完成整模块剔除。

---

# 6. 主流统一标准响应与分页规范

为保持对外接口规范的高度通用性与传播友好性，全系统采用**主流标准化 REST/JSON 统一响应体系**：

## 6.1 基础标准响应体 (Standard Response Envelope)
所有 HTTP API 响应体均遵循通用标准外层包装：

```json
{
  "code": 0,
  "msg": "ok",
  "data": { ... }
}
```

- **`code`**：业务状态码（整数）。`0`（或部分标准体系中的 `200`）代表业务处理成功，非 `0` 代表特定业务错误；
- **`msg`**：人类可读的提示信息（字符串）；
- **`data`**：业务载荷数据（对象、数组或 null）。

## 6.2 通用标准分页响应体 (Pagination Response)
对于所有分页列表查询接口，`data` 节点内统一包含分页度量元数据与结果集：

```json
{
  "code": 0,
  "msg": "ok",
  "data": {
    "page": 1,
    "page_size": 20,
    "total": 95,
    "total_pages": 5,
    "list": [
      {
        "id": "358866610846437376",
        "name": "示例记录"
      }
    ]
  }
}
```

### 通用分页字段标准说明
| 字段名称 | 类型 | 业务含义与规范 |
| :--- | :--- | :--- |
| **`page`** | `int` | 当前页码（从 1 开始） |
| **`page_size`** | `int` | 每页条数（对应请求入参 `page_size`） |
| **`total`** | `int64` | 满足条件的总记录条数 |
| **`total_pages`** | `int` | 总页数（$\lceil \text{total} / \text{page\_size} \rceil$） |
| **`list`** | `array` | 当前页实体记录列表数组（无数据时返回空数组 `[]`，严禁返回 `null`） |

> **注**：若当前企业既有项目约定使用 Laravel/Django 风格的深度翻页结构（含 `current_page`, `per_page`, `first_page_url`, `last_page_url` 等导航 URL），**严格按既有项目约定为准**。新建立项推荐上述轻量通用标准。

## 6.3 主流统一业务异常与错误码体系 (Mainstream Error Code Standards)

### 6.3.1 核心设计理念
1. **统一 HTTP 200 响应 + 业务状态码**：客户端接口统一返回 `HTTP 200 OK`（或配合网关协议映射），通过 JSON 响应体内的 `code` 明确表达业务结果，**严禁向前端直接裸抛 HTTP 500**；
2. **底层 Error 与对外异常解耦**：代码内部使用 Go 标准 `error` 并通过 `%w` 向上冒泡记录完整调用栈；面向前端时，通过全局异常处理器统一转译为带有 `Code` 和安全提示信息的 `CodeError`；
3. **安全脱敏与防信息泄漏（核心红线）**：严禁向客户端暴露任何底层 SQL 报错（如 `Duplicate entry ...`）、Redis 连接异常、或未捕获的 Panic 堆栈。内部使用 `l.Errorf` 完整记录排障日志，外部一律转译为友好提示。

### 6.3.2 业界主流错误码标准体系

团队可根据工程规模，对齐以下业界最通用的两套错误码标准之一：

#### 方案 A：HTTP 语义映射型标准错误码（RESTful-Aligned，中小微服务首选）
以最广为人知的 HTTP 语义状态码作为业务 `code` 基准，心智负担极低，前后端协作无缝：

| 错误码 (`code`) | 错误标识 (`Status`) | 涵盖业务场景 | 统一提示文案 (`msg`) 示例 |
| :---: | :--- | :--- | :--- |
| **`0`** | **OK** | 请求正常执行完成 | `"ok"` / `"success"` |
| **`400`** | **Bad Request** | 业务前置条件不满足、状态机冲突、非法业务操作 | `"业务处理失败"` / `"当前状态不支持该操作"` |
| **`401`** | **Unauthorized** | 未携带 Token、Token 签名失效、凭证已过期 | `"用户未登录或登录已过期"` |
| **`403`** | **Forbidden** | 账号已被封禁、无权限访问当前功能、租户越权拦截 | `"无访问权限"` |
| **`404`** | **Not Found** | 访问的 API 路由不存在、目标查询的业务实体未找到 | `"请求的资源不存在"` |
| **`409`** | **Conflict** | 资源唯一性冲突（如手机号已注册）、重复提交、幂等冲突 | `"数据已存在或已被占用"` |
| **`422`** | **Unprocessable Entity** | 入参缺失必填字段、正则校验不匹配、范围非法 | `"请求参数不合法"` |
| **`429`** | **Too Many Requests** | 触发用户级或接口级频次限流 | `"请求过于频繁，请稍后再试"` |
| **`500`** | **Internal Server Error**| 数据库底层异常、代码空指针未捕获、系统未知错误 | `"服务开小差了，请稍后重试"` (内部记日志，外发必脱敏) |
| **`502 / 503`** | **Service Unavailable** | 下游 RPC 微服务调用超时、外部第三方服务不可用 | `"网络服务暂时不可用，请稍后重试"` |

#### 方案 B：五位分段式模块化错误码（Alibaba / CNCF 微服务标准，大型服务推荐）
格式规范：`[错误来源 1位][模块编号 2位][具体错误 2位]`：
- **`0`**：成功
- **`10001 ~ 10099`**（客户端通用错误）：如 `10001` 参数校验失败，`10002` 未登录/Token过期，`10003` 无权限访问，`10004` 资源不存在，`10005` 触发限流；
- **`20001 ~ 29999`**（业务逻辑错误）：如 `20101` 用户账号已被冻结，`20201` 订单状态流转非法，`20202` 账户余额或库存不足；
- **`30001 ~ 39999`**（第三方/依赖基础设施错误）：如 `30001` 数据库执行故障，`30002` Redis 缓存故障，`30003` 远程 RPC 微服务超时。

### 6.3.3 go-zero 统一异常拦截落地最佳实践

在工程中统一通过 `pkg/errorx` 封装并在 go-zero 入口注册全局拦截：

```go
// 1. pkg/errorx/error.go - 基础业务异常定义
package errorx

type CodeError struct {
    Code int    `json:"code"`
    Msg  string `json:"msg"`
}

func (e *CodeError) Error() string {
    return e.Msg
}

func NewCodeError(code int, msg string) error {
    return &CodeError{Code: code, Msg: msg}
}

func NewParamError(msg string) error {
    return NewCodeError(422, msg)
}

func NewServerError(msg ...string) error {
    defaultMsg := "服务暂时不可用，请稍后重试"
    if len(msg) > 0 && msg[0] != "" {
        defaultMsg = msg[0]
    }
    return NewCodeError(500, defaultMsg)
}
```

```go
// 2. 在 main.go 服务启动时注册 go-zero 全局统一错误拦截器
httpx.SetErrorHandlerCtx(func(ctx context.Context, err error) (int, any) {
    switch e := err.(type) {
    case *errorx.CodeError:
        // 预期的业务 CodeError: 直接按统一结构返回
        return http.StatusOK, types.BaseResponse{
            Code: e.Code,
            Msg:  e.Msg,
            Data: nil,
        }
    default:
        // 未捕获的原生系统异常/panic: 记录详细上下文堆栈，对外安全脱敏
        logx.WithContext(ctx).Errorf("[GlobalErrorHandler] unhandled internal error: %+v", err)
        return http.StatusOK, types.BaseResponse{
            Code: 500,
            Msg:  "服务开小差了，请稍后重试",
            Data: nil,
        }
    }
})
```

```go
// 3. 在 Logic 业务层中标准调用
if req.Name == "" {
    return nil, errorx.NewParamError("用户名不能为空")
}
if user == nil {
    return nil, errorx.NewCodeError(404, "目标用户不存在")
}
if user.Status != enums.UserStatusActive {
    return nil, errorx.NewCodeError(400, "用户账号已被禁用")
}
```

---


---

# 10. goctl 代码生成铁律 (goctl Guidelines)

1. 🚨 **坚决禁止裸跑散装 `goctl` 命令行**：团队开发中禁止手动裸敲杂乱且参数不一致的 `goctl` 命令行参数；
2. **强制走 Makefile 标准化流水线**：
   - 必须通过 `Makefile`（如 `make gen-api` / `make gen-model` / `make gen-rpc` 或 `make api`）统一触发；
   - 动工前必须先调用 `grep -E '^(api|rpc|gen)' Makefile` 识别出项目已封装的真实 target 名称；
3. **定制模板对齐**：使用 `./template` 本地定制模板，统一生成代码的文件命名风格（强制小写下划线 `snake_case`）；
4. **安全 5 步流程**：
   - 检查 `goctl --version` 工具版本；
   - 检查 `git status --short` 工作区状态；
   - 确认待变更文件范围；
   - 执行 `make <target>`（如 `make gen-api` / `make gen-rpc`）；
   - 立即执行 `git diff` 严格审查，确认无误抹除已有手工逻辑。

---


---

# 11. 生成代码边界控制 (Generated Code Boundaries)

由 `goctl` 自动生成的代码在日常开发中**一律视为只读（Read-Only）**：

- **典型只读目录/文件**：
  - `internal/handler/`
  - `internal/types/types.go`
  - `internal/server/`
  - `model/*_gen.go`
  - `*client/*.go`
- **修复原则**：生成代码缺失字段或不符预期时，**严禁直接在生成文件中打补丁**，必须修改源契约（`.api` / `.proto` / DDL / 模板）后重新生成。

# 12. RPC / zrpc 跨服务通信规范

- **严禁跨服务直连异构数据库**：若某类数据归属外部服务，必须通过该服务的 RPC 客户端经由接口访问，严禁直连对方数据库查询；
- **Proto 契约向前兼容**：
  - 新增字段使用全新 tag 编号，严禁修改已有字段语义或复用已删除编号；
  - 废弃字段必须显式声明 `reserved`：
    ```protobuf
    message UserDetail {
        reserved 5, 8 to 11;
        string name = 1;
        int64 id = 2;
    }
    ```

---

# 13. 严禁跨 Logic 相互调用与分层隔离铁律 (Strict Logic Isolation)

> 🚨 **核心工程铁律**：**严禁在 Logic A 中实例化并直接调用 Logic B 的业务方法！**

### 13.1 架构危害
- **循环依赖与生命周期混乱**：极易引发包循环引用（Import Cycle），且各 Logic 内部的 Context 传递、事务边界与私有属性会被越权污染；
- **破坏单一职责与排障黑盒**：一个请求穿透经过多个同级 Logic，排障堆栈混乱，日志链路断裂。

### 13.2 规范化化解范式
- **公共逻辑下沉**：多个 Logic 共同依赖的核心业务逻辑，必须下沉到：
  1. 独立的子领域服务或 Helper 函数（如 `pkg/domain/...` 或 `internal/helper/...`）；
  2. 持久化层 Model 扩展方法；
  3. 统一挂载在 `ServiceContext` 中的单例客户端组件。

```go
// ❌ 错误反例：在 AuditLogic 中跨包 new 外部 Logic 调用
import "myproject/internal/logic/admin"
accountLogic := admin.NewGetAccountLogic(l.ctx, l.svcCtx)
resp, err := accountLogic.GetAccount(&req) // ❌ 跨 Logic 强耦合！

// ✅ 正确范式：统一调用下沉的公共组件或 ServiceContext 依赖
account, err := l.svcCtx.AccountModel.FindOne(l.ctx, accountID) // ✅ 纯净无依赖
```

---

# 14. API 契约严禁滥用裸 Map 铁律 (No-Arbitrary-Map Redline)

> 🚨 **核心工程铁律**：**`.api` 契约文件的 Request 和 Response 中坚决禁止声明裸 `map[string]any` 或 `map[string]interface{}`！**

### 14.1 事故机理与危害
1. **摧毁单一真理源 (SSOT)**：弱类型 Map 导致接口出入参失去约束，前端与调用方无法推断准确数据结构；
2. **线上运行时 Panic 隐患**：自动生成的 Go 代码退化为 `map[string]any`，业务层取值必须做类型断言（如 `data["id"].(string)`），一旦数据类型微调或为 nil 即刻触发 Panic 崩溃；
3. **工具链与文档瘫痪**：Swagger / ApiPost 无法呈现具体字段字典，自动化 Mock 与强类型客户端 SDK 彻底失效。

### 14.2 治理准则
- **强制结构体化**：所有入参、出参、嵌套对象必须显式声明强类型 Struct；
- **唯一豁免例外**：仅允许在对接三方未经标准化的动态 Webhook 回调场景下，在最外层暂存，且必须配备详细的字段备忘注释。


