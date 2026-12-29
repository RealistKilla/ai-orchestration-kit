# AI Orchestration Kit

A real, working snapshot of an entire **Antigravity AI orchestration setup** — built to help you turn one AI chat into a specialized software team **plus** a full automated short-form AI video studio (`shortform-studio`).

> **Brand new to AI orchestration?** You don't need any prior setup experience. Read this overview first, then follow **[SETUP_NEW_MACHINE.md](./SETUP_NEW_MACHINE.md)** step by step to get running in about 15 minutes.

---

## What Is AI Orchestration? (In Plain English)

Instead of asking one giant AI prompt to research a codebase, write code, run tests, check its own work, and manage Git — **AI orchestration splits the job across specialists**, just like a real engineering team:

- One **Coordinator** breaks down your request and hands off tasks.
- A **Researcher** reads the code and docs first (without breaking anything).
- An **Implementer** writes the code and tests.
- A **Verifier** independently tests the result like a strict QA engineer.
- A **GitHub Operator** handles Git/PR work safely (and never commits behind your back).

On top of that crew, you plug in:
- **Skills** — reusable step-by-step playbooks the AI reads when a task matches (like frontend design, Playwright browser testing, or vertical video scripting).
- **MCP Servers** — live connections to external tools (Chrome DevTools, GitHub, Supabase, Notion, Figma, Blender, and more).
- **Plugins** — neat bundles combining related skills, rules, and MCP configs.

```mermaid
flowchart TD
    U["You (Plain-English Request)"] --> C["coordinator (pro)<br/>Breaks down & delegates"]
    C --> R["codebase-researcher (flash)<br/>Read-only code, Notion, Figma & Stitch"]
    C --> I["implementer (pro)<br/>Writes code + Bun & Playwright tests"]
    C --> V["verifier (pro)<br/>Independent QA, browser & build checks"]
    C --> G["github-operator (flash)<br/>Git & GitHub (never auto-commits)"]

    subgraph Ext["Shared Capabilities"]
        S["Skills<br/>(9 global + studio skills)"]
        P["Plugins<br/>(chrome-devtools, github, antigravity-sdk)"]
        M["MCP Servers<br/>(12 sanitized templates)"]
    end

    C -.-> Ext
    I -.-> Ext
    V -.-> Ext
    U --> SFS["projects/shortform-studio/<br/>AI Shorts & Reels Studio"]
```

---

## Repository Folder Tour

Everything inside this repo is copied directly from a real production setup — **only API keys, personal file paths, and heavy media binaries were stripped/redacted.**

```text
ai-orchestration-kit/
├── README.md                          # You are here — big-picture beginner guide
├── SETUP_NEW_MACHINE.md               # Step-by-step install guide for a fresh computer
├── .gitignore                         # Blocks secrets (.env, mcp_config.json) & media binaries
├── scripts/
│   ├── install-global-setup.ps1       # 1-command installer for Windows PowerShell
│   └── install-global-setup.sh        # 1-command installer for macOS / Linux
├── global-config/
│   ├── README.md                      # Maps every subfolder to its ~/.gemini / ~/.agents destination
│   ├── gemini/
│   │   ├── agents/                    # 5 general-development sub-agents (copied verbatim)
│   │   ├── skills/                    # 4 global design/UI/Playwright skills
│   │   ├── plugins/                   # 3 plugins (chrome-devtools, github, google-antigravity-sdk)
│   │   └── mcp_config.example.json    # Sanitized template for all 12 MCP servers (no secrets!)
│   └── agents-shared/
│       ├── skills/                    # 5 mobile/emulator/discovery skills
│       └── .skill-lock.json           # Upstream skill source lockfile
└── projects/
    └── shortform-studio/              # Complete AI vertical video studio (scripts, workflows, skills)
```

---

## 1. The 5 General-Development Sub-Agents

Located in [`global-config/gemini/agents/`](./global-config/gemini/agents/):

| Sub-Agent | Model | Role | Key Safety / Quality Rule |
|---|---|---|---|
| **`coordinator`** | `pro` | Primary point of contact; plans, delegates, synthesizes | Orchestrates instead of doing specialist work directly |
| **`codebase-researcher`** | `flash` | Read-only codebase, Notion, Figma & Stitch research | Separates *Confirmed* vs. *Inferred* vs. *Unknown*; never edits code |
| **`implementer`** | `pro` | Feature coding, bug fixes, refactors & tests | Always writes **Bun** unit/integration tests + **Playwright** E2E tests |
| **`verifier`** | `pro` | Independent QA engineer checking every requirement | Runs tests, builds, lint, and Chrome browser checks — doesn't trust reports blindly |
| **`github-operator`** | `flash` | Git inspection, branches, PRs, issues, repo metadata | **Strict rule:** never auto-commits, never auto-merges, never auto-pushes without explicit approval |

