# Go 编译优化、交叉编译与缓存防膨胀规范 (Build & Cross-Compile)

## 1. 为什么 `GOCACHE` 会无上限膨胀

Go 默认 `GOCACHE`（macOS 位于 `~/Library/Caches/go-build`）**仅按访问时间 TTL（默认 5 天）淘汰，无磁盘容量上限**。以下场景会引发多倍体积暴涨：

1. **跨平台产物混存**：宿主机 `darwin/arm64` 与交叉编译 `GOOS=linux GOARCH=amd64` 共用同一 `GOCACHE`，整套标准库与第三方依赖重复缓存；
2. **多矩阵构建叠加**：`-race` 竞态插桩、不同 `-tags` 或动态 `-ldflags` 各自生成独立 ActionID，互不复用；
3. **重型链接产物滞留**：高频 `go run` / `go test` 生成的几十 MB 可执行文件（`-d` 后缀）在 5 天 TTL 内均视为热数据。

---

## 2. 交叉编译脚本工程红线 (Cross-Compile Hygiene)

所有离线交叉编译/发版脚本必须遵守以下 4 条基线：

1. **强制隔离 `GOCACHE`**：禁止将跨平台编译产物写入宿主机日常开发缓存，显式收敛至 `/tmp` 隔离目录并配合容量兜底：
   ```bash
   export CGO_ENABLED=0 GOOS=linux GOARCH=amd64
   CROSS_CACHE="${CROSS_GOCACHE:-/tmp/go-build-${APP_NAME}-linux-amd64}"
   if [ -d "${CROSS_CACHE}" ]; then
     find "${CROSS_CACHE}" -type f -mtime +2 -delete 2>/dev/null || true
     cache_kb=$(du -sk "${CROSS_CACHE}" 2>/dev/null | awk '{print $1}')
     [ -n "${cache_kb}" ] && [ "${cache_kb}" -gt 3145728 ] && rm -rf "${CROSS_CACHE}"
   fi
   mkdir -p "${CROSS_CACHE}" && export GOCACHE="${CROSS_CACHE}"
   ```
2. **强制 `-trimpath` 与符号剥离**：统一使用 `go build -trimpath -ldflags="-s -w"`：
   - `-trimpath` 剥离宿主机绝对路径，消除本地目录结构泄密并提升跨环境缓存复用率；
   - `-ldflags="-s -w"` 去除符号表与 DWARF 调试信息，通常可缩减 25%～35% 二进制体积。
3. **静态链接优先**：纯 Go 服务交叉编译至 Linux 强制 `CGO_ENABLED=0`（规避目标机 glibc 版本不匹配）；强依赖 CGO 时转交容器多阶段构建。
4. **避免动态 `-ldflags -X` 破坏缓存**：高频注入精确到秒的 `BuildTime` 会导致每次全量重链接；日常测试打包省略时间戳，仅 Release 注入 Git Tag/Commit。

---

## 3. 日常 `GOCACHE` 与 `GOMODCACHE` 维护策略

| 缓存目录 | 默认位置 (macOS) | 膨胀根因 | 治本与清理指令 |
| :--- | :--- | :--- | :--- |
| **`GOCACHE`** | `~/Library/Caches/go-build` | 交叉编译未隔离、全仓高频 `-race`、多分支并行 | 隔离交叉编译缓存；需要瘦身时执行 `go clean -cache` |
| **Test 缓存** | 同 `GOCACHE` | 大量测试可执行文件滞留 | `go clean -testcache`（仅清除测试结果缓存） |
| **`GOMODCACHE`** | `$(go env GOMODCACHE)` | 长期多项目积累同一依赖数十个历史小版本 | 代理通畅时定期 `go clean -modcache` 清理历史陈旧版本 |

- **分级使用 `-race`**：日常迭代跑常规 `go test`，仅在并发模块改动或提交验收时对目标包跑 `go test -race`，防止全仓依赖长期双倍缓存。
- **小容量硬盘可选外置**：固定桌面工位有高速外置 SSD 时，可通过 `go env -w GOCACHE=/Volumes/<SSD>/go-build` 迁出系统盘（移动办公勿用）。
