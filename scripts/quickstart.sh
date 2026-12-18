#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="011"
SKILL_SLUG="web-pwa-offline-service-worker"
REPO_URL="https://github.com/vbc-official/web-pwa-offline-service-worker.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "App Shell & Build Tool" "Framework/bundler (Vite `vite-plugin-pwa`, Next.js Serwist/Workbox, or custom SW) and asset URL patterns."
  printf '  - %s: %s\n' "Offline Use Cases" "Which routes must work offline read-only and which mutations must queue for later sync."
  printf '  - %s: %s\n' "Auth & Privacy Rules" "Which API endpoints contain user-specific/sensitive data that must bypass persistent offline caches."
  printf '  - %s: %s\n' "Manifest & Install Targets" "App name, icons (192x192, 512x512, maskable), theme colors, and display mode (`standalone`)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Valid `manifest.webmanifest` and icon set."
  printf '%s\n' "2. [ ] Workbox / Service Worker implementation with explicit per-route caching and expiration rules."
  printf '%s\n' "3. [ ] Offline fallback page and idempotent IndexedDB/Background Sync queue (if mutations are in scope)."
  printf '%s\n' "4. [ ] Safe update-prompt UI and logout cache-cleanup handler."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
