#!/usr/bin/env bash
# Tests for install.sh using a throwaway HOME and a PATH without real assistant CLIs.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
N_SKILLS=$(find "$ROOT/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')

# PATH with only the utilities install.sh needs (no claude/agy/gemini/codex).
mkdir -p "$WORK/sys" "$WORK/fakebin"
for u in bash cut basename mkdir rm ln cp readlink sed printf dirname cat; do
  ln -s "$(type -P "$u")" "$WORK/sys/$u"
done
printf '#!/bin/sh\n' > "$WORK/fakebin/agy"; chmod +x "$WORK/fakebin/agy"

inst() { local home="$1" path="$2"; shift 2; env -i HOME="$home" PATH="$path" "$WORK/sys/bash" "$ROOT/install.sh" "$@"; }
pass() { echo "ok - $1"; }
fail() { echo "FAIL - $1"; exit 1; }

# 1. Nothing detected -> exit 1 with guidance
mkdir -p "$WORK/h0"
if inst "$WORK/h0" "$WORK/sys" >"$WORK/out" 2>&1; then fail "no tools should exit 1"; fi
grep -q "No supported assistant detected" "$WORK/out" && pass "no tools detected"

# 2. Antigravity only (command on PATH) -> installs only there
mkdir -p "$WORK/h1"
inst "$WORK/h1" "$WORK/fakebin:$WORK/sys" >"$WORK/out" 2>&1
grep -q "Detected: Google Antigravity$" "$WORK/out" || fail "should detect only Antigravity"
[ "$(find "$WORK/h1/.gemini/config/skills" -mindepth 1 -maxdepth 1 | wc -l | tr -d ' ')" = "$N_SKILLS" ] || fail "agy copy count"
[ ! -e "$WORK/h1/.codex" ] && [ ! -e "$WORK/h1/.claude" ] || fail "must not create other targets"
pass "auto-detect installs only into detected tool"

# 3. Codex config dir -> symlink mode, then prune a stale link
mkdir -p "$WORK/h2/.codex"
inst "$WORK/h2" "$WORK/sys" --symlink >/dev/null
[ -L "$WORK/h2/.codex/skills/presentation-design-suite" ] || fail "symlink not created"
ln -s "$ROOT/skills/removed-suite" "$WORK/h2/.codex/skills/removed-suite"
inst "$WORK/h2" "$WORK/sys" --symlink >"$WORK/out"
grep -q "pruned stale link: removed-suite" "$WORK/out" || fail "prune"
[ ! -L "$WORK/h2/.codex/skills/removed-suite" ] || fail "stale link still present"
pass "symlink + prune"

# 4. Copy mode includes binary assets
mkdir -p "$WORK/h3/.claude"
inst "$WORK/h3" "$WORK/sys" >/dev/null
[ -f "$WORK/h3/.claude/skills/presentation-design-suite/assets/fonts/Montserrat/Montserrat-Regular.ttf" ] || fail "fonts not copied"
pass "copy mode with assets"

# 5. Dry run changes nothing
mkdir -p "$WORK/h4/.claude"
inst "$WORK/h4" "$WORK/sys" --dry-run >"$WORK/out"
grep -q "\[dry-run\]" "$WORK/out" || fail "dry-run output"
[ ! -e "$WORK/h4/.claude/skills" ] || fail "dry-run created files"
pass "dry run"

# 6. Explicit target ignores detection; uninstall removes everything it installed
inst "$WORK/h0" "$WORK/sys" --gemini >/dev/null
[ -d "$WORK/h0/.gemini/skills/document-master-suite" ] || fail "explicit --gemini"
inst "$WORK/h0" "$WORK/sys" --gemini --uninstall >/dev/null
[ "$(find "$WORK/h0/.gemini/skills" -mindepth 1 | wc -l | tr -d ' ')" = "0" ] || fail "uninstall"
pass "explicit target + uninstall"

echo "all install.sh tests passed"
