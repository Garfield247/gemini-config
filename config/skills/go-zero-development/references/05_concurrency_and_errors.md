# 错误处理、并发安全与 Context 萃取参考手册

# 18. Go 语言错误处理与防吞异常工程红线 (Zero Blank Identifier for Error)

> 🚨 **核心工程红线**：
> 在全系统所有生产代码中（除 `*_test.go` 外），**一律严禁使用空标识符 `_` 静默忽略 `error` 或具有业务语义的有意义返回值**！

### 18.1 五大场景标准化处置准则

| 场景分类 | 涉及操作 | 处置规范与红线要求 |
| :--- | :--- | :--- |
| **1. 参数解析与数据转换** | `time.Parse`、`strconv.Atoi`、`json.Unmarshal` | **严禁忽略解析错误**。必须显式判断 `err != nil`，记录带上下文日志并返回统一参数异常，严禁非法零值流入业务深层引发全表扫描或数据污染。 |
| **2. 核心主业务 DB/Redis 流转** | 状态流转、扣减容量、已读清零、出入队 | **严禁降级静默忽略**。底层更新失败必须携带上下文记录 `l.Errorf` 并返回系统异常，阻断主流程并触发事务回滚。 |
| **3. 旁路与异步任务落库** | 审计日志写入、缓存预热、事件广播 | **允许主流程继续，但必须显式记日志**。失败必须使用 `l.Errorf("[模块] 描述: err=%v", err)` 留痕，杜绝静默失败无法排障。 |
| **4. 微服务间 Inner-API 调用** | 微服务间 SDK HTTP/RPC 调用 | **严禁抛弃 SDK 返回的 error**。即使是在异步协程中调用，也必须判断并记录带有业务唯一标识的错误日志。 |
| **5. WebSocket 推流与网络 I/O** | 消息向对端推送、在线连接路由更新 | **必须显式处理结果分支**：<br>① 推流返回 `err != nil` 记录 `l.Errorf`；<br>② 推流成功但目标未连接（`count == 0`）记录 `l.Debugf` 标记对端离线；<br>③ 路由更新失败记录 `l.Errorf`。 |

### 18.2 典型代码对比与规范范式

```go
// ❌ 严禁写法：静默忽略数据库更新错误与转换异常
_ = l.svcCtx.OrderModel.UpdateStatus(l.ctx, orderID, status)
startTime, _ = time.ParseInLocation("2006-01-02 15:04:05", req.StartTime, time.Local)
_, _ = l.svcCtx.InnerAPIClient.SyncStatus(l.ctx, &req)

// ✅ 标准写法 1 (数据转换与主流程校验):
startTime, err := time.ParseInLocation("2006-01-02 15:04:05", req.StartTime, time.Local)
if err != nil {
    l.Errorf("[OrderList] parse start_time failed: time=%s, err=%v", req.StartTime, err)
    return nil, errorx.NewParamError("开始时间格式非法")
}

// ✅ 标准写法 2 (核心存储更新安全阻断):
if err := l.svcCtx.OrderModel.UpdateStatus(l.ctx, orderID, status); err != nil {
    l.Errorf("[CloseOrder] update order status failed: order_id=%d, err=%v", orderID, err)
    return nil, errorx.NewServerError("更新订单状态失败")
}

// ✅ 标准写法 3 (旁路调用与网络推流显式留痕):
if _, err := l.svcCtx.InnerAPIClient.SyncStatus(l.ctx, &req); err != nil {
    l.Errorf("[InnerAPI] sync status failed: order_id=%d, err=%v", orderID, err)
}
if count, err := l.svcCtx.WsRouter.PushToTarget(ctx, targetID, payload); err != nil {
    l.Errorf("[Push] push msg failed: target_id=%d, err=%v", targetID, err)
} else if count == 0 {
    l.Debugf("[Push] target is offline: target_id=%d", targetID)
}
```

- 跨层传递错误必须使用 `fmt.Errorf("...: %w", err)` 包装；
- 业务层与 Logic 层中**禁止主动调用 `panic()`**。

---


---

# 19. Context 上下文传递与强类型萃取规范 (`pkg/ctxdata`)

1. **显式第一参数传递**：所有涉及网络 I/O、RPC 调用、数据库操作的方法，必须将 `ctx context.Context` 作为方法的第一个参数；
2. **严禁上下文断流**：在请求处理链路中，**严禁无故使用 `context.Background()`** 替代上游传递的 `r.Context()` 或 `l.ctx`，否则链路追踪 TraceID 与超时取消彻底失效；
3. **强类型上下文萃取器 (`pkg/ctxdata`)**：
   - 严禁在业务 Logic 中直接手写 `ctx.Value("user_id").(string)` 裸类型断言（类型不匹配或 key 缺失会直接触发 panic 崩溃）；
   - 统一在 `pkg/ctxdata` 中封装类型安全的方法：
     ```go
     package ctxdata

     func GetUserID(ctx context.Context) (int64, bool) {
         val, ok := ctx.Value(CtxKeyUserID).(int64)
         return val, ok
     }

     func GetTenantID(ctx context.Context) (int64, bool) {
         val, ok := ctx.Value(CtxKeyTenantID).(int64)
         return val, ok
     }
     ```
4. **网关安全与头注入校验**：
   - 外部网关（API Gateway）鉴权通过后注入私有请求头（如 `X-User-ID`, `X-Tenant-ID`）；
   - 后端微服务拦截器必须验证请求来源合法性，严防外部恶意公网流量直连伪造内部头造成水平越权。

---


---

# 20. 并发控制与 Goroutine 安全红线 (Goroutine Safety)

### 核心红线 1：Goroutine Panic 拦截
所有新启动的后台 Goroutine，**必须在函数首行使用 `defer-recover` 拦截 `panic`**，严防协程崩溃击垮整个微服务进程：

```go
go func() {
    defer func() {
        if r := recover(); r != nil {
            logx.WithContext(ctx).Errorf("goroutine panic recovered: %v, stack: %s", r, debug.Stack())
        }
    }()
    // 具体的异步处理逻辑...
}()
```

### 核心红线 2：循环变量闭包捕获
注意循环变量闭包捕获陷阱，并发时必须显式作为参数传入协程：
```go
for _, item := range list {
    go func(val ItemType) {
        process(val)
    }(item)
}
```

- 包含并发逻辑的代码变动，必须执行 `go test -race ./...` 进行竞态检测。

---

