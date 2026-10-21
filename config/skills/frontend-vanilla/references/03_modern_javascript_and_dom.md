# Vanilla JavaScript 现代模块化与 DOM 交互规范 (JS & DOM Patterns)

## 1. 原生 DOM 工具函数标准封装

```javascript
// scripts/utils/dom.js
export const $ = (selector, context = document) => context.querySelector(selector);
export const $$ = (selector, context = document) => [...context.querySelectorAll(selector)];

export function on(element, eventType, handler, options = {}) {
  if (!element) return () => {};
  element.addEventListener(eventType, handler, options);
  // 返回安全的注销函数
  return () => element.removeEventListener(eventType, handler, options);
}
```

---

## 2. 现代 IntersectionObserver 视口懒加载

严禁使用低效的 `window.addEventListener('scroll', ...)` 轮询视口位置：

```javascript
// scripts/modules/scrollAnimation.js
export function initScrollAnimations() {
  const animatedElements = document.querySelectorAll('[data-animate]');
  if (!animatedElements.length) return;

  const observer = new IntersectionObserver((entries, obs) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        obs.unobserve(entry.target); // 触发一次后立即取消观察，释放监听
      }
    });
  }, {
    rootMargin: '0px 0px -50px 0px',
    threshold: 0.15,
  });

  animatedElements.forEach(el => observer.observe(el));
}
```

---

## 3. 防重复提交与标准表单异步交互

```javascript
// scripts/components/contactForm.js
export function setupFormHandler(formElement) {
  if (!formElement) return;

  formElement.addEventListener('submit', async (event) => {
    event.preventDefault();
    const submitBtn = formElement.querySelector('button[type="submit"]');
    
    // 门禁检查：防重复点击
    if (submitBtn.disabled) return;

    submitBtn.disabled = true;
    const originalText = submitBtn.textContent;
    submitBtn.textContent = '提交中...';

    try {
      const formData = new FormData(formElement);
      const payload = Object.fromEntries(formData.entries());

      const res = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      formElement.reset();
      alert('感谢您的反馈！');
    } catch (err) {
      console.error('[Form Error]:', err);
      alert('提交失败，请稍后重试');
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  });
}
```
