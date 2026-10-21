# 指针使用、内存语义与 typed nil 陷阱 (Pointers & Memory Semantics)

## 1. 核心心智模型：值语义 vs 指针语义

- **值语义**：数据独立隔离、天然并发安全；分配在栈（Stack）上，随栈帧退出瞬时回收，**零 GC 负担**；
- **指针语义**：多处共享内存；易触发编译器逃逸分析（Escape Analysis）逃逸到堆（Heap），增加 GC 扫描开销；
- 💡 **性能黄金准则**：对于 64 字节以内的小结构体，传值拷贝比堆指针逃逸更快。

---

## 2. 绝对禁止使用指针的四大反常识禁区

1. ❌ **严禁对内置引用类型套指针**：切片 `*[]T`、字典 `*map`、通道 `*chan` 本身内部即是指针结构体，套指针属于多余开销并引发数据竞态；
2. ❌ **严禁对轻量不可变值对象套指针**：标准库明确 `time.Time` 应当作为值传递；
3. ❌ **🚨 臭名昭著的“带类型的 nil (typed nil)”接口陷阱**：
   ```go
   // 致命错误：返回了带有 concrete 类型的 nil 指针，外层 if err != nil 永远为 true！
   func validate() error {
       var customErr *MyError = nil
       return customErr // 接口内部类型为 *MyError，值指针为 nil，但整个 interface 不等于 nil！
   }

   // ✅ 唯一正确写法：无错必须显式 return nil
   func validate() error {
       if fail {
           return &MyError{}
       }
       return nil
   }
   ```
4. ❌ **并发协程中的指针共享竞态**：启动异步 Goroutine 前必须完成值隔离拷贝，防止外部循环变量被并发篡改。

---

## 3. Uber Go 接收者一致性原则
只要一个类型的任意方法修改了内部状态或持有了 `sync.Mutex`，该类型的所有方法**统一使用指针接收者**，杜绝混用。
