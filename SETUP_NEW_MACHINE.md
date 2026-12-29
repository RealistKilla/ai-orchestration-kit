# Setting Up This AI Orchestration Kit on a New Machine

This guide assumes you have **never used AI orchestration, sub-agents, or MCP servers before**. Follow each step in order and you'll have the full multi-agent dev crew (and optionally `shortform-studio`) working on Windows, macOS, or Linux.

---

## Plain-English Glossary (2-Minute Read)

- **Antigravity:** Your AI coding app/IDE that discovers agents, skills, plugins, and MCP servers automatically.
- **Sub-Agent:** A specialist AI with its own instructions and tool permissions (e.g., `codebase-researcher` only reads, `implementer` codes, `verifier` tests).
- **Skill:** A folder with a `SKILL.md` checklist that teaches the AI *how* to do a specific workflow well. It only loads when needed, keeping chats fast.
- **Plugin:** A folder bundling related skills, rules, and/or an MCP server together.
- **MCP Server:** A small connector letting your AI talk to external tools like Chrome, GitHub, Supabase, Notion, Figma, or Blender.
- **API Key / Token:** A private password you generate on a service's dashboard so tools can act on your behalf. **Never paste real keys into Git or public chats.**

---

## Prerequisites

Install these core tools once on your new machine:

| Tool | Required? | Windows (`winget`) | macOS (`brew`) |
|---|---|---|---|
| **Antigravity App / IDE** | Yes | Install from Antigravity installer | Install from Antigravity installer |
| **Git** | Yes | `winget install Git.Git` | `brew install git` |
| **Node.js (LTS)** | Yes *(for `npx` MCP servers)* | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| **Python 3.10+** | Yes *(for `shortform-studio`)* | `winget install Python.Python.3.12` | `brew install python` |
| **GitHub CLI (`gh`)** | Recommended | `winget install GitHub.cli` | `brew install gh` |
| **Bun** | Recommended *(used by `implementer` tests)* | `powershell -c "irm bun.sh/install.ps1\|iex"` | `brew install oven-sh/bun/bun` |
| **FFmpeg** | Only for `shortform-studio` video stitching | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |
| **Docker Desktop** | Only for `github-mcp-server` container | `winget install Docker.DockerDesktop` | `brew install --cask docker` |

---

## Step 1: Clone This Repository

Pick a clean folder for your projects (for example `C:\source_control` on Windows or `~/source_control` on macOS/Linux):

```bash
git clone https://github.com/RealistKilla/ai-orchestration-kit.git
cd ai-orchestration-kit
```

---

## Step 2: Install the Global Multi-Agent Crew, Skills & Plugins

### Option A — One-Command Script (Recommended)

**Windows (PowerShell):**
```powershell
.\scripts\install-global-setup.ps1
```

**macOS / Linux:**
```bash
chmod +x ./scripts/install-global-setup.sh
./scripts/install-global-setup.sh
```

What the script safely does:
- Copies the **5 sub-agents** → `~/.gemini/config/agents/`
- Copies the **4 Gemini skills** → `~/.gemini/config/skills/`
- Copies the **3 plugins** → `~/.gemini/config/plugins/`
- Copies the **5 shared mobile/discovery skills + `.skill-lock.json`** → `~/.agents/`
- Copies `mcp_config.example.json` → `~/.gemini/config/mcp_config.json` **only if you don't already have one** (so it never deletes existing keys).

*(Pass `-Force` on PowerShell or `--force` on bash later if you want to overwrite existing agent/skill folders.)*

### Option B — Manual Copy (If You Prefer Doing It Yourself)

1. Copy `global-config/gemini/agents/*` → `~/.gemini/config/agents/`
2. Copy `global-config/gemini/skills/*` → `~/.gemini/config/skills/`
3. Copy `global-config/gemini/plugins/*` → `~/.gemini/config/plugins/`
4. Copy `global-config/agents-shared/skills/*` → `~/.agents/skills/`
5. Copy `global-config/agents-shared/.skill-lock.json` → `~/.agents/.skill-lock.json`
6. Copy `global-config/gemini/mcp_config.example.json` → `~/.gemini/config/mcp_config.json`

*(On Windows, `~` means `C:\Users\<YourUsername>`.)*

---

## Step 3: Clean Up & Configure Your MCP Servers

Open `~/.gemini/config/mcp_config.json` in any text editor.

1. **Delete any servers you don't use** (beginners: start with just `chrome-devtools-mcp` and `shadcn` — everything else is optional!).
2. **Fill in placeholders only for services you actually want connected:**
   - `notion-mcp-server` → replace `YOUR_NOTION_TOKEN` with your Notion internal integration token.
   - `clerk` → replace `YOUR_CLERK_SECRET_KEY` & `YOUR_CLERK_CLIENT_ID`.
   - `StitchMCP` → replace `YOUR_GOOGLE_STITCH_API_KEY`.
   - `github-mcp-server` → replace `YOUR_GITHUB_PAT` (requires Docker Desktop running) — *or delete it and rely on the included `github` plugin + `gh` CLI instead!*
   - `blender` → replace `<PATH_TO_SHORTFORM_STUDIO>` with your real path only if you install local Blender MCP.
