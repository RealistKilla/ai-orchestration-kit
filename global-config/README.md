# Global Config Map

This folder mirrors the exact user-home layout that Antigravity (and shared coding agents) load automatically on every project.

| Folder in this repo | Destination on your machine | Purpose |
|---|---|---|
| `gemini/agents/` | `~/.gemini/config/agents/` | 5 general-development sub-agents (`coordinator`, `codebase-researcher`, `implementer`, `verifier`, `github-operator`) |
| `gemini/skills/` | `~/.gemini/config/skills/` | 4 global frontend/UI/browser skills (`design-taste-frontend`*, `image-to-code`, `playwright-cli`, `web-design-guidelines`) |
| `gemini/plugins/` | `~/.gemini/config/plugins/` | 3 installed plugins (`chrome-devtools-plugin`, `github`, `google-antigravity-sdk`) |
| `gemini/mcp_config.example.json` | `~/.gemini/config/mcp_config.json` *(copy & fill in only keys you use)* | Sanitized template for all 12 MCP servers — **zero real secrets** |
| `agents-shared/skills/` | `~/.agents/skills/` | 5 mobile/discovery skills (`agent-device`, `android-emulator`, `dogfood`, `find-skills`, `ios-simulator`) |
| `agents-shared/.skill-lock.json` | `~/.agents/.skill-lock.json` | Lockfile tracking upstream skill sources |

*\*`design-taste-frontend/assets/` (~34 MB of bundled media) is excluded to keep this repo lightweight. To pull the complete upstream pack, run `npx skills add Leonxlnx/taste-skill`.*

Use `scripts/install-global-setup.ps1` (Windows) or `scripts/install-global-setup.sh` (macOS/Linux) to copy these safely without overwriting an existing `mcp_config.json`.
