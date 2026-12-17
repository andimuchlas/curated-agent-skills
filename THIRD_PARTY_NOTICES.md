# Third-Party Notices

Provenance audit of 2026-12-17. Not legal advice. The full upstream license texts are in [licenses/](licenses/).

Method: every `SKILL.md` under `skills/*/references/` was matched by folder name against candidate upstream repositories. Each match was then confirmed by a line-by-line comparison with the upstream file, covering both `SKILL.md` and the companion files (references, scripts, assets, `agents/openai.yaml`). Licenses were read from each upstream `LICENSE` file. "Similarity" is the share of non-blank local lines that also appear upstream.

## 1. Components with an identified upstream

| Component (path in this repo) | Upstream source | License | Confidence | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 89 folders, listed in 1a below | https://github.com/MengTo/Skills (`agent-skills/...`) | MIT, "Copyright (c) 2026 Meng To" | confirmed | 87 are verbatim or lightly edited (ratio 0.89 to 1.00), including companion files: `agents/openai.yaml`, `REFERENCES.md`, `ARTICLE.md`, `scroll-conductor.js`, `ocean.mjs`, cursor-trail React assets, `validate_asset_manifest.py` and manifest templates. `marquee-loop` and `number-details` were imported verbatim, then rewritten in commit 0d82b37, so little upstream text remains. License text: [licenses/MengTo-Skills.LICENSE.txt](licenses/MengTo-Skills.LICENSE.txt). |
| `skills/n8n-expert/references/**` (all 15 folders: n8n-agents, n8n-binary-and-data, n8n-code-javascript, n8n-code-python, n8n-code-tool, n8n-error-handling, n8n-expression-syntax, n8n-node-configuration, n8n-subworkflows, n8n-validation-expert, n8n-workflow-patterns, n8n-mcp-tools-expert, n8n-multi-instance, n8n-self-hosting, using-n8n-mcp-skills) | https://github.com/czlonkowski/n8n-skills (`skills/...`) | MIT, "Copyright (c) 2025 Romuald Członkowski" | confirmed | Mostly verbatim (0.82 to 1.00). Adapted: n8n-multi-instance (0.33), n8n-self-hosting and its `assets/` (0.42 to 0.95), using-n8n-mcp-skills (0.74). The upstream READMEs ("Conceived by Romuald Członkowski") are kept. The upstream NOTICES lists Apache-2.0 files adapted from n8n-io/skills, but those are hook scripts, which were not imported here. License text: [licenses/czlonkowski-n8n-skills.LICENSE.txt](licenses/czlonkowski-n8n-skills.LICENSE.txt). |
| `skills/software-engineering-suite/references/`: api-and-interface-design, deprecation-and-migration, documentation-and-adrs, spec-driven-development, constraint-driven-development, incremental-implementation, source-driven-development, test-driven-development, context-engineering, idea-refine, interview-me, planning-and-task-breakdown, using-agent-skills, ci-cd-and-automation, code-review-and-quality, observability-and-instrumentation, performance-optimization, shipping-and-launch; `skills/security-guard-suite/references/audits-and-hardening/security-and-hardening` | https://github.com/addyosmani/agent-skills (`skills/...`) | MIT, "Copyright (c) 2025 Addy Osmani" | confirmed | 19 folders. Mostly verbatim (0.88 to 0.99). Adapted or expanded: security-and-hardening (97 of 428 lines shared), performance-optimization (0.59), `constraint-driven-development/references/floor-guard.md` (0.37). The idea-refine companion files and script are verbatim. License text: [licenses/addyosmani-agent-skills.LICENSE.txt](licenses/addyosmani-agent-skills.LICENSE.txt). |
| `skills/flutter-dart-toolkit/references/`: flutter-add-widget-preview, flutter-apply-architecture-best-practices, flutter-build-responsive-layout, flutter-fix-layout-issues, flutter-setup-declarative-routing, flutter-setup-localization, flutter-add-integration-test, flutter-add-widget-test | https://github.com/flutter/skills (`skills/...`) | BSD-3-Clause, "Copyright 2026 The Flutter Authors" | confirmed | 8 folders. Verbatim (0.95 to 1.00), except flutter-add-widget-preview (0.66). License text: [licenses/flutter-skills.LICENSE.txt](licenses/flutter-skills.LICENSE.txt). |
| `skills/flutter-dart-toolkit/references/`: dart-add-unit-test, dart-collect-coverage, dart-fix-runtime-errors, dart-generate-test-mocks, dart-build-cli-app, dart-resolve-package-conflicts, dart-run-static-analysis, dart-setup-ffi-assets, dart-use-ffigen, dart-write-documentation | https://github.com/dart-lang/skills (`skills/...`), auto-synced into flutter/skills | BSD-3-Clause, "Copyright 2012, the Dart project authors" | confirmed | 10 folders, verbatim. dart-build-cli-app matches the upstream version before 2026-09 (commit 19228e8) at 1.00. License text: [licenses/dart-lang-skills.LICENSE.txt](licenses/dart-lang-skills.LICENSE.txt). |
| `skills/security-guard-suite/references/audits-and-hardening/security-audit` (all 20 files) | https://github.com/cloudflare/security-audit-skill (`skills/security-audit/`) | MIT, "Copyright (c) 2025-2026 Cloudflare, Inc." | confirmed | Adapted and trimmed: `report-schema.json` is verbatim, and the `.cjs` validators and tests are 0.66 to 0.87. License text: [licenses/cloudflare-security-audit-skill.LICENSE.txt](licenses/cloudflare-security-audit-skill.LICENSE.txt). |
| `skills/automation-and-integrations/references/tools-and-mcp/telegram-bot-builder` (SKILL.md plus 3 reference files) | https://github.com/davila7/claude-code-templates (`cli-tool/components/skills/development/telegram-bot-builder/`) | MIT, "Copyright (c) 2025 Daniel (San) Ávila" | confirmed | Ratio 0.96 to 0.99. Added upstream by davila7 in PR #359. License text: [licenses/davila7-claude-code-templates.LICENSE.txt](licenses/davila7-claude-code-templates.LICENSE.txt). |
| `skills/automation-and-integrations/references/prompts-and-research/mobile-app-ui-design` (SKILL.md, README.md, INDEX.md, `references/industry-conventions.md`) | https://github.com/ceorkm/mobile-app-ui-design | Stated as MIT in the README only. The upstream has no LICENSE file and no copyright line. | confirmed (source); license unclear | Ratio 0.97 to 1.00. **ACTION NEEDED** (see section 4). |
| `skills/presentation-design-suite/assets/fonts/` (Montserrat, OpenSans, LeagueSpartan) | https://github.com/google/fonts (`ofl/montserrat`, `ofl/opensans`, `ofl/leaguespartan`) | SIL OFL 1.1: Montserrat © 2024 The Montserrat.Git Project Authors, Open Sans © 2020 The Open Sans Project Authors, League Spartan © 2020 The League Spartan Project Authors | confirmed | Static instances made from the variable fonts. An `OFL.txt` is included for each family. None of the three OFL.txt files declares a Reserved Font Name, so the modified instances may keep their names. Compliant. |

