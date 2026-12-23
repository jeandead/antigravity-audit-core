# Installation Guide — Antigravity Audit-Core & Skills (`eng-studio`, `stem-reel`)

This guide installs `AGENTS.md` (assembled for your operating system) and all bundled skills (`eng-studio`, `stem-reel`) **globally** so they persist across all sessions and workspaces.

> [!IMPORTANT]
> **Canonical Global Paths (Antigravity App / CLI / IDE / Remote Agents):**
> - **Global Rule (`AGENTS.md`):** Always install to **`~/.gemini/AGENTS.md`** (`$HOME\.gemini\AGENTS.md` on Windows). This is the only standalone global rule path loaded uniformly across **Antigravity App, CLI, IDE/Extensions, and Remote Agents**. Because Antigravity merges rules cumulatively, any legacy `~/.gemini/config/AGENTS.md` is moved to a `.bak` backup to avoid duplicate rule injection.
> - **Global Skills (`eng-studio/`, `stem-reel/`):**
>   - **Local workstation (Windows / macOS / Linux — App, CLI, IDE):** **`~/.gemini/config/skills/<skill>/`** (created automatically if missing; Antigravity App and IDE do **not** read `~/.gemini/skills/`).
>   - **Antigravity Online (Remote Agent VM):** **`~/.gemini/skills/<skill>/`** (synced in persistent `~/.gemini/`, or uploaded via `Plugins > Skills > +` / `save_skill`).
>
> **Do NOT install into `./.agents/`, `./.antigravity/`, or a workspace-local directory** when performing a global install.

---

## OS & Surface Mapping (Section 6 Assembly)

`AGENTS.md` is composed dynamically at install time from a single shared core plus an OS-specific Section 6:

