#!/usr/bin/env bash
# Install the channel-forge skill for an agent that reads a skills folder.
#
#   bash install-skill.sh                  # ~/.claude/skills/channel-forge
#   bash install-skill.sh --dir ~/.codex/skills
#   bash install-skill.sh --copy           # copy instead of symlink
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$HERE/skills/channel-forge"
TARGET_DIR="${HOME}/.claude/skills"
MODE="link"

while [ $# -gt 0 ]; do
  case "$1" in
    --dir) TARGET_DIR="$2"; shift 2 ;;
    --copy) MODE="copy"; shift ;;
    -h|--help)
      grep '^#' "$0" | sed 's/^# \{0,1\}//' | head -8
      exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
done

if [ ! -d "$SOURCE" ]; then
  echo "error: skill folder not found at $SOURCE" >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"
TARGET="$TARGET_DIR/channel-forge"
rm -rf "$TARGET"

if [ "$MODE" = "copy" ]; then
  cp -r "$SOURCE" "$TARGET"
  echo "copied  $SOURCE -> $TARGET"
else
  ln -s "$SOURCE" "$TARGET"
  echo "linked  $SOURCE -> $TARGET"
fi

echo
echo "Restart the agent, then check it can see the skill:"
echo "  - Claude Code: /skills, or ask \"which skills do you have?\""
echo "  - Codex: point it at $TARGET/SKILL.md, or at AGENTS.md in this repo"
echo
echo "The skill needs this repo installed to run its commands:"
echo "  pip install -r requirements.txt -r requirements-media.txt"
