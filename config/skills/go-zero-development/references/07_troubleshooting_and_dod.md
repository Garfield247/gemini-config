# 性能调优、排障武器库与交付基准 (DoD) 参考手册

# 25. 多租户系统隔离规范 (Multi-Tenant Systems)

1. **租户凭证自闭环**：租户身份（`tenant_id`）必须从认证 Context 中提取，禁止直接信任前端可被篡改的传参；
2. **查询条件必带租户过滤**：业务表增删改查 SQL，必须无条件携带 `tenant_id = ?` 约束，严防跨租户越权数据泄漏。

---


---

# 26. 性能调优与查询守则 (Performance & SQL Rules)

1. **基于数据与 Profiling 优化**：拒绝凭直觉负优化，善用 `go test -bench`、`pprof`；
2. **数据库性能优先看执行计划**：使用 `EXPLAIN` 检查索引命中（`key`）、扫描行数（`rows`）与临时表使用；
3. **高频业务路径严禁无脑 `SELECT *`**，必须使用 `Select("id", "status", "created_at")` 仅投影必要字段；
4. **防深度分页**：大数据量（数百万级）大表分页，严禁大 Offset，应使用 Keyset/游标分页：
   ```sql
   WHERE id > ? ORDER BY id ASC LIMIT ?
   ```

---


---

# 27. 单元测试规范 (Testing)

- **优先采用表格驱动测试（Table-Driven Tests）**：覆盖正常流、临界边界、非法输入、空指针防御与错误降级；
- **交付前质量检查命令集**：
  ```bash
  go test ./...        # 运行所有单元测试
  go test -race ./...  # 竞态安全检查 (并发改动必跑)
  gofmt -w .           # 规范化代码格式
  go vet ./...         # 官方静态分析检查
  ```

---


---

# 28. 代码注释与文档化规范 (Commenting Standards)

1. **包级注释**：每个 package 主文件顶部必须包含中文包级注释，说明职责、导出实体与注意事项；
2. **结构体与字段注释**：说明实体的业务含义；每个字段编写行尾注释，写明含义、单位、取值范围或约束；
3. **函数与方法注释**：第一句话以函数名开头，说明功能意图、关键入参业务语义、返回值及可能返回的错误；
4. **行内关键注释**：在状态机流转、并发加锁、事务边界、算法核心逻辑处解释 **Why & How**，严禁无效废话注释。

---


---

# 29. 规范代码风格 (Code Style)

1. **卫语句（Guard Clauses）优先**：尽早返回，降低代码圈复杂度与嵌套层级；
2. **拒绝单实现接口滥用**：禁止为了写接口而写单实现接口，仅在存在多实现、跨系统 Mock 或明确架构边界时定义 `interface`。

---


---

# 30. AI 常见错误与避坑指南 (Common AI Mistakes to Avoid)

AI 代理在编写 go-zero 代码时必须严防以下 8 大典型错误：

1. **擅自篡改底层架构**：把 go-zero 路由强行改成 Gin、Fiber 或 Kratos 风格；
2. **直接手工修改生成代码**：手动修改 `internal/handler/` 或 `*_gen.go`，导致下次生成被全量覆盖；
3. **滥建冗余接口**：为每个 Logic 凭空建立单实现接口；
4. **随处定义全局数据库客户端**：搞出 `var DB *gorm.DB` 全局单例，破坏依赖注入；
5. **对既有通用工具视而不见**：重新造轮子实现既有公共包已有的分页或工具；
6. **过度设计架构**：在简单 CRUD 模块强塞复杂的六边形架构或 CQRS；
7. **全库格式化污染 Git 提交**：改动单接口却顺带格式化全库几十个文件，破坏 `git blame`；
8. **随意拉升依赖版本**：无端升级主要依赖库，破坏项目既有兼容性。

---


---

# 31. 交付完成定义 (Definition of Done - DoD)

在宣布任务完成前，对照以下清单自检：

