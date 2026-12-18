import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "011",
  "slug": "web-pwa-offline-service-worker",
  "title": "Progressive Web App Caching, Offline Sync, and Service Workers",
  "description": "Implements reliable Progressive Web App (PWA) capabilities with Workbox service workers, tailored caching strategies, IndexedDB offline mutation queues, and safe update lifecycles.",
  "category": "Frontend & Web Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "App Shell & Build Tool",
      "detail": "Framework/bundler (Vite `vite-plugin-pwa`, Next.js Serwist/Workbox, or custom SW) and asset URL patterns."
    },
    {
      "field": "Offline Use Cases",
      "detail": "Which routes must work offline read-only and which mutations must queue for later sync."
    },
    {
      "field": "Auth & Privacy Rules",
      "detail": "Which API endpoints contain user-specific/sensitive data that must bypass persistent offline caches."
    },
    {
      "field": "Manifest & Install Targets",
      "detail": "App name, icons (192x192, 512x512, maskable), theme colors, and display mode (`standalone`)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Web App Manifest",
      "actions": [
        "Author `manifest.webmanifest` with valid `name`, `short_name`, `start_url`, `display: 'standalone'`, and regular + maskable icons.",
        "Link the manifest and Apple touch icon meta tags in the document `<head>`."
      ]
    },
    {
      "stepTitle": "Define Route-Specific Caching Strategies",
      "actions": [
        "Configure Workbox precaching for the app shell and hashed build artifacts with automatic old-cache cleanup.",
        "Assign `CacheFirst` (with expiration `maxEntries`/`maxAgeSeconds`) for fonts/images, `NetworkFirst` for navigation/API reads, and `NetworkOnly` for auth/checkout endpoints."
      ]
    },
    {
      "stepTitle": "Implement Offline Fallback and Mutation Queue",
      "actions": [
        "Provide a precached `/offline.html` fallback for uncached navigation requests when the network is down.",
        "Queue failed offline mutations in IndexedDB (via `workbox-background-sync` or custom queue) with idempotency keys and replay on reconnect."
      ]
    },
    {
      "stepTitle": "Build Safe Service Worker Update Lifecycle",
      "actions": [
        "Listen for `waiting` service worker state and display a toast/banner allowing the user to reload and activate the new version.",
        "On logout, purge user-scoped runtime caches and IndexedDB stores."
      ]
    },
    {
      "stepTitle": "Verify Offline, Update, and Quota Behavior",
      "actions": [
        "Test in Chrome DevTools Application panel under 'Offline' and 'Update on reload' modes.",
        "Verify Lighthouse PWA installability checks and zero 404 chunk errors across simulated version upgrades."
      ]
    }
  ],
  "rules": [
    "Navigation Strategy Rule: HTML documents must NEVER use `CacheFirst`; otherwise users remain pinned to old chunk manifests after deploy.",
    "Cache Expiration Rule: every runtime `Cache` must define both `maxEntries` and `maxAgeSeconds` to prevent quota eviction.",
    "Logout Purge Rule: signing out must clear all runtime API caches and user IndexedDB tables before redirecting."
  ],
  "pitfalls": [
    "Calling `self.skipWaiting()` unconditionally during install while old tabs are still running lazy-loaded chunks from the previous build.",
    "Caching opaque (no-CORS) responses with `CacheFirst`, which can silently cache 500 errors or consume 7MB+ quota padding per entry.",
    "Forgetting `Service-Worker-Allowed` or placing `sw.js` in `/scripts/sw.js`, restricting its scope away from `/`."
  ],
  "checklist": [
    "Valid `manifest.webmanifest` and icon set.",
    "Workbox / Service Worker implementation with explicit per-route caching and expiration rules.",
    "Offline fallback page and idempotent IndexedDB/Background Sync queue (if mutations are in scope).",
    "Safe update-prompt UI and logout cache-cleanup handler."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
