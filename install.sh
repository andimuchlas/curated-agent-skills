#!/usr/bin/env bash
# Install the skills in ./skills into the AI coding assistants found on this machine.
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/skills" && pwd)"

# id | display name | skills directory | commands that indicate the tool | config dirs that indicate the tool
TOOLS=(
  "claude|Claude Code|${HOME}/.claude/skills|claude|${HOME}/.claude"
  "agy|Google Antigravity|${HOME}/.gemini/config/skills|agy antigravity|${HOME}/.gemini/config ${HOME}/.gemini/antigravity-cli ${HOME}/.gemini/antigravity-ide ${HOME}/.gemini/antigravity"
  "gemini|Gemini CLI|${HOME}/.gemini/skills|gemini|"
  "codex|OpenAI Codex|${HOME}/.codex/skills|codex|${HOME}/.codex"
)

USE_SYMLINK=false
DO_UNINSTALL=false
DRY_RUN=false
MODE="auto"
SELECTED=()

usage() {
  cat <<'EOF'
Usage: ./install.sh [TARGETS] [OPTIONS]

With no target, installs only into the assistants detected on this machine
(by their command on PATH or their config directory).

Targets:
  --claude     Claude Code          ~/.claude/skills
  --agy        Google Antigravity   ~/.gemini/config/skills
  --gemini     Gemini CLI           ~/.gemini/skills
  --codex      OpenAI Codex         ~/.codex/skills
  --all        All four, even if not detected

Options:
  --symlink, -s    Link to this repo instead of copying (edits go live immediately)
  --uninstall, -u  Remove these skills from the targets
  --dry-run, -n    Show what would happen without changing anything
  --help, -h       Show this help
EOF
}

for arg in "$@"; do
  case "$arg" in
    --claude|claude|claude-code) SELECTED+=("claude"); MODE="explicit" ;;
    --agy|agy|antigravity)       SELECTED+=("agy"); MODE="explicit" ;;
    --gemini|gemini)             SELECTED+=("gemini"); MODE="explicit" ;;
    --codex|codex)               SELECTED+=("codex"); MODE="explicit" ;;
    --all|all)                   MODE="all" ;;
    --symlink|-s)                USE_SYMLINK=true ;;
    --uninstall|-u)              DO_UNINSTALL=true ;;
    --dry-run|-n)                DRY_RUN=true ;;
    --help|-h)                   usage; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; usage >&2; exit 1 ;;
  esac
done

field() { echo "$1" | cut -d'|' -f"$2"; }

detected() {
  local entry="$1" cmd dir
  for cmd in $(field "$entry" 4); do
    command -v "$cmd" >/dev/null 2>&1 && return 0
  done
  for dir in $(field "$entry" 5); do
    [ -d "$dir" ] && return 0
  done
  return 1
}

run() {
  if [ "$DRY_RUN" = true ]; then echo "  [dry-run] $*"; else "$@"; fi
}

manage_target() {
  local target_dir="$1" tool_name="$2" count=0 skill name link

  if [ "$DO_UNINSTALL" = true ]; then
    echo "Uninstalling from ${tool_name} (${target_dir})"
    for skill in "${SOURCE_DIR}"/*/; do
      name="$(basename "$skill")"
      if [ -e "${target_dir}/${name}" ] || [ -L "${target_dir}/${name}" ]; then
        run rm -rf "${target_dir:?}/${name}"
        count=$((count + 1))
      fi
    done
    echo "Removed ${count} skills."
    echo ""
    return
  fi

  echo "$([ "$USE_SYMLINK" = true ] && echo Linking || echo Installing) skills for ${tool_name} -> ${target_dir}"
  run mkdir -p "${target_dir}"
  for skill in "${SOURCE_DIR}"/*/; do
    skill="${skill%/}"
    name="$(basename "$skill")"
    run rm -rf "${target_dir:?}/${name}"
    if [ "$USE_SYMLINK" = true ]; then
      run ln -s "${skill}" "${target_dir}/${name}"
    else
      run cp -R "${skill}" "${target_dir}/${name}"
    fi
    count=$((count + 1))
  done

  # Remove dangling symlinks left behind by skills deleted from this repo.
  for link in "${target_dir}"/*; do
    if [ -L "${link}" ] && [ ! -e "${link}" ] && [[ "$(readlink "${link}")" == "${SOURCE_DIR}"/* ]]; then
      run rm "${link}"
      echo "  pruned stale link: $(basename "${link}")"
    fi
  done
  echo "Configured ${count} skills."
  echo ""
}

TARGETS=()
for entry in "${TOOLS[@]}"; do
  id="$(field "$entry" 1)"
  case "$MODE" in
    all) TARGETS+=("$entry") ;;
    explicit) [[ " ${SELECTED[*]} " == *" ${id} "* ]] && TARGETS+=("$entry") ;;
    auto) detected "$entry" && TARGETS+=("$entry") ;;
  esac
done

if [ "$MODE" = "auto" ]; then
  names=()
  for entry in "${TARGETS[@]+"${TARGETS[@]}"}"; do names+=("$(field "$entry" 2)"); done
  if [ ${#TARGETS[@]} -eq 0 ]; then
    echo "No supported assistant detected (Claude Code, Antigravity, Gemini CLI, Codex)." >&2
    echo "Pass a target explicitly, e.g. ./install.sh --claude, or --all." >&2
    exit 1
  fi
  echo "Detected: $(printf '%s, ' "${names[@]}" | sed 's/, $//')"
  echo ""
fi

for entry in "${TARGETS[@]}"; do
  manage_target "$(field "$entry" 3)" "$(field "$entry" 2)"
done
echo "Done."