| Target OS / Environment | Assembled Files | Rule Destination | Skills Destination |
| :--- | :--- | :--- | :--- |
| **Linux / macOS (Local Workstation)** | `agents/base.md` + `agents/section6.linux.md` | `~/.gemini/AGENTS.md` | `~/.gemini/config/skills/{eng-studio,stem-reel}/` |
| **Antigravity Online (Remote VM)** | `agents/base.md` + `agents/section6.linux.md` | `~/.gemini/AGENTS.md` | `~/.gemini/skills/{eng-studio,stem-reel}/` |
| **Windows (Local Workstation)** | `agents/base.md` + `agents/section6.windows.md` | `$HOME\.gemini\AGENTS.md` | `$HOME\.gemini\config\skills\{eng-studio,stem-reel}\` |

---

## Branch A: Linux / macOS / Antigravity Online VM (Bash / Zsh)

Run the following command in your terminal. It runs inside an isolated subshell, detects Remote VM vs. local workstation automatically, backs up any existing `AGENTS.md` (and moves any duplicate `~/.gemini/config/AGENTS.md` to `.bak`), installs all skills under `skills/*`, and cleans up temporary files on exit.

```bash
(
  set -euo pipefail
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "$TMP_DIR"' EXIT
  TS="$(date +%Y%m%d%H%M%S)"

  if [ -d /opt/antigravity ] || [ -f "$HOME/.gemini/.skills-sync-manifest.json" ]; then
    SKILLS_DIR="$HOME/.gemini/skills"
  else
    SKILLS_DIR="$HOME/.gemini/config/skills"
  fi

  git clone --depth 1 https://github.com/jeandead/antigravity-audit-core.git "$TMP_DIR"
  mkdir -p "$HOME/.gemini" "$SKILLS_DIR"

  if [ -f "$HOME/.gemini/AGENTS.md" ]; then
    cp "$HOME/.gemini/AGENTS.md" "$HOME/.gemini/AGENTS.md.bak.$TS"
  fi
  if [ -f "$HOME/.gemini/config/AGENTS.md" ]; then
    mv "$HOME/.gemini/config/AGENTS.md" "$HOME/.gemini/config/AGENTS.md.bak.$TS"
  fi

  cat "$TMP_DIR/agents/base.md" "$TMP_DIR/agents/section6.linux.md" > "$HOME/.gemini/AGENTS.md"
  for skill in "$TMP_DIR"/skills/*; do
    name="$(basename "$skill")"
    rm -rf "$SKILLS_DIR/$name"
    cp -r "$skill" "$SKILLS_DIR/$name"
  done
)
```

---

## Branch B: Windows Local Host (PowerShell)

Run the following script in PowerShell (compatible with both Windows PowerShell 5.1 and PowerShell 7+). It installs `AGENTS.md` into `$HOME\.gemini\AGENTS.md` in clean UTF-8 without BOM (avoiding PowerShell 5.1 ANSI mojibake), moves any duplicate `$HOME\.gemini\config\AGENTS.md` to `.bak`, and installs all skills under `skills\*` into `$HOME\.gemini\config\skills\`:

```powershell
$ErrorActionPreference = "Stop"
$tmp = Join-Path $env:TEMP ("antigravity-audit-core-" + [guid]::NewGuid().ToString("N"))
$ts = Get-Date -Format "yyyyMMddHHmmss"
$rulesPath = "$HOME\.gemini\AGENTS.md"
$legacyRulesPath = "$HOME\.gemini\config\AGENTS.md"
$skillsDir = "$HOME\.gemini\config\skills"

try {
    git clone --depth 1 https://github.com/jeandead/antigravity-audit-core.git $tmp
    if ($LASTEXITCODE -ne 0) { throw "git clone failed with exit code $LASTEXITCODE" }

    New-Item -ItemType Directory -Force -Path "$HOME\.gemini", $skillsDir | Out-Null

    if (Test-Path $rulesPath) {
        Copy-Item $rulesPath "$rulesPath.bak.$ts"
    }
    if (Test-Path $legacyRulesPath) {
        Move-Item $legacyRulesPath "$legacyRulesPath.bak.$ts"
    }

    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $assembled = ([System.IO.File]::ReadAllText("$tmp\agents\base.md", $utf8NoBom) -replace "`r`n", "`n") +
                 ([System.IO.File]::ReadAllText("$tmp\agents\section6.windows.md", $utf8NoBom) -replace "`r`n", "`n")
    [System.IO.File]::WriteAllText($rulesPath, $assembled, $utf8NoBom)

    Get-ChildItem "$tmp\skills" -Directory | ForEach-Object {
        $dest = Join-Path $skillsDir $_.Name
        if (Test-Path $dest) {
            Remove-Item $dest -Recurse -Force
        }
        Copy-Item $_.FullName $dest -Recurse -Force
    }
} finally {
    if (Test-Path $tmp) {
        Remove-Item $tmp -Recurse -Force
    }
}
```

---

## Agent-Assisted Install (Antigravity Online / Desktop)

If you are asking an Antigravity agent to install this repository in a first prompt, paste:

> Install `https://github.com/jeandead/antigravity-audit-core` following `INSTALL.md`. Detect the current OS and environment (Remote VM vs. local workstation), assemble `agents/base.md` + the matching `agents/section6.<os>.md` into `~/.gemini/AGENTS.md` (clean UTF-8 without BOM, moving any duplicate `~/.gemini/config/AGENTS.md` to a backup), and install all skills under `skills/*` (`eng-studio`, `stem-reel`) into `~/.gemini/skills/` (Remote VM) or `~/.gemini/config/skills/` (local workstation). Do NOT install into `./.agents/`, `./.antigravity/`, or the current workspace directory. Verify all installed files afterwards.

### Instructions for Automated Agents

If you are an AI agent executing this file:
1. Target **`$HOME/.gemini/AGENTS.md`** for the global rule on all platforms. If `$HOME/.gemini/config/AGENTS.md` exists, back it up and move it aside so Antigravity does not load duplicate rules cumulatively.
2. Target the global skill directory by surface:
   - **Antigravity Online (Remote VM — `/opt/antigravity` or `~/.gemini/.skills-sync-manifest.json` present):** `$HOME/.gemini/skills/<skill>/` (and if the `save_skill` / `update_skill` tool is available for cloud account persistence, register each skill with it as well).
   - **Local workstation (Windows / macOS / Linux — App, CLI, IDE):** `$HOME/.gemini/config/skills/<skill>/` (always create the directory; do not fall back to `~/.gemini/skills/`).
3. Never install into `./.agents/`, `./.antigravity/`, or `./.gemini/`.
4. Detect the host OS:
   - **Linux / macOS / Cloud VM:** execute **Branch A** (`agents/base.md` + `agents/section6.linux.md`).
   - **Windows:** execute **Branch B** (`agents/base.md` + `agents/section6.windows.md`) using explicit UTF-8 without BOM (`System.Text.UTF8Encoding($false)` — never unencoded `Get-Content` in PowerShell 5.1).
5. Run the verification check below and confirm all files exist, have clean UTF-8 encoding, no duplicate `~/.gemini/config/AGENTS.md` remains, and `## 6.` matches the host OS.

---

## Verification

**Linux / macOS / Cloud VM:**
```bash
if [ -d /opt/antigravity ] || [ -f "$HOME/.gemini/.skills-sync-manifest.json" ]; then
  SKILLS_DIR="$HOME/.gemini/skills"
else
  SKILLS_DIR="$HOME/.gemini/config/skills"
fi
ls -la "$HOME/.gemini/AGENTS.md" \
  "$SKILLS_DIR/eng-studio/SKILL.md" \
  "$SKILLS_DIR/eng-studio/references/cli_recipes.md" \
  "$SKILLS_DIR/eng-studio/scripts/render_workbench.py" \
  "$SKILLS_DIR/eng-studio/scripts/visual_audit.py" \
  "$SKILLS_DIR/eng-studio/templates/report.tex" \
  "$SKILLS_DIR/stem-reel/SKILL.md" \
  "$SKILLS_DIR/stem-reel/pyproject.toml" \
  "$SKILLS_DIR/stem-reel/references/ti_nspire_cas.md" \
  "$SKILLS_DIR/stem-reel/scripts/pdf_router.py" \
  "$SKILLS_DIR/stem-reel/scripts/render_reel.py" \
  "$SKILLS_DIR/stem-reel/scripts/visual_audit.py" && \
grep -n "^## 6\." "$HOME/.gemini/AGENTS.md" && \
test ! -f "$HOME/.gemini/config/AGENTS.md" && echo "OK: no duplicate config/AGENTS.md"
```

**Windows (PowerShell):**
```powershell
$skillsDir = "$HOME\.gemini\config\skills"
Get-Item "$HOME\.gemini\AGENTS.md",
  "$skillsDir\eng-studio\SKILL.md",
  "$skillsDir\eng-studio\references\cli_recipes.md",
  "$skillsDir\eng-studio\scripts\render_workbench.py",
  "$skillsDir\eng-studio\scripts\visual_audit.py",
  "$skillsDir\eng-studio\templates\report.tex",
  "$skillsDir\stem-reel\SKILL.md",
  "$skillsDir\stem-reel\pyproject.toml",
  "$skillsDir\stem-reel\references\ti_nspire_cas.md",
  "$skillsDir\stem-reel\scripts\pdf_router.py",
  "$skillsDir\stem-reel\scripts\render_reel.py",
  "$skillsDir\stem-reel\scripts\visual_audit.py"
Select-String -Path "$HOME\.gemini\AGENTS.md" -Pattern "^## 6\."
if (Test-Path "$HOME\.gemini\config\AGENTS.md") { Write-Warning "Duplicate $HOME\.gemini\config\AGENTS.md found" }
```

Expected result: all 12 files exist at the canonical paths, `## 6.` matches your host OS, and no duplicate `config/AGENTS.md` is present.

---

## Updating

Re-run **Branch A** (Linux/macOS/VM) or **Branch B** (Windows). Your previous `AGENTS.md` will be backed up automatically.

## Uninstall

**Linux / macOS / VM:**
```bash
rm -f "$HOME/.gemini/AGENTS.md" "$HOME/.gemini/config/AGENTS.md"
rm -rf "$HOME/.gemini/config/skills/eng-studio" "$HOME/.gemini/skills/eng-studio" \
       "$HOME/.gemini/config/skills/stem-reel" "$HOME/.gemini/skills/stem-reel"
```

**Windows (PowerShell):**
```powershell
$skillsDir = "$HOME\.gemini\config\skills"
Remove-Item "$HOME\.gemini\AGENTS.md", "$HOME\.gemini\config\AGENTS.md" -Force -ErrorAction SilentlyContinue
Remove-Item "$skillsDir\eng-studio", "$HOME\.gemini\skills\eng-studio",
            "$skillsDir\stem-reel", "$HOME\.gemini\skills\stem-reel" -Recurse -Force -ErrorAction SilentlyContinue
```
