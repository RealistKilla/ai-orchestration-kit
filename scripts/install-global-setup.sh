#!/usr/bin/env bash
set -euo pipefail

FORCE=0
if [[ "${1:-}" == "--force" || "${1:-}" == "-f" ]]; then
  FORCE=1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
GEMINI_DST="${HOME}/.gemini/config"
AGENTS_DST="${HOME}/.agents"

copy_dir_children() {
  local src="$1"
  local dst="$2"
  local label="$3"
  [[ -d "$src" ]] || { echo "  [WARN] Missing source: $src"; return; }
  mkdir -p "$dst"
  for item in "$src"/*; do
    [[ -d "$item" ]] || continue
    local name
    name="$(basename "$item")"
    local target="${dst}/${name}"
    if [[ -d "$target" && "$FORCE" -ne 1 ]]; then
      echo "  [SKIP] ${label}/${name} already exists (pass --force to overwrite)."
    else
      rm -rf "$target"
      cp -R "$item" "$target"
      echo "  [OK]   Installed ${label}/${name}"
    fi
  done
}

echo "=== Installing AI Orchestration Kit ==="
echo "Source: ${REPO_ROOT}"
echo "Target: ${GEMINI_DST} and ${AGENTS_DST}"
echo

copy_dir_children "${REPO_ROOT}/global-config/gemini/agents" "${GEMINI_DST}/agents" "agents"
copy_dir_children "${REPO_ROOT}/global-config/gemini/skills" "${GEMINI_DST}/skills" "gemini/skills"
copy_dir_children "${REPO_ROOT}/global-config/gemini/plugins" "${GEMINI_DST}/plugins" "plugins"
copy_dir_children "${REPO_ROOT}/global-config/agents-shared/skills" "${AGENTS_DST}/skills" ".agents/skills"

if [[ -f "${REPO_ROOT}/global-config/agents-shared/.skill-lock.json" ]]; then
  if [[ ! -f "${AGENTS_DST}/.skill-lock.json" || "$FORCE" -eq 1 ]]; then
    cp "${REPO_ROOT}/global-config/agents-shared/.skill-lock.json" "${AGENTS_DST}/.skill-lock.json"
    echo "  [OK]   Installed .agents/.skill-lock.json"
  fi
fi

MCP_EXAMPLE="${REPO_ROOT}/global-config/gemini/mcp_config.example.json"
MCP_LIVE="${GEMINI_DST}/mcp_config.json"
echo
if [[ -f "$MCP_LIVE" ]]; then
  echo "  [KEEP] Existing ${MCP_LIVE} left untouched so your keys stay safe."
  echo "         Compare manually with ${MCP_EXAMPLE} to add new servers."
else
  cp "$MCP_EXAMPLE" "$MCP_LIVE"
  echo "  [OK]   Created ${MCP_LIVE} from template."
  echo "         Open it and fill in ONLY the MCP servers/API keys you plan to use."
fi

echo
echo "Done! Restart Antigravity (or refresh MCP Servers) to load everything."
echo "Next: follow SETUP_NEW_MACHINE.md to verify your crew and optionally set up shortform-studio."
