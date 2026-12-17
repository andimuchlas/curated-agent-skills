# curated-skills

> 16 agent skills (201 topics) in the open SKILL.md format, for Claude Code, Google Antigravity, Gemini CLI, and OpenAI Codex.

---

## Why Suites?

An agent keeps every installed skill's name and description in its context for the whole session. Installing 201 small skills separately puts 201 descriptions there. Here they are grouped into 16 suites: only the suite descriptions are always loaded, and a suite's catalog points the agent to the one topic file it needs.

Measured with `python scripts/token_report.py` (estimate: characters / 4):

| What is loaded | When | Tokens |
| :--- | :--- | ---: |
| Skill index (16 suite descriptions) | every session | ~2,200 |
| Same topics installed as 201 separate skills | every session | ~20,800 |
| Index + one suite catalog + one median topic | a typical task | ~4,750 |
| Every .md file in the repo | never at once | ~750,000 |

The index is about 89% smaller than the flat layout. The cost is one extra read (the suite catalog) when a topic is needed.

---

## The 16 Suites

| # | Suite | Topics | Primary Use Cases |
| :-: | :--- | :---: | :--- |
| 1 | game-development-suite | 19 | Three.js browser games: ARPG loop, combat hitboxes, enemy AI, rigging, procedural levels, map editor, particle VFX, and mobile touch. |
| 2 | software-engineering-suite | 22 | Senior engineering workflow: spec-first planning, TDD (Red-Green-Refactor), 5-step systematic debugging, architecture reviews, CI/CD, and constraints. |
| 3 | design-and-ui-systems | 15 | Modern UI craft: anti-AI slop quality gates, Awwwards aesthetics, Tailwind component recipes, theme tokens, glassmorphism, landing pages, and iOS/Android mobile app UI/UX. |
| 4 | creative-ui-effects | 31 | Micro-interactions & shaders: liquid metal borders, dither backgrounds, cursor ripples, gooey blobs, progressive blurs, and kinetic text reveals. |
| 5 | cinematic-scroll-and-motion | 13 | Smooth web motion: Lenis smooth scroll, GSAP timelines, ScrollTrigger scrollytelling, interactive particle trails, and 60fps jank optimization. |
| 6 | threejs-world-builder | 14 | 3D outdoor scenes: Gerstner ocean water, procedural heightfield terrain, weather/seasons, sun light shafts, and Retina rendering. |
| 7 | flutter-dart-toolkit | 18 | Flutter and Dart: layered architecture, responsive layouts, WidgetTester/Mockito testing, runtime debugging, and FFI C/C++ bindings. |
| 8 | n8n-expert | 15 | n8n: advanced workflow patterns, custom JS/Python nodes, AI agent memory/tools, and multi-instance MCP orchestration. |
| 9 | security-guard-suite | 4 | Security: codebase audits, input hardening, LLM prompt injection defenses, tool poisoning protection, and web penetration testing. |
| 10 | data-and-visualization-suite | 8 | Data & graphics: SQL query translation, PostgreSQL indexing/plans, CSV statistics, D3.js SVG charts, Canvas posters, and Excalidraw schemas. |
| 11 | automation-and-integrations | 8 | External toolchain: Blender 3D MCP automation, Playwright browser automation, MCP server building, Telegram bots, Vercel deployments, Google Workspace, research, and changelogs. |
| 12 | ai-engineering-suite | 11 | RAG pipelines (ingestion, chunking, embeddings, pgvector/Qdrant/Cloudflare Vectorize, hybrid retrieval, reranking, evaluation), LLM apps (prompting, structured output, agents, production), and ML (workflow, training, LoRA fine-tuning, MLOps). |
| 13 | engineering-principles | 1 | Core engineering principles and pre-coding checklist (KISS, complexity budget, failure modes, delete before adding). Applies across all other skills. |
| 14 | document-master-suite | 8 | Research and documents without AI slop: verified sources (DOI/retraction/quartile checks script), formula verification, Q1 journal manuscripts with LaTeX, executive and detailed reports, monochrome DOCX/PDF production via Pandoc. |
| 15 | android-development-suite | 9 | Native Android with Kotlin and Jetpack Compose: Compose UI patterns, Material 3, adaptive and accessible UX, performance, app architecture, Hilt DI, OOP/abstraction/singletons, coroutines and data, testing. |
| 16 | presentation-design-suite | 6 | Creative but tidy PPTX decks: storyline with daftar isi and section dividers, one-accent visual system, slide patterns, readable charts/tables, YAML-to-PPTX builder with 3 themes, and a QA linter that renders a contact sheet. |

