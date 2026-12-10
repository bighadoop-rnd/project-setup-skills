---
name: session-defaults-setup
description: This skill should be used when the user asks to "set autocompact auto globally", "set the advisor to fable for every session", "set up session defaults", "make /autocompact auto and /advisor fable the default", or wants those two settings applied to every Claude Code session across all projects.
version: 0.1.0
---

# Session Defaults Global Setup

Write two defaults into `~/.claude/settings.json` so they apply to every Claude Code session, without typing the slash commands.

## What This Does

| Instead of typing | Setting written |
|---|---|
| `/advisor fable` | `advisorModel: "fable"` |
| `/autocompact auto`, once per model | `modelSettings.<model>.autoCompactWindow: "auto"` |

- Covers every model already listed in `modelSettings`, plus Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5
- Overwrites any other `advisorModel` or `autoCompactWindow` value
- Keeps all other settings, backs up the old file to `settings.json.session-defaults.bak`
- Idempotent: no write when nothing needs to change

No hook is installed. A hook cannot run slash commands, and these are settings that Claude Code reads on its own.

## Installation Steps

### Step 1: Run the install script

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/session-defaults-setup/scripts/install-session-defaults.py"
```

### Step 2: Verify

```bash
python -c "
import json; from pathlib import Path
s = json.load(open(Path.home() / '.claude/settings.json', encoding='utf-8'))
print('advisorModel:', s.get('advisorModel'))
for m, v in s.get('modelSettings', {}).items():
    print(m, v.get('autoCompactWindow'))
"
```

### Step 3: Restart

Start a new session, then check `/advisor` and `/autocompact`.

## Troubleshooting

**A newer model does not use auto:** add its name to `MODELS` in the script and run it again. `"auto"` is only accepted per model; the top-level `autoCompactWindow` takes a number.

**A project uses different values:** `.claude/settings.json` and `.claude/settings.local.json` override the global file.

**Script reports invalid JSON:** fix `~/.claude/settings.json` first. The script does not touch a file it cannot read.

## Scripts

- [scripts/install-session-defaults.py](scripts/install-session-defaults.py): safe merge installer, idempotent
