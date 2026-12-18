# Progressive Web App Caching, Offline Sync, and Service Workers (Caching PWA, Đồng bộ Offline và Service Workers)

> **Category / Danh mục:** Frontend & Web Engineering | **Repository:** `vbc-official/web-pwa-offline-service-worker` | **License:** MIT

- **EN:** Implements reliable Progressive Web App (PWA) capabilities with Workbox service workers, tailored caching strategies, IndexedDB offline mutation queues, and safe update lifecycles.
- **VI:** **Caching PWA, Đồng bộ Offline và Service Workers** - Triển khai Progressive Web App (PWA) ổn định với Workbox service workers, chiến lược caching phù hợp, hàng đợi mutation offline trên IndexedDB và vòng đời cập nhật an toàn.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Progressive Web App Caching, Offline Sync, and Service Workers** (**Caching PWA, Đồng bộ Offline và Service Workers**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Enabling offline reading, installability (`manifest.webmanifest`), and resilient asset caching for a web app.
- Implementing offline form/action queuing with Background Sync or IndexedDB replay when connectivity returns.
- Fixing broken deployments where users get stuck on stale cached HTML or mismatched JS chunk hashes.
- Auditing service worker scope, cache invalidation, and storage quota limits.

**Sample Prompts (EN / VI):**
- *"Use `web-pwa-offline-service-worker` to execute Progressive Web App Caching, Offline Sync, and Service Workers for my current project."*
- *"Áp dụng skill `web-pwa-offline-service-worker` (Caching PWA, Đồng bộ Offline và Service Workers) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Progressive Web App Caching, Offline Sync, and Service Workers."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never cache HTML navigation responses with Cache-First; use Network-First (with short timeout) or Stale-While-Revalidate with careful versioning.
- Hashed static assets (`/assets/app.[hash].js`) use Cache-First; mutable API data uses Network-First or Stale-While-Revalidate.
- Never cache authenticated, PII-heavy, or financial API responses in shared Cache Storage unless explicitly encrypted/scoped and cleared on logout.
- Provide an explicit, non-disruptive 'Update Available' prompt when a new service worker waits to activate rather than silently calling `skipWaiting()` mid-session.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **App Shell & Build Tool** | Framework/bundler (Vite `vite-plugin-pwa`, Next.js Serwist/Workbox, or custom SW) and asset URL patterns. |
| **Offline Use Cases** | Which routes must work offline read-only and which mutations must queue for later sync. |
| **Auth & Privacy Rules** | Which API endpoints contain user-specific/sensitive data that must bypass persistent offline caches. |
| **Manifest & Install Targets** | App name, icons (192x192, 512x512, maskable), theme colors, and display mode (`standalone`). |

**Sample JSON Payload (`input.json`):**
```json
{
  "App Shell & Build Tool": "<Framework/bundler (Vite `vite-plugin-pwa`, Next.>",
  "Offline Use Cases": "<Which routes must work offline read-only and whi>",
  "Auth & Privacy Rules": "<Which API endpoints contain user-specific/sensit>",
  "Manifest & Install Targets": "<App name, icons (192x192, 512x512, maskable), th>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Web App Manifest
  - Author `manifest.webmanifest` with valid `name`, `short_name`, `start_url`, `display: 'standalone'`, and regular + maskable icons.
  - Link the manifest and Apple touch icon meta tags in the document `<head>`.

### Step 2: Define Route-Specific Caching Strategies
  - Configure Workbox precaching for the app shell and hashed build artifacts with automatic old-cache cleanup.
  - Assign `CacheFirst` (with expiration `maxEntries`/`maxAgeSeconds`) for fonts/images, `NetworkFirst` for navigation/API reads, and `NetworkOnly` for auth/checkout endpoints.

### Step 3: Implement Offline Fallback and Mutation Queue
  - Provide a precached `/offline.html` fallback for uncached navigation requests when the network is down.
  - Queue failed offline mutations in IndexedDB (via `workbox-background-sync` or custom queue) with idempotency keys and replay on reconnect.

### Step 4: Build Safe Service Worker Update Lifecycle
  - Listen for `waiting` service worker state and display a toast/banner allowing the user to reload and activate the new version.
  - On logout, purge user-scoped runtime caches and IndexedDB stores.

### Step 5: Verify Offline, Update, and Quota Behavior
  - Test in Chrome DevTools Application panel under 'Offline' and 'Update on reload' modes.
  - Verify Lighthouse PWA installability checks and zero 404 chunk errors across simulated version upgrades.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Navigation Strategy Rule: HTML documents must NEVER use `CacheFirst`; otherwise users remain pinned to old chunk manifests after deploy.
- Cache Expiration Rule: every runtime `Cache` must define both `maxEntries` and `maxAgeSeconds` to prevent quota eviction.
- Logout Purge Rule: signing out must clear all runtime API caches and user IndexedDB tables before redirecting.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Calling `self.skipWaiting()` unconditionally during install while old tabs are still running lazy-loaded chunks from the previous build.
- [!] Caching opaque (no-CORS) responses with `CacheFirst`, which can silently cache 500 errors or consume 7MB+ quota padding per entry.
- [!] Forgetting `Service-Worker-Allowed` or placing `sw.js` in `/scripts/sw.js`, restricting its scope away from `/`.

### Verification Checklist
- [ ] Valid `manifest.webmanifest` and icon set.
- [ ] Workbox / Service Worker implementation with explicit per-route caching and expiration rules.
- [ ] Offline fallback page and idempotent IndexedDB/Background Sync queue (if mutations are in scope).
- [ ] Safe update-prompt UI and logout cache-cleanup handler.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/web-pwa-offline-service-worker.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\web-pwa-offline-service-worker` (Windows) or `~/.gemini/config/plugins/web-pwa-offline-service-worker` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/web-pwa-offline-service-worker/` into `.agents/skills/web-pwa-offline-service-worker` or `.claude/skills/web-pwa-offline-service-worker`.

### Repository Layout / Cấu trúc tệp
```text
web-pwa-offline-service-worker/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/web-pwa-offline-service-worker/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
