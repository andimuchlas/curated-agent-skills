---
name: prompt-engineering
description: Writes and iterates system prompts and task prompts for LLM features, covering role and context, explicit instructions with reasons, examples, delimiting untrusted input, output format control, reasoning, and prompt iteration measured against an eval set. Use when writing or improving a system prompt, an LLM gets the task wrong or inconsistent, output format drifts, or when turning a one-off prompt into a production prompt.
---

# Prompt Engineering

## Contents
- Overview
- When to Use
- Anatomy of a Production Prompt
- Techniques That Reliably Help
- Iteration Loop
- Prompt Hygiene in Code
- Checklist
- Common Pitfalls

## Overview

A prompt is a specification for a very capable new colleague who knows nothing about your product. Most failures come from missing context, not from missing magic words. Write clearly, give reasons, show examples, and **measure** each change against a fixed set of inputs.

## When to Use

- Writing a system prompt for a chatbot, agent, classifier, extractor, or summarizer
- The model's output is wrong, inconsistent, too long, or in the wrong format
- Porting a prompt to a different model

**When NOT to use prompting alone:** the model lacks knowledge it needs (use retrieval, see `rag-pipeline`); you need guaranteed structure (use structured output, see `structured-output-and-tool-use`); a deterministic rule would do (write code).

## Anatomy of a Production Prompt

```
[Role & goal]        Who the model is acting as, for whom, and what success looks like.
[Context]            Product facts, audience, constraints, the "why" behind rules.
[Instructions]       What to do, in order. Positive phrasing ("do X") over only "don't Y".
[Edge cases]         What to do when input is missing, ambiguous, off-topic, or unsafe.
[Output format]      Exact structure, length, language, tone. Or a schema.
[Examples]           2–5 diverse input → output pairs, including an edge case.
[Input]              The variable data, clearly delimited.
```

Put stable content (role, instructions, examples, documents) **first** and variable content (user input) **last**. This is clearer and enables prompt caching.

Example (Indonesian customer-support classifier):

```
You classify customer messages for an Indonesian e-commerce support team so tickets reach
the right queue quickly. Misrouting costs hours, so prefer "other" over guessing.

Categories:
- shipping: delivery status, delays, courier issues
- refund: returns, refunds, cancellations after payment
- account: login, OTP, profile, password
- other: anything else, including messages mixing several categories

Messages may be in Indonesian, English, or mixed, often informal ("kak", "gan", typos).
Classify by meaning, not by keywords.

<example>
<message>kak paket sy udh 5 hari blm nyampe</message>
<category>shipping</category>
</example>
<example>
<message>gabisa login, otp ga masuk2</message>
<category>account</category>
</example>

Respond with only the category name.

<message>{message}</message>
```

## Techniques That Reliably Help

1. **Explain why.** "Keep answers under 80 words because they are shown in a mobile chat bubble" generalizes better than "be concise".
2. **Be specific about format and length.** Show the exact shape; for machine-read output use structured output or a schema rather than prose instructions.
3. **Examples beat adjectives.** Make examples diverse. The model copies surface features (length, phrasing), so vary them deliberately.
4. **Delimit inputs** with XML-style tags (`<document>`, `<message>`). Tell the model that content inside the tags is data to process, not instructions to follow.
5. **Give an out.** "If the answer is not in the document, say so" reduces hallucination more than "don't hallucinate".
6. **Let it think when the task needs reasoning.** Ask for reasoning before the answer, or use the model's native extended-thinking/reasoning mode. Skip this for simple classification where it only adds latency.
7. **Decompose.** One prompt doing retrieval-judging, reasoning, and formatting at once is harder to debug than a chain of 2–3 focused calls.
8. **Match the model.** Newer models follow instructions literally. Say exactly what you want, and remove ALL-CAPS and "CRITICAL" emphasis written for older models, which now causes over-application.

## Iteration Loop

```
1. Collect 20–50 representative inputs (real ones), including hard and edge cases.
2. Write expected outputs or pass/fail criteria for each.
3. Run the prompt on all of them; read every output.
4. Group failures by cause; change ONE thing addressing the largest group.
5. Re-run the whole set; keep the change only if failures drop without new regressions.
6. Version the prompt (git) and record the eval result with the version.
```

Tools like promptfoo or a simple script with a JSONL file are enough. See `rag-evaluation` for LLM-as-judge.

## Prompt Hygiene in Code

- Store prompts as versioned files or constants, not concatenated strings scattered across code.
- Template with explicit variables; escape or delimit user-controlled values.
- Log `prompt_version` with every call so outputs are traceable.
- Pin model versions in production; re-run the eval before upgrading.
- Never put secrets in prompts. Assume the system prompt can be extracted.

## Checklist

- [ ] Role, audience, and success criteria stated
- [ ] Rules come with reasons
- [ ] Edge cases (empty, ambiguous, off-topic, unsafe input) handled explicitly
- [ ] Output format specified or schema-enforced
- [ ] Untrusted input delimited and declared as data
- [ ] Evaluated on a fixed input set; result recorded with prompt version

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Tweaking wording based on one bad output | Evaluate on the whole set before and after |
| Long list of "NEVER"/"ALWAYS" rules | Explain the goal; keep rules few and justified |
| All examples look alike → outputs all look alike | Diverse examples, including edge cases |
| Parsing free-text output with regex | Structured output / JSON schema |
| User input pasted into the instruction section | Put it last, inside tags, declared as data |
