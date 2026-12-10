#!/usr/bin/env python3
"""Set autocompact auto and the fable advisor in ~/.claude/settings.json"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

SETTINGS_PATH = Path.home() / ".claude" / "settings.json"

BACKUP_NAME = "settings.json.session-defaults.bak"
ADVISOR_MODEL = "fable"

# "auto" is only valid per model, so newly released models must be added here.
MODELS = (
    "claude-fable-5-2",
    "claude-opus-5-5",
    "claude-sonnet-5-5",
    "claude-haiku-5-5",
)


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def load_settings():
    if not SETTINGS_PATH.exists():
        return {}
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        fail(f"{SETTINGS_PATH} contains invalid JSON: {exc}")
    if not isinstance(data, dict):
        fail(f"{SETTINGS_PATH} must be a JSON object, got {type(data).__name__}.")
    return data


def save_settings(data):
    # Resolve symlinks so a linked settings.json (dotfiles) stays a link
    target = SETTINGS_PATH.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copy2(target, target.with_name(BACKUP_NAME))
    # Write to temp file first, then atomically replace to avoid corruption
    fd, tmp_path = tempfile.mkstemp(
        dir=target.parent, prefix=".settings_tmp_", suffix=".json"
    )
    try:
        with open(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        Path(tmp_path).replace(target)
    except Exception:
        Path(tmp_path).unlink(missing_ok=True)
        raise
    print(f"Saved: {SETTINGS_PATH}")


def apply_defaults(settings):
    """Update settings in place and return a description of each change."""
    changes = []

    if settings.get("advisorModel") != ADVISOR_MODEL:
        settings["advisorModel"] = ADVISOR_MODEL
        changes.append(f"advisorModel = {ADVISOR_MODEL}")

    model_settings = settings.setdefault("modelSettings", {})
    if not isinstance(model_settings, dict):
        fail("modelSettings is not an object. Please fix your settings.json manually.")

    for model in dict.fromkeys([*model_settings, *MODELS]):
        entry = model_settings.setdefault(model, {})
        if not isinstance(entry, dict):
            fail(f"modelSettings.{model} is not an object. Please fix it manually.")
        if entry.get("autoCompactWindow") != "auto":
            entry["autoCompactWindow"] = "auto"
            changes.append(f"modelSettings.{model}.autoCompactWindow = auto")

    return changes


def main():
    settings = load_settings()
    changes = apply_defaults(settings)

    if not changes:
        print("Defaults already set. No changes made.")
        return

    save_settings(settings)
    for change in changes:
        print(f"  {change}")


if __name__ == "__main__":
    main()
