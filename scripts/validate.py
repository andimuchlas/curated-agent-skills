#!/usr/bin/env python3
"""Validate the skills/ tree. Stdlib only, so it runs in CI without installs.

Checks:
  - every top-level skill has SKILL.md with frontmatter `name` (== folder name) and `description`
  - descriptions are <= 1024 chars and say when to use the skill ("Use when" / "Use before")
  - master SKILL.md stays under MAX_MASTER_LINES (progressive disclosure)
  - every catalog subpath in a master SKILL.md exists, and every reference topic is listed
  - nested reference SKILL.md files have frontmatter and are not stubs
  - relative markdown links resolve; no file:// or absolute home-directory paths
  - long markdown files have a Contents section
  - no file exceeds MAX_FILE_BYTES; no dangling demo/ links
"""
import os
import re
import sys

MAX_FILE_BYTES = int(1.5 * 1024 * 1024)
MAX_DESC_CHARS = 1024
MAX_MASTER_LINES = 500
STUB_BYTES = 1200
TOC_MIN_LINES = 300

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")

FENCE_RE = re.compile(r"^\s*(```|~~~).*?^\s*\1", re.S | re.M)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
ABS_PATH_RE = re.compile(r"file://|/home/[a-z_][\w-]*/|/Users/[\w.-]+/|[A-Z]:\\\\Users\\\\")
TOC_RE = re.compile(r"^#+\s*(table of )?contents\b|^- \[.*\]\(#", re.I | re.M)


def frontmatter(text):
    """Return a dict of top-level keys from YAML frontmatter (handles `>-` folded scalars)."""
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    fields, key = {}, None
    for line in parts[1].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            fields[key] = "" if val in (">-", ">", "|", "|-") else val.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def strip_code(text):
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def rel(path):
    return os.path.relpath(path, ROOT)


def check_master(skill, path, errors):
    text = open(path, encoding="utf-8").read()
    fm = frontmatter(text)
    if fm is None:
        errors.append(f"{rel(path)}: missing or unclosed YAML frontmatter")
        return
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != skill:
        errors.append(f"{rel(path)}: name '{name}' must equal folder name '{skill}'")
    if not desc:
        errors.append(f"{rel(path)}: missing description")
    elif len(desc) > MAX_DESC_CHARS:
        errors.append(f"{rel(path)}: description is {len(desc)} chars (max {MAX_DESC_CHARS})")
    elif not re.search(r"\bUse (when|before)\b", desc):
        errors.append(f"{rel(path)}: description should say when to use it ('Use when ...')")
    if text.count("\n") > MAX_MASTER_LINES:
        errors.append(f"{rel(path)}: master SKILL.md over {MAX_MASTER_LINES} lines; move detail to references/")

    # Catalog subpaths must exist; every topic folder must be listed.
    refs = os.path.join(SKILLS, skill, "references")
    if not os.path.isdir(refs):
        return
    listed = set(re.findall(r"`([a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-_]*)`", text))
    for sub in sorted(listed):
        if not os.path.isdir(os.path.join(refs, sub)):
            errors.append(f"{rel(path)}: catalog lists missing path references/{sub}")
    for cat in sorted(os.listdir(refs)):
        cat_dir = os.path.join(refs, cat)
        if not os.path.isdir(cat_dir):
            continue
        for topic in sorted(os.listdir(cat_dir)):
            if os.path.isdir(os.path.join(cat_dir, topic)) and f"{cat}/{topic}" not in listed:
                errors.append(f"{rel(path)}: references/{cat}/{topic} is not listed in the catalog")


def check_reference_skill(path, errors):
    text = open(path, encoding="utf-8").read()
    fm = frontmatter(text)
    if fm is None or not fm.get("name") or not fm.get("description"):
        errors.append(f"{rel(path)}: reference SKILL.md needs frontmatter with name and description")
    siblings = [f for f in os.listdir(os.path.dirname(path)) if f != "SKILL.md"]
    if len(text.encode("utf-8")) < STUB_BYTES and not siblings:
        errors.append(f"{rel(path)}: stub ({len(text)} bytes, no supporting files); fill it in or delete it")


def check_markdown(path, errors):
    text = open(path, encoding="utf-8", errors="ignore").read()
    prose = strip_code(text)
    if "demo/index.html" in text or "demo/build.mjs" in text:
        errors.append(f"{rel(path)}: dangling demo link")
    if ABS_PATH_RE.search(prose):
        errors.append(f"{rel(path)}: contains a file:// or absolute home-directory path")
    for target in LINK_RE.findall(prose):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            continue  # URL scheme (http:, mailto:, tg:) or in-page anchor
        target = target.split("#", 1)[0]
        if target and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), target))):
            errors.append(f"{rel(path)}: broken relative link -> {target}")
    if text.count("\n") > TOC_MIN_LINES and not TOC_RE.search(text):
        errors.append(f"{rel(path)}: over {TOC_MIN_LINES} lines without a '## Contents' section")


def main():
    if not os.path.isdir(SKILLS):
        print(f"Error: skills directory not found at {SKILLS}")
        return 1
    errors, skill_count, file_count = [], 0, 0

    for skill in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, skill)
        if not os.path.isdir(skill_dir):
            continue
        skill_count += 1
        master = os.path.join(skill_dir, "SKILL.md")
        if os.path.exists(master):
            check_master(skill, master, errors)
        else:
            errors.append(f"skills/{skill}: missing SKILL.md")

        for root, _, files in os.walk(skill_dir):
            for name in files:
                file_count += 1
                fp = os.path.join(root, name)
                size = os.path.getsize(fp)
                if size > MAX_FILE_BYTES:
                    errors.append(f"{rel(fp)}: {size / 1048576:.2f} MB exceeds 1.5 MB limit")
                if name.endswith(".md"):
                    check_markdown(fp, errors)
                    if name == "SKILL.md" and fp != master:
                        check_reference_skill(fp, errors)

    print(f"Checked {skill_count} skills ({file_count} files).")
    if errors:
        print(f"FAILED: {len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("SUCCESS: all skills passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