- [ ] 已透彻理解项目既有分层架构与上下文
- [ ] 严格遵守单一职责，单文件未超过 500 行，一个用例对应一个 Logic
- [ ] 涉及接口变动已正确更新 `.api` / `.proto` 源契约
- [ ] 涉及生成代码已通过 Makefile 受控重新生成，未手改生成文件
- [ ] 核心业务逻辑收敛于 Logic 层，未在 Handler 写业务
- [ ] 枚举符合三层转换标准，无魔法数字或硬编码字符串判断
- [ ] 数据库 CRUD 与缓存实现正确，无 SQL 注入与全表更新风险
- [ ] 分布式锁使用随机 UUID + Lua 脚本原子释放
- [ ] 错误处理遵循 5 大场景规范，跨层 `%w` 包装，无 `_` 忽略
- [ ] 认证鉴权与租户数据隔离安全受检
- [ ] 单元测试已编写或更新，覆盖核心与边界用例
- [ ] `gofmt` 已执行，`go test ./...` 运行通过
- [ ] `git diff` 严格复查无误，无无关文件混入，无明文密钥泄露

---


---

# 32. 决策优先级仲裁 (Priority Rules)

面临方案分歧时，严格按下述优先级裁决：

```text
1. 用户的明确指令与要求 (User's Explicit Requirements)
   ↓
2. 当前项目既有的具体架构规范与已有约定 (Existing Project Architecture & Conventions)
   ↓
3. go-zero 官方标准范式 (go-zero Conventions)
   ↓
4. Go 语言惯用语法 (Idiomatic Go)
   ↓
5. 通用软件工程最佳实践 (General Engineering Best Practices)
```

---


---

# 33. 黄金准则 (The Golden Rule)

针对 go-zero 工程开发，永恒的核心法则只有一条：

> **既有项目代码是第一事实来源 (The existing project is the primary source of truth)。**

- 动手造轮子前，先在已有项目中找示例；
- 修改生成的代码前，先找到它的定义源头；
- 引入第三方库前，先检索仓库既有依赖；
- 更改接口契约前，先评估所有调用方影响；
- 始终保持改动：**最小精准、语义明确、测试覆盖、稳定兼容！**

---


---

# 6. Bug 分析、排查与调试武器库 (Troubleshooting & Debugging Guide)

在排查 Go 与 go-zero 微服务生产缺陷时，必须遵循 `systematic-debugging` 根因定位 SOP，并熟练运用以下语言专属调试武器库：

### 6.1 并发竞争与协程泄漏排查 (Data Race & Goroutine Leak)
- **静态竞态检测 (Data Race Detection)**：
  在运行单测或本地模拟压测时，必须开启 `-race` 标志：
  ```bash
  go test -race -v ./...
  ```
- **Goroutine 堆栈转储与泄漏诊断**：
  若服务出现内存缓慢上升、连接不释放，通过引入 `net/http/pprof` 查看堆栈：
  ```bash
  # 抓取当前正在运行的 Goroutine 数量与调用栈
  curl -s http://127.0.0.1:6060/debug/pprof/goroutine?debug=2 | grep -A 10 "goroutine"
  ```
  排查重点：检查是否有通道（channel）无接收方导致生产者永不退出，或 `context.WithCancel` 遗漏 `defer cancel()`。

### 6.2 未捕获 Panic 与进程崩溃排查
- **排查红线**：若进程异常重启或服务中断，第一时间检索启动日志中的 `panic:` 关键字；
- **定位原则**：检查崩溃 Goroutine 栈顶的第一行业务代码。所有后台 Goroutine 必须使用 `threading.GoSafe` 或手动包装：
  ```go
  go func() {
      defer func() {
          if r := recover(); r != nil {
              logx.WithContext(ctx).Errorf("Background Goroutine Recovered: %v, stack: %s", r, debug.Stack())
          }
      }()
      // 执行业务逻辑...
  }()
  ```

### 6.3 慢调用与性能瓶颈诊断 (Slow Queries & Bottlenecks)
- **go-zero 慢日志自动捕获**：
  go-zero 框架默认会对超过 500ms 的 API/RPC 请求及超过 100ms 的数据库操作输出 `[SLOW-SQL]` 或 `[SLOW-RPC]` 告警日志，直接根据 TraceID 提取上下文全链路；
- **MySQL 慢查与连接池饱和**：
  若出现 `context deadline exceeded` 或 `driver: bad connection`，检查连接池 `MaxOpenConns` 与 `MaxIdleConns` 配置，并利用 `EXPLAIN` 分析索引失效原因。

### 6.4 缓存不一致与分布式锁排查
- **缓存穿透与击穿排查**：检查缓存失效后是否有大量并发直接击垮底层 DB；必须使用 `collection.NewCache` 或带有 SingleFlight 防击穿机制的驱动；
- **Redis 分布式锁死锁**：检查持有锁的业务逻辑是否发生长耗时阻塞导致锁自动超时释放（需确认看门狗续期或严格的超时上限）。

---

