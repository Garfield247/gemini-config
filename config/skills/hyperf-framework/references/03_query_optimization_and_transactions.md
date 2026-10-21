# 杜绝 N+1 查询、数据访问助手与事务控制 (Query & Transactions)

## 1. 🚨 杜绝循环内查询 (N+1 Query 绝对红线)

严禁在 `foreach` / `for` 循环体内执行 SQL 查询或 Redis 单条读取。必须在循环外使用 `whereIn` / `MGET` 批量拉取，再于内存中组装映射：

```php
// ❌ 致命性能损耗：循环导致 100 次数据库网络往返
foreach ($orders as $order) {
    $user = $this->userRepo->findById($order->user_id);
}

// ✅ 生产级正解：批量获取 + 内存键值对齐
$userIds = array_unique(array_column($orders, 'user_id'));
$users = $this->userRepo->findListByIds($userIds);
$userMap = [];
foreach ($users as $user) {
    $userMap[$user->id] = $user;
}
```

---

## 2. 安全访问与长事务拆分

1. **安全层级访问**：使用 `data_get($target, 'profile.address.city', '默认值')` 规避 `Undefined array key` 告警；
2. **事务边界控制**：由 Service 层通过 `Db::transaction` 闭包自动提交与回滚；
3. **大事务拆解**：海量数据更新必须使用 `chunkById` 分批次提交，严禁单事务锁定超 1000 行导致死锁与连接池枯竭。