### 1a. Folders derived from MengTo/Skills

- `skills/cinematic-scroll-and-motion/references/`
  - `motion-engines/`: animation-on-scroll, animation-systems, cinematic-gsap-lenis-motion-system, gsap, gsap-scrolltrigger-storytelling
  - `scroll-storytelling/`: build-threejs-scroll-worlds, cinematic-scroll-storytelling, scroll-progress-timeline, scroll-scrubbed-visual-sequence, scroll-world-storytelling
  - `visual-reveals-and-perf/`: build-interactive-particle-trail, build-wireframe-scan-reveal, optimize-web-animations
- `skills/creative-ui-effects/references/`: all 31 folders
  - `backgrounds-and-atmospheres/*` (6)
  - `blurs-and-shadows/*` (4)
  - `borders-and-frames/*` (6)
  - `cursor-and-mouse/*` (4)
  - `reveals-and-motion/*` (6)
  - `widgets-and-particles/*` (5)
- `skills/design-and-ui-systems/references/`
  - `anti-slop-and-craft/`: audit-ai-design-slop, build-awwwards-quality-sites, design-first-ui-prompting, no-ai-design-slop
  - `styling-and-tokens/`: tailwindcss, unsplash-asset-images
  - `surfaces-and-pages/`: all 5 folders
- `skills/game-development-suite/references/`: all 19 folders
- `skills/threejs-world-builder/references/`: all 14 folders
- `skills/software-engineering-suite/references/ideation-and-coordination/iterate-until-verified`

### 1b. Linked from imported content, not copied here

These URLs appear in `REFERENCES.md` and `SKILL.md` files that came from MengTo/Skills. The code or text they point to was not copied here: comparisons with the Jakubantalik package sources share at most 16 lines, mostly boilerplate.

