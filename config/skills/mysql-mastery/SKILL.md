---
name: mysql-mastery
description: >-
  MySQL 8.0 生产级架构设计、性能调优与并发锁治理技能。
  当任务涉及 MySQL 建表 DDL、SQL 编写、ORM 模型索引设计、慢查 EXPLAIN 调优或事务死锁排查时自动激活。
  涵盖 InnoDB 建表与字段规约 (强制 utf8mb4/NOT NULL/无符号自增主键)、索引设计黄金军规 (最左前缀/覆盖索引/EXPLAIN 调优)、
  事务与并发锁治理 (间隙锁 Next-Key Lock/死锁排查/长事务防范)、深分页延迟关联优化及大表无锁 DDL 规范。
---

# MySQL 生产级数据库设计与高并发治理 (MySQL Mastery Skill)

本技能定义了基于 **MySQL 8.0 / 5.7 (InnoDB)** 进行架构建表设计、索引调优、高并发锁治理与一致性维护时的核心门禁与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **建表与字段设计硬性标准**：
   - 强制使用 InnoDB 引擎与 `utf8mb4` 字符集；
   - 主键必须为单列自增 `bigint unsigned`，**坚决禁止无序 UUID 作为主键**；
   - **所有字段必须显式声明 `NOT NULL DEFAULT`**；金额强制使用 `decimal(18, 4)` 或 `bigint` 分存储；严禁物理外键。
2. 🚨 **索引设计与 EXPLAIN 调优门禁**：
   - 业务唯一性字段必须建立数据库级唯一索引；
   - 遵循最左前缀原则；杜绝索引列函数计算、隐式类型转换与前导模糊查询；
   - **严禁 `SELECT *`**，争取覆盖索引减少回表。
3. 🚨 **事务“短平快”与热点更新后置**：
   - **严禁在事务代码块内发起任何第三方 HTTP/RPC 调用**；
   - 事务内越热点的行更新越置于最后一步执行，压缩锁持有时间；统一加锁顺序防死锁。
4. 🚨 **大表深分页与无锁热更**：
   - 深分页严禁直接裸 `LIMIT 1000000, 20`，必须使用子查询延迟关联或游标分页；
   - 500 万行以上大表 DDL 严禁直接 `ALTER TABLE`，统一采用 `gh-ost` 无锁热更。

---

## 2. 标准开发工作流 (Standard Workflow)

1. **DDL 审查**：核对字段类型、`NOT NULL` 默认值与审计时间戳三件套；
2. **唯一加固**：针对防重业务字段显式添加唯一索引；
3. **执行计划检验**：上线前在只读库运行 `EXPLAIN <SQL>`，确保 `type` 优于 `ALL/index`；
4. **事务审计**：剥离事务体内无关外部 I/O，热点资源扣减后置提交；
5. **死锁监控**：遇并发锁超时，运行 `SHOW ENGINE INNODB STATUS` 定位锁争用。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

根据具体涉及的业务场景，**按需查阅 `references/` 目录下的专门规约**，严禁将全量子文档一次性无脑全部展开：

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **建表与字段规约** | [01_schema_and_field_design.md](references/01_schema_and_field_design.md) | • InnoDB 引擎、utf8mb4 与主键禁止 UUID 铁律<br>• 强制 NOT NULL、Decimal 金额与审计时间戳 |
| **索引设计与 EXPLAIN** | [02_indexing_and_explain_optimization.md](references/02_indexing_and_explain_optimization.md) | • 最左前缀、覆盖索引避回表与唯一索引防护<br>• EXPLAIN 评级红线与导致索引失效的七大死穴 |
| **事务与死锁排查** | [03_transactions_and_deadlock_prevention.md](references/03_transactions_and_deadlock_prevention.md) | • 事务短平快与禁止外部 I/O 耗尽连接池<br>• Next-Key Lock 临键锁与死锁排查三板斧 |
| **深分页与无锁 DDL** | [04_deep_pagination_and_online_ddl.md](references/04_deep_pagination_and_online_ddl.md) | • 深分页子查询延迟关联与游标分页范式<br>• 500万行大表 gh-ost / pt-osc 无锁热更方案 |