The normal workflow automatically flows:
**Research → Implementation → Verification → Git/GitHub (only when you ask)**

---

## 2. Included Skills & Plugins

### Global Skills (9 total)
- **Web, Design & Browser (`global-config/gemini/skills/`):**
  - `design-taste-frontend` — high-craft landing page & web UI system *(heavy `assets/` pack excluded; see [SETUP_NEW_MACHINE.md](./SETUP_NEW_MACHINE.md) for optional full install)*
  - `image-to-code` — turns design images into clean, matching frontend code
  - `playwright-cli` — browser automation and Playwright testing
  - `web-design-guidelines` — UI/UX, accessibility, and best-practices review
- **Mobile & Discovery (`global-config/agents-shared/skills/`):**
  - `agent-device`, `android-emulator`, `ios-simulator`, `dogfood`, `find-skills`

### Plugins (`global-config/gemini/plugins/`)
- `chrome-devtools-plugin` — debugging, accessibility, LCP, cookies & memory leaks
- `github` — official `gh` CLI workflows for PRs, issues, Actions & repos
- `google-antigravity-sdk` — guides for building autonomous agents with the Antigravity Python SDK

---

## 3. MCP Servers Template (12 Servers)

Located at [`global-config/gemini/mcp_config.example.json`](./global-config/gemini/mcp_config.example.json). All tokens and machine-specific paths are replaced with clear placeholders like `YOUR_NOTION_TOKEN`.

| Type | Servers | Setup Needed |
|---|---|---|
| **Zero-Key (npx / Remote)** | `chrome-devtools-mcp`, `shadcn`, `better-auth`, `expo`, `supabase` | Works out of the box (some prompt browser OAuth on first call) |
| **Local Companion App** | `figma-dev-mode-mcp-server`, `vbox-recognizer`, `blender` | Start the matching local app/bridge when you want to use it |
| **API Key / Token Required** | `StitchMCP`, `notion-mcp-server`, `clerk`, `github-mcp-server` | Add your own key in `~/.gemini/config/mcp_config.json` (or remove unused entries) |

---

## 4. Included Project: `shortform-studio`

Located in [`projects/shortform-studio/`](./projects/shortform-studio/) — a complete vertical (`9:16`, `1080×1920`) AI video studio for YouTube Shorts, Instagram Reels, and Facebook Reels.

Highlights:
- **Two ready-to-use series lanes:** `01-retro-32bit-action` (PS1 low-poly action) and `02-gta-satire-cartoon` (*Sunburn County: The Bailout Wars*, 10-part Season 1).
- **13+ studio skills** (`short-hook`, `short-script`, `short-humanizer`, `short-title`, `short-thumbnail`, `short-seo-captions`, `short-retention`, `short-stats`, `short-reply`, plus series-specific visual/motion/writing skills).
- **Verbose Scene-First Screenplay Format:** Full spatial maps, prop/hand locks (prevents extra limbs), off-screen-safe audio rules (prevents hallucinated props), and automated duration linting (`scripts/lint_short.py`).
- **One-Shot Sitcom Formula (`8 × 6–10s`):** Locked camera setups with zero `last_frame` drift chaining, rendered cleanly via **Gemini Omni 1.2 Flash** (`scripts/gemini_omni_client.py`) and stitched with FFmpeg (`scripts/assemble_episode.py`).
- **Closed-loop orchestration runners:** `workflows/episode_keyframe_loop.py` and `workflows/episode_video_loop.py` with strict JSON critic rubrics and spend guardrails.
- **Local fallback architecture:** Optional Blender MCP + ComfyUI/Wan 2.1 + Chatterbox documentation (`PIPELINE_README.md`).

*(Rendered `.mp4`, `.jpg`, `.png`, `.wav`, `ComfyUI/`, and `tools/` binaries are gitignored — only scripts, prompts, workflows, docs, and analytics templates live in Git.)*

---

## Ready to Set It Up?

Follow the step-by-step guide here: **[SETUP_NEW_MACHINE.md](./SETUP_NEW_MACHINE.md)**

> **Security Note:** This repository intentionally contains **zero** real API keys, OAuth tokens, `.env` files, or personal config files (`config.json`, `mcp_config.json`, `mcp_oauth_tokens.json`). Never commit real secrets back to a public fork.
