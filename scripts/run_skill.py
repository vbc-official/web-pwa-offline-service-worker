#!/usr/bin/env python3
"""Python runner and input validator for web-pwa-offline-service-worker."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
