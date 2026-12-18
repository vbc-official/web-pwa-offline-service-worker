---
name: web-pwa-offline-service-worker
description: >-
  Use when: Enabling offline reading, installability (`manifest.webmanifest`), and resilient asset caching for a web app. Implements reliable Progressive Web App (PWA) capabilities with Workbox service workers, tailored caching strategies, IndexedDB offline mutation queues, and safe update lifecycles. Produces: Valid `manifest.webmanifest` and icon set. | Kích hoạt khi cần: Caching PWA, Đồng bộ Offline và Service Workers - Triển khai Progressive Web App (PWA) ổn định với Workbox service workers, chiến lược caching phù hợp, hàng đợi mutation offline trên IndexedDB và vòng đời cập nhật an toàn..
---

# Progressive Web App Caching, Offline Sync, and Service Workers (Caching PWA, Đồng bộ Offline và Service Workers)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Frontend & Web Engineering | **Repository:** `vbc-official/web-pwa-offline-service-worker`
> **VI Summary:** Triển khai Progressive Web App (PWA) ổn định với Workbox service workers, chiến lược caching phù hợp, hàng đợi mutation offline trên IndexedDB và vòng đời cập nhật an toàn.

## 1. When to Use / Khi nào kích hoạt
- Enabling offline reading, installability (`manifest.webmanifest`), and resilient asset caching for a web app.
- Implementing offline form/action queuing with Background Sync or IndexedDB replay when connectivity returns.
- Fixing broken deployments where users get stuck on stale cached HTML or mismatched JS chunk hashes.
- Auditing service worker scope, cache invalidation, and storage quota limits.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Never cache HTML navigation responses with Cache-First; use Network-First (with short timeout) or Stale-While-Revalidate with careful versioning.
- Hashed static assets (`/assets/app.[hash].js`) use Cache-First; mutable API data uses Network-First or Stale-While-Revalidate.
- Never cache authenticated, PII-heavy, or financial API responses in shared Cache Storage unless explicitly encrypted/scoped and cleared on logout.
- Provide an explicit, non-disruptive 'Update Available' prompt when a new service worker waits to activate rather than silently calling `skipWaiting()` mid-session.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **App Shell & Build Tool** | Framework/bundler (Vite `vite-plugin-pwa`, Next.js Serwist/Workbox, or custom SW) and asset URL patterns. |
| **Offline Use Cases** | Which routes must work offline read-only and which mutations must queue for later sync. |
| **Auth & Privacy Rules** | Which API endpoints contain user-specific/sensitive data that must bypass persistent offline caches. |
| **Manifest & Install Targets** | App name, icons (192x192, 512x512, maskable), theme colors, and display mode (`standalone`). |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Navigation Strategy Rule: HTML documents must NEVER use `CacheFirst`; otherwise users remain pinned to old chunk manifests after deploy.
- Cache Expiration Rule: every runtime `Cache` must define both `maxEntries` and `maxAgeSeconds` to prevent quota eviction.
- Logout Purge Rule: signing out must clear all runtime API caches and user IndexedDB tables before redirecting.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Calling `self.skipWaiting()` unconditionally during install while old tabs are still running lazy-loaded chunks from the previous build.
- [!] Caching opaque (no-CORS) responses with `CacheFirst`, which can silently cache 500 errors or consume 7MB+ quota padding per entry.
- [!] Forgetting `Service-Worker-Allowed` or placing `sw.js` in `/scripts/sw.js`, restricting its scope away from `/`.

### Verification Checklist
- [ ] Valid `manifest.webmanifest` and icon set.
- [ ] Workbox / Service Worker implementation with explicit per-route caching and expiration rules.
- [ ] Offline fallback page and idempotent IndexedDB/Background Sync queue (if mutations are in scope).
- [ ] Safe update-prompt UI and logout cache-cleanup handler.
