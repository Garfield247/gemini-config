# 索引设计军规与 EXPLAIN 调优 (Indexing & Optimization)

## 1. 索引设计四大黄金军规

1. **业务唯一索引保护**：业务唯一性字段必须建立数据库级唯一索引 (`Unique Index`)，绝不能单靠应用层“先查后插”；
2. **最左前缀匹配原则**：联合索引 `idx_a_b_c(a, b, c)`，区分度最高列排最左；范围查询（`>`、`<`、`LIKE 'abc%'`）右侧所有列索引失效；
3. **覆盖索引避回表**：显式声明字段，**严禁 `SELECT *`**，争取直接从辅助索引叶子节点返回；
4. **低区分度列禁止单列索引**：区分度低于 15%（如 `status`, `gender`）严禁单独建立索引。

---

## 2. EXPLAIN 评级与索引失效七大死穴

| 检查字段 | 合格达标线 | 🚨 致命红线 (必须阻断) |
| :--- | :--- | :--- |
| **`type`** | `system` > `const` > `eq_ref` > `ref` > `range` | **`ALL`** (全表扫描) / **`index`** (全索引扫描) |
| **`Extra`** | `Using index` / `Using index condition` | **`Using filesort`** / **`Using temporary`** |

### 导致索引失效的七大死穴
1. 索引列进行函数计算（`WHERE DATE(created_at) = ...` ❌）；
2. 隐式类型转换（`varchar` 传整数 `WHERE phone = 138...` ❌）；
3. 前导模糊查询（`LIKE '%keyword'` ❌）；
4. 违背最左前缀；
5. 范围查询右侧字段；
6. 不等于操作符（`!=` 或 `<>`）；
7. `OR` 条件中存在未加索引的列。
