# Swoole 协程状态隔离与子协程安全 (Coroutine & State Safety)

## 1. 🚨 红线一：严禁在单例属性中保存请求级状态

Hyperf 容器中 Controller/Service 均为长生命周期单例。将用户 ID、请求数据存入类的普通属性或静态属性会导致致命的**跨协程状态串染**：

```php
use Hyperf\Context\Context;

// ❌ 致命错误：高并发下单例属性共享，导致 A 用户的账单被 B 用户看到
class OrderService {
    private int $currentUserId; // 绝对禁止！
}

// ✅ 唯一正解：使用 Hyperf 协程上下文进行状态隔离
class OrderService {
    public function setCurrentUser(int $userId): void {
        Context::set('current_user_id', $userId);
    }

    public function getCurrentUser(): ?int {
        return Context::get('current_user_id');
    }
}
```

---

## 2. 🚨 红线二：禁止使用传统 PHP 全局超全局变量

严禁使用 `$_GET`、`$_POST`、`$_REQUEST`、`$_SESSION`；输入统一通过注入的 `RequestInterface` 或 DTO 对象读取。

---

## 3. 🚨 红线三：派生子协程异常 100% 内部兜底

通过 `Coroutine::create` 派生异步子协程时，代码体内**必须自包含 `try-catch (\Throwable $e)`**。顶层逃逸的异常会直接击垮底层 Swoole Worker 进程，导致所有在途并发请求全部被腰斩：

```php
use Hyperf\Coroutine\Coroutine;

Coroutine::create(function () use ($logger) {
    try {
        $this->notifyGateway();
    } catch (\Throwable $e) {
        // 必须拦截并记录日志，绝不能抛出到协程顶层
        $logger->error(sprintf('子协程异常: %s', $e->getMessage()), ['trace' => $e->getTraceAsString()]);
    }
});
```
