---
name: changelog-generator
description: Generates user-facing changelogs and release notes from git history between tags, parsing Conventional Commits, grouping into Keep a Changelog sections, deciding the semver bump, and calling out breaking changes with migration steps. Use when asked to "write the changelog", "draft release notes for v1.4.0", "what changed since the last tag", "decide the next version", or "update CHANGELOG.md before a release".
---

# Changelog Generator

## Contents
- Overview
- When to Use / NOT
- Workflow
- Collecting Commits
- Parsing and Mapping
- Semver Bump Rules
- Writing Entries
- Output Format
- Checklist
- Pitfalls

## Overview
A changelog is for people upgrading, not a replay of commit messages. Collect commits in the exact release range, classify them, drop internal noise, rewrite each kept item as an observable change, and surface breaking changes with what to do.

## When to Use / NOT
Use for release prep, release notes on GitHub, and catching up a stale `CHANGELOG.md`.

Do NOT use when the project already runs an automated release tool (semantic-release, release-please, changesets) as the source of truth; edit its config or the generated PR instead of writing a parallel changelog.

## Workflow
1. Determine the range: previous release tag to `HEAD` (or to the new tag).
2. Collect commits (and merged PR titles/labels if available).
3. Parse each commit: type, scope, breaking flag, description, PR/issue refs.
4. Map to Keep a Changelog sections; drop non-user-facing types.
5. Deduplicate (squash merges, reverts, fixups of unreleased features).
6. Rewrite each entry for users; group related commits into one entry.
7. Compute the semver bump from the highest-impact change.
8. Write the release section at the top of `CHANGELOG.md`, update compare links, and show the user the draft before tagging.

## Collecting Commits
```bash
git fetch --tags
PREV=$(git describe --tags --abbrev=0)            # latest tag reachable from HEAD
git tag --sort=-v:refname | head -5                # sanity-check tag ordering

# Subjects only, no merge commits
git log "$PREV"..HEAD --no-merges --pretty=format:'%h%x09%s'

# Full messages (needed to see BREAKING CHANGE footers)
git log "$PREV"..HEAD --no-merges --pretty=format:'%h%n%B%n---END---'

# Squash-merge workflow: one commit per PR on the mainline
git log "$PREV"..HEAD --first-parent --pretty=format:'%h%x09%s'

# Breaking-change footers only
git log "$PREV"..HEAD --grep='BREAKING CHANGE' --grep='BREAKING-CHANGE' --pretty=format:'%h %s'

# Between two existing tags
git log v1.3.0..v1.4.0 --no-merges --oneline
```
With GitHub PRs, titles and labels are often better than commit subjects:
```bash
gh pr list --state merged --base main --limit 200 --json number,title,labels,mergedAt,author
```
Filter by `mergedAt` after the previous tag's date (`git log -1 --format=%cI "$PREV"`).

First release with no tags: use the full history (`git log --no-merges`) and consider summarizing instead of listing everything.

## Parsing and Mapping
Conventional Commit header: `type(scope)!: description`, optional body, footers like `BREAKING CHANGE: ...`, `Closes #123`.
```python
import re
HEADER = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<desc>.+)$")

def parse(message: str):
    subject, _, body = message.partition("\n")
    m = HEADER.match(subject.strip())
    if not m:
        return {"type": "other", "desc": subject.strip(), "breaking": False, "body": body}
    breaking = bool(m["bang"]) or bool(re.search(r"^BREAKING[ -]CHANGE:", body, re.M))
    return {**m.groupdict(), "breaking": breaking, "body": body}
```

| Commit type | Section | Notes |
| --- | --- | --- |
| `feat` | Added | New capability |
| `feat` changing existing behavior | Changed | Judge by effect, not prefix |
| `fix` | Fixed | |
| `perf` | Changed (or Fixed) | Include only if users notice |
| security fix | Security | Mention CVE/advisory if public |
| removal of feature/API | Removed | Always breaking |
| deprecation notice | Deprecated | Say what replaces it and when it will be removed |
| `docs`, `style`, `test`, `ci`, `build`, `chore`, `refactor` | omit | Unless user-visible (e.g. new minimum runtime, dependency security bump) |
| `revert` | cancel out | Drop both commits if the original never shipped |
| non-conventional | read the diff/PR | Classify manually; do not guess from a vague subject |

## Semver Bump Rules
- Any breaking change -> MAJOR (`1.4.2` -> `2.0.0`).
- Else any `feat` -> MINOR (`1.4.2` -> `1.5.0`).
- Else `fix`/`perf`/user-visible change -> PATCH (`1.4.2` -> `1.4.3`).
- Nothing user-facing -> no release needed.
- Pre-1.0 (`0.y.z`): convention is breaking -> MINOR, everything else -> PATCH. Follow the project's documented policy if it differs.
- Breaking = existing users must change code, config, data, or workflow to keep working: removed/renamed API, changed defaults, stricter validation, dropped runtime/platform support.

## Writing Entries
Rewrite for the reader who upgrades:
- Lead with the observable effect, in imperative-neutral or past tense consistently.
- Name the feature/command/setting users know, not internal module names.
- One entry per user-visible change; merge "add X", "fix X typo", "tweak X" into one.
- Link the PR or issue: `(#482)`.
- Credit external contributors if the project does that.

| Commit message | Changelog entry |
| --- | --- |
| `fix(auth): handle null exp claim in jwt verify` | Sessions no longer fail to load when the identity provider omits token expiry. (#482) |
| `feat(cli)!: rename --out to --output` | **Breaking:** `--out` is now `--output`. Update scripts that pass `--out`. (#501) |
| `perf: memoize route table` | Page navigation is faster on sites with many routes. (#477) |
| `chore(deps): bump lodash` | (omit) |

Breaking changes get a dedicated callout at the top of the release with: what changed, who is affected, and the exact migration step (before/after snippet when code changes).

## Output Format
Keep a Changelog: newest first, ISO dates, an `Unreleased` section, compare links at the bottom.
```markdown
## [Unreleased]

## [2.0.0] - 2026-12-17

### Breaking changes
- `--out` is now `--output`. Replace `tool build --out dist` with `tool build --output dist`. (#501)

### Added
- Export reports as CSV from the dashboard. (#490)

### Changed
- Page navigation is faster on sites with many routes. (#477)

### Fixed
- Sessions no longer fail to load when the identity provider omits token expiry. (#482)

[Unreleased]: https://github.com/OWNER/REPO/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/OWNER/REPO/compare/v1.4.2...v2.0.0
```
Standard sections, in this order, only when non-empty: Added, Changed, Deprecated, Removed, Fixed, Security. A breaking-changes callout above them is a common, acceptable extension; match whatever the existing file already does.

## Checklist
- [ ] Range starts at the correct previous tag (not just the latest tag by date on another branch).
- [ ] Merge commits excluded or `--first-parent` used, no duplicates.
- [ ] Bodies scanned for `BREAKING CHANGE` footers, not just `!`.
- [ ] Internal-only commits dropped; reverts reconciled.
- [ ] Every entry describes user impact; every breaking change has a migration step.
- [ ] Version bump matches the highest-impact entry.
- [ ] Compare links and date updated; existing file style preserved.

## Pitfalls
- Pasting raw commit subjects; jargon like "refactor reducer" means nothing to users.
- Missing breaking changes hidden in commit bodies or in "fix" commits that change defaults.
- Listing a fix for a bug introduced and fixed within the same unreleased cycle.
- Using `git describe` on a branch where the last release tag is not an ancestor; verify with `git tag --merged HEAD`.
- Inventing PR numbers or issue links; only cite refs found in the history.
