# 四层分层架构、PHP 8 注解与路由参数约定 (Layers & Routing)

## 1. 四层分层职责划分

Hyperf 微服务严格遵循 **`Controller -> DTO -> Service -> Repository`** 四层分层调用体系，严禁跨层倒灌：

| 架构分层 | 核心职责 | 🚨 严厉禁止红线 |
| :--- | :--- | :--- |
| **Controller** | 路由 Mapping 声明、中间件调度、调用 Service、统一输出三段式报文 | 严禁直接编写 SQL 查询、Redis 读写或核心领域业务计算 |
| **DTO** | 强类型入参绑定、字段类型转换、业务范围与格式校验规则 | 严禁执行任何数据库、Redis、HTTP、MQ 等网络或持久化 I/O |
| **Service** | 业务用例编排、业务状态机推进、分布式锁协同、事务边界控制 | 严禁直接读取 HTTP `Request` 对象或处理前端特定展示逻辑 |
| **Repository** | 封装 Model 查询、SQL 优化、Redis 缓存维护与批量读写 | 严禁包含 HTTP 响应组装逻辑，严禁处理非存储相关的业务校验 |

---

## 2. PHP 8 原生 Attribute 注解与路由约定

1. **优先使用原生 Attribute 注解**：统一在 Controller 类与方法上声明 `#[Controller]`、`#[GetMapping]`、`#[PostMapping]`；严禁在 `config/routes.php` 中重复注册；
2. **禁止使用 URL Path 传递业务字段**：
   - 严禁设计 `/devices/{id}` 动态路径路由；
   - 读请求（GET）统一通过 Query 参数传递：`/devices/detail?id=1`；
   - 写请求（POST/PUT）统一通过 JSON Body 传递参数。