3. **Restart Antigravity** (or click **Additional Options (`...`) → MCP Servers → Refresh**) so all agents, skills, and active MCP servers load cleanly.

---

## Step 4: Verify Your Multi-Agent Crew Works

Open any coding folder in Antigravity and try these quick sanity checks:

1. **Check discovery:** In chat or **Customizations / Agents**, confirm you see `coordinator`, `codebase-researcher`, `implementer`, `verifier`, and `github-operator`.
2. **Run a safe read-only test prompt:**
   > "Use `codebase-researcher` to summarize this repository's folder structure without modifying any files."
3. **Try a real coordinated workflow:**
   > "Act as `coordinator`: research how feature X works, implement a small fix with tests, verify it with `verifier`, and leave the changes uncommitted for me to review."
4. **Sign in to GitHub (optional):** Open **Plugins → GitHub → Accounts** inside Antigravity to connect your own GitHub account for `gh` commands.

> **Important habit:** Because `github-operator` enforces a strict **no auto-commit** rule, your agents will always leave code changes uncommitted in your editor so you can inspect the diff before committing or pushing.

---

## Step 5: Optional — Set Up `shortform-studio` (AI Video Studio)

If you want to run the included AI Shorts & Reels studio on the new machine:

1. **Open `projects/shortform-studio/`** as your workspace in Antigravity (or copy it to your own `source_control/shortform-studio/` folder).
2. **Verify Python linting works (free, zero API keys):**
   ```powershell
   python scripts/lint_short.py series/02-gta-satire-cartoon/episodes/s01e02-thirty-million-refund-portal
   ```
   You should see `Result: CLEAN`.
3. **Install the official `gemini-api` CLI (for Gemini Omni 1.2 Flash video + TTS):**
   - **Windows (PowerShell):**
     ```powershell
     iwr -useb https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.ps1 | iex
     ```
   - **macOS / Linux:** see [projects/shortform-studio/PIPELINE_README.md](./projects/shortform-studio/PIPELINE_README.md).
4. **Authenticate your own Google AI Studio API key:**
   ```powershell
   gemini-api configure
   ```
   *(Keys are stored securely in your OS credential store — never inside the repo.)*
5. **Run a zero-spend dry-run check:**
   In Antigravity, ask the agent:
   > "Run a dry-run of `workflows/episode_video_loop.py` on `series/02-gta-satire-cartoon/episodes/s01e02-thirty-million-refund-portal` at `720p`."
6. **Optional `reelops` workspace plugin:**
   `projects/shortform-studio/.agents/plugins/reelops/mcp_config.json` has a placeholder `<PATH_TO_REELOPS>`. If you don't use ReelOps, simply delete or disable that plugin folder; if you do, point it at your local built `apps/mcp/dist/index.js`.
7. **Optional local GPU fallback (Blender + ComfyUI + Chatterbox):**
   See [projects/shortform-studio/PIPELINE_README.md](./projects/shortform-studio/PIPELINE_README.md). Note that you don't need a local GPU if you use the cloud Gemini Omni pipeline.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| **PowerShell blocks `.\scripts\install-global-setup.ps1`** | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or run `powershell -ExecutionPolicy Bypass -File .\scripts\install-global-setup.ps1`. |
| **MCP server shows disconnected / red** | If you don't have an API key or local app for that server (like `clerk`, `notion-mcp-server`, `blender`, or `figma-dev-mode-mcp-server`), remove that block from `~/.gemini/config/mcp_config.json` and click **Refresh** in **MCP Servers**. |
| **`npx` not found** | Install Node.js LTS, then close and reopen your terminal / Antigravity so `PATH` refreshes. |
| **Want the full `design-taste-frontend` bundled assets (~34 MB)?** | Run `npx skills add Leonxlnx/taste-skill` (the core `SKILL.md`, `references/`, `library/`, and `scripts/` are already included here). |
| **Agent doesn't see newly added skills/agents** | Restart Antigravity once after running the install script. |
| **Git asks who you are on first commit** | Set your own identity: `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`. |

---

## Keeping This Kit Safe & Up to Date

- **Never commit** `~/.gemini/config/mcp_config.json`, `~/.gemini/config/config.json`, `mcp_oauth_tokens.json`, or any `.env` file.
- When you improve an agent, skill, or template on your main machine, copy the updated file back into `global-config/` (stripping any real keys first), review `git diff`, and push manually.
