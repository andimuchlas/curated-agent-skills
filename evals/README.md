# Skill Trigger Evals

`run_triggers.py` sends each prompt in `triggers.json` to Claude Code (`claude -p`, empty working directory, file and shell tools disabled) and records the first skill it loads. It measures two things:

- **Precision:** when a skill loads, is it the right one? A wrong skill means two descriptions overlap.
- **Recall:** does a skill load at all? A miss means the model answered from its own knowledge.

```bash
./install.sh --claude --symlink        # the eval reads the installed skills
python evals/run_triggers.py --jobs 5  # ~$3.50 per full run with Sonnet
python evals/run_triggers.py --only android --repeat 3
```

Triggering is not deterministic: the same prompt can load a skill in one run and not in the next. Compare changes with `--repeat 3` or more, not with a single run.

## Baseline (2026-12-17, Sonnet, 40 cases, one run each)

| Run | Right skill | Wrong skill | No skill |
| :--- | ---: | ---: | ---: |
| 1 (short prompts) | 22 | 0 | 18 (3 correct "none") |
| 2 (prompts with full context) | 24 | 0 | 16 (3 correct "none") |

- No prompt loaded a wrong skill in 80 runs, including the 7 cases built to sit between two suites (PPTX vs HTML slides, journal research vs web research, Compose vs web UI, n8n vs Telegram bot, prompt injection vs RAG, game vs 3D scene). The descriptions separate the suites.
- Every miss was "no skill loaded", and the set of misses changed between runs. Skills load most reliably for tasks that produce an artifact (a deck, a report, a citation check) and least for questions the model can answer from memory (a slow SQL query, a Compose recomposition fix).
- Short prompts without the material ("write a spec for this feature") make the model ask for the missing input before loading anything; the cases now include that material.

## Improving recall

Change one description, then rerun only the affected cases with `--repeat 3` and compare the hit rate. Descriptions that name concrete triggers (error messages, file types, tool names) and say what the skill adds beyond general knowledge (a script, a checklist, a verified version note) tend to load more often.