| Linked project | License (from upstream) | Note |
| :--- | :--- | :--- |
| https://github.com/Jakubantalik/metal-fx, https://github.com/Jakubantalik/thinking-orbs, https://github.com/Jakubantalik/border-beam | MIT, © 2026 Jakub Antalik | The skills document how to use these npm packages. |
| https://github.com/MengTo/seijaku | No license file (all rights reserved) | Linked at specific lines by the threejs-world-builder skills and 3d-falling-leaves. Same author as MengTo/Skills. No seijaku files are present here. |
| https://github.com/oso95/scroll-world | MIT, © 2026 cyw | Cited as a structural reference in build-threejs-scroll-worlds. |
| https://github.com/darkroomengineering/lenis | MIT, © 2024 darkroom.engineering | Docs link only. No Lenis code is in this repo. |
| https://github.com/coreyhaines31/marketingskills, https://github.com/Leonxlnx/taste-skill, https://github.com/petergyang/no-ai-slop | MIT | Reading links only. |
| `shaders` npm package (shaders.com) | not checked | shaders-cursor-ripples tells readers to check its license before commercial use. No code from it is vendored here. |

## 2. Paths with no identifiable third-party source

None of these share meaningful text with any upstream checked. They are likely original to this repo, or their origin is unknown.

- **Added after the initial import (commits 0d82b37, a3f3db5)**, likely original:
  - `skills/ai-engineering-suite/**` (11)
  - `skills/android-development-suite/**` (9)
  - `skills/document-master-suite/**` (8), including its scripts and LaTeX template
  - `skills/presentation-design-suite/references/**` (6), including `build_deck.py`, `qa_deck.py` and themes
  - `skills/engineering-principles/`
- **Short stubs of unknown origin in the initial import (f49c5f4), fully rewritten in 0d82b37:**
  - automation-and-integrations: changelog-generator, deep-research, google-workspace-suite, vercel-deployments
  - data-and-visualization-suite: agent-sql-pro, csv-data-summarizer, postgres-connector, d3js-visualization, excalidraw-diagram-generator, frontend-slides, web-artifacts-builder
  - security-guard-suite: agentic-security-audit, shannon-pentester
  - software-engineering-suite: systematic-debugging
- **Present since f49c5f4. A GitHub code search for distinctive sentences found them only in this repo:**
  - automation-and-integrations: blender-automation, browser-automation-playwright
  - software-engineering-suite: architectural-review
- **The folder name matches a well-known upstream skill, but the content is not derived from it** (similarity 0.03 to 0.10):
  - canvas-design, brand-guidelines, theme-factory, mcp-builder, web-artifacts-builder: anthropics/skills, Apache-2.0 per skill
  - ui-ux-pro-max: nextlevelbuilder/ui-ux-pro-max-skill, MIT
  - frontend-slides: zarazhangrui/frontend-slides, MIT
  - systematic-debugging, subagent-driven-development: obra/superpowers, MIT
  - shannon-pentester: the name suggests KeygraphHQ/shannon (AGPL-3.0), but at most 3 of 125 lines match its prompts or docs
- **Suite-level `skills/*/SKILL.md` catalogs, `CHEATSHEET.md`, `scripts/`, the installers:** likely original.

## 3. Obligations

- **MIT** (MengTo/Skills, czlonkowski/n8n-skills, addyosmani/agent-skills, cloudflare/security-audit-skill, davila7/claude-code-templates): keep the upstream copyright notice and the full MIT permission text with every copy or substantial portion.
- **BSD-3-Clause** (flutter/skills, dart-lang/skills):
  - Keep the copyright notice, the three conditions and the disclaimer.
  - Do not use the names of the Flutter or Dart authors or contributors to endorse this repo.
  - These files are not MIT. The root `LICENSE` must not imply they are.
- **SIL OFL 1.1** (fonts): keep `OFL.txt` with the fonts, and do not sell the fonts by themselves. Already satisfied.
- **Apache-2.0**: no Apache-licensed content was found in the current tree.
- **No GPL, AGPL or CC BY-NC content** was found in the current tree.

## 4. Status of Open Items

1. **Upstream license texts:** resolved. Each upstream's LICENSE file, fetched from GitHub on 2026-12-17, is in `licenses/`. The BSD-3-Clause material from flutter/skills and dart-lang/skills stays under BSD-3-Clause; the root MIT license covers only this repository's own work.
2. **Root `LICENSE` appendix:** resolved. It now points to this file instead of listing upstreams from memory.
3. **mobile-app-ui-design (ceorkm):** open. The upstream README says "MIT License - feel free to use this skill in your projects", but the repository has no LICENSE file and names no copyright holder. Kept on the strength of that README grant until the author adds a license or the folder is removed.
4. **Assets in git history:** documented, history not rewritten. Commit f49c5f4 contains demo assets that commit afe099a removed: three.js builds (MIT, https://github.com/mrdoob/three.js/blob/dev/LICENSE), the Lexend font (SIL OFL 1.1, Reserved Font Name "RevReading Lexend", https://github.com/googlefonts/lexend), and about 180 images whose sources were not traced. They are not in the current tree.
5. **Name `shannon-pentester`:** no text from KeygraphHQ/shannon (AGPL-3.0) is present; the similarity is the name only.
