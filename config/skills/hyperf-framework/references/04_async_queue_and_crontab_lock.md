# 异步队列幂等与多实例 Crontab 分布式锁 (Async Queue & Crontab)

## 1. 异步队列消费幂等与重试上限

1. **至少一次投递 (At-least-once)**：网络抖动必然存在重推消息，消费者必须以 `order_no` 或 `msg_id` 为业务幂等键，消费前先通过 Redis 分布式防重锁或状态机前置拦截；
2. **重试上限与退避**：必须设置明确重试次数上限（如 3 次），不可恢复的业务参数错误严禁死循环重试，超限后转入死信队列并告警。

---

## 2. 定时任务多实例并发防护 (Crontab Distributed Lock)

在多 Pod 容器集群中，Crontab 默认会在每个节点并发触发。必须通过 Redis 互斥锁防止重复执行：

```php
use Hyperf\Crontab\Annotation\Crontab;
use Hyperf\Redis\Redis;

#[Crontab(name: "DailyReconcile", rule: "0 2 * * *", memo: "每日对账任务")]
public function execute(): void
{
    $lockKey = "crontab:lock:daily_reconcile:" . date('Ymd');
    // 申请 1 小时有效期的原子互斥锁 (NX + EX)
    $acquired = $this->redis->set($lockKey, 1, ['NX', 'EX' => 3600]);
    if (!$acquired) {
        return; // 已被集群中其他 Pod 抢占，安全跳过
    }

    $this->reconcileService->run();
}
```