> `document-master-suite` was rebuilt from stubs into a research and report-writing suite. Slide decks are covered by `presentation-design-suite`.

---

## Validation and Tests

CI (`.github/workflows/validate.yml`) runs on every push:

| Check | Command |
| :--- | :--- |
| Structure: frontmatter, name matches folder, "Use when" in descriptions, catalog paths, stubs, broken links, absolute local paths, Contents in long files, file size | `python scripts/validate.py` |
| Bundled scripts: deck builder (3 themes, strict), deck QA linter, reference verifier (network mocked), formula checker, report templates through Pandoc, DOCX restyler | `pytest tests` |
| Installers: detection, copy, symlink, stale-link pruning, dry run, uninstall | `bash tests/test_install.sh`, `pwsh tests/test_install.ps1` (Windows runner) |
| LaTeX manuscript template compiles | TeX Live in CI |
| Token footprint | `python scripts/token_report.py` |

Skill triggering is measured separately, because it calls a model and costs API usage: `python evals/run_triggers.py` sends the prompts in `evals/triggers.json` to Claude Code and records which skill it loads first. Baseline: 0 wrong-skill loads in 80 runs; a skill loaded in 55–60% of the cases that should load one (details in [evals/README.md](evals/README.md)).

---

## Installation

Skills use the open SKILL.md format (a folder with `SKILL.md` and YAML frontmatter).

### Linux and macOS

```bash
git clone https://github.com/andimuchlas/curated-agent-skills.git
cd curated-agent-skills
./install.sh              # installs into every assistant detected on this machine
```

With no target, the installer checks which assistants exist (their command on `PATH` or their config folder) and installs only there. A machine with Antigravity but no Codex gets the skills in `~/.gemini/config/skills` only.

| Flag | Effect |
| :--- | :--- |
| `--claude`, `--agy`, `--gemini`, `--codex` | install into these targets only, detected or not |
| `--all` | all four targets |
| `--symlink`, `-s` | link to the clone instead of copying, so `git pull` updates the skills |
| `--dry-run`, `-n` | print what would happen, change nothing |
| `--uninstall`, `-u` | remove these skills from the targets |

Re-running with `--symlink` also removes links to skills that were deleted from the repo.

### Windows (PowerShell)

```powershell
.\install.ps1                  # detected assistants only
.\install.ps1 -Claude -Symlink # one target, linked
.\install.ps1 -All -DryRun
.\install.ps1 -Uninstall
```

`-Symlink` needs Developer Mode or an elevated shell; without it the installer copies instead and says so.

### Target folders

| Assistant | Detected by | User skills folder |
| :--- | :--- | :--- |
| Claude Code | `claude` command or `~/.claude` | `~/.claude/skills/` |
| Google Antigravity | `agy`/`antigravity` command or `~/.gemini/config` | `~/.gemini/config/skills/` |
| Gemini CLI | `gemini` command | `~/.gemini/skills/` |
| OpenAI Codex | `codex` command or `~/.codex` | `~/.codex/skills/` |

Folder locations follow each tool's documentation as of December 2026 and change between releases; if a tool does not list the skills, check its docs for the current user skills path. Manual install is a copy: `cp -r skills/* <folder>/`.

### Fonts for presentation decks

`presentation-design-suite` themes use Montserrat, Open Sans, and League Spartan, bundled under `skills/presentation-design-suite/assets/fonts/` with an installer (`bash install_fonts.sh`).

---

## Prompt Cheatsheet

For ready-to-use prompt examples, trigger phrases, and practical recipes for each of the 16 suites, see [CHEATSHEET.md](CHEATSHEET.md).

---

## License

Repository content: [MIT](LICENSE). Bundled fonts and third-party material keep their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
