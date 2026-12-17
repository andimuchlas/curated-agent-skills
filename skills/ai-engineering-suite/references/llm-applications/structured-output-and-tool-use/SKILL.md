---
name: structured-output-and-tool-use
description: Gets reliable machine-readable output from LLMs and builds tool-using agents, covering JSON schema / structured outputs, Pydantic or Zod validation with repair retries, tool definition design, agent loop with stop conditions and step budgets, error results, parallel tools, and human approval for side effects. Use when extracting JSON from an LLM, output fails to parse, defining tools/function calling, building an AI agent loop, or an agent loops forever or calls the wrong tool.
---

# Structured Output and Tool Use

## Contents
- Overview
- Structured Output
- Validate and Repair
- Designing Tools
- The Agent Loop
- Safety for Side Effects
- When Not to Build an Agent
- Checklist

## Overview

LLM output consumed by code must be validated like any external input. Use the provider's native structured output / JSON schema mode when available; otherwise prompt with a schema and validate. Agents are just a loop: model → tool calls → results → model, with a budget and a stop condition.

## Structured Output

Define the schema once in code and derive both the API schema and the validator from it.

```python
from pydantic import BaseModel, Field
from typing import Literal

class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    date: str = Field(description="ISO 8601 date, YYYY-MM-DD")
    total: float = Field(ge=0)
    currency: Literal["IDR", "USD", "EUR", "SGD"]
    line_items: list[str] = []

schema = Invoice.model_json_schema()   # pass to the provider's structured-output / tool schema
```

```ts
import { z } from "zod";
const Invoice = z.object({
  vendor: z.string(),
  invoice_number: z.string(),
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  total: z.number().nonnegative(),
  currency: z.enum(["IDR", "USD", "EUR", "SGD"]),
});
```

Schema design tips:
- Use enums for categorical fields, and include `"unknown"`/`null` so the model is not forced to invent values.
- Add field descriptions; the model reads them.
- Keep nesting shallow. Ask for `reasoning` as the **first** field if you want reasoning before the answer.
- Normalize formats in code (dates, currency) rather than trusting the model.

## Validate and Repair

```python
from pydantic import ValidationError

def extract(text, max_attempts=2):
    messages = [{"role": "user", "content": build_prompt(text)}]
    for _ in range(max_attempts):
        raw = call_llm(messages, schema=schema)
        try:
            return Invoice.model_validate_json(raw)
        except ValidationError as e:
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": f"That output failed validation:\n{e}\nReturn corrected JSON only."}]
    raise ExtractionFailed(text)   # route to human review / dead-letter queue, don't return garbage
```

Also validate **semantics**, not just shape: totals equal the sum of items, dates are not in the future, IDs exist in your DB.

## Designing Tools

The tool name, description, and parameter descriptions are the prompt for tool selection. Write them for a new colleague.

```json
{
  "name": "search_orders",
  "description": "Search the current customer's orders by status or date range. Use this before answering any question about order status, delivery, or refunds. Returns at most 20 orders, newest first.",
  "input_schema": {
    "type": "object",
    "properties": {
      "status": {"type": "string", "enum": ["pending", "shipped", "delivered", "cancelled"]},
      "since": {"type": "string", "description": "ISO date; omit for last 90 days"}
    }
  }
}
```

- **Few, well-scoped tools** beat many overlapping ones. Merge tools that are always called together.
- Scope tools to the authenticated user server-side (the `customer_id` comes from the session, not a model parameter).
- Return concise, model-readable results: relevant fields only, truncated lists with "N more" notes, and stable IDs.
- Return errors as tool results with actionable text ("No order 123 for this customer; ask the user to confirm the number") instead of throwing and ending the loop.
- Make tools idempotent where possible; the model may retry.

## The Agent Loop

```python
MAX_STEPS = 10

def run_agent(messages, tools):
    for step in range(MAX_STEPS):
        resp = call_llm(messages, tools=tools)
        messages.append(resp.as_message())
        calls = resp.tool_calls
        if not calls:                       # model produced a final answer
            return resp.text
        results = [execute(c) for c in calls]   # independent calls may run in parallel
        messages.append(tool_results_message(results))
    return escalate("step budget exhausted", messages)
```

- **Budgets:** max steps, max tokens, max wall-clock, max cost per run. Log when they are hit.
- **Loop detection:** the same tool with the same arguments twice in a row means stop or inject a hint.
- **State:** keep the transcript as the source of truth; summarize or trim old tool results when context grows.
- **Observability:** trace every step (model input/output, tool args/results, latency, tokens). See `llm-production`.
- Prefer a provider SDK's tool-runner or a small hand-written loop like the one above over a heavy framework, until you need what the framework adds.

## Safety for Side Effects

- Classify tools as **read**, **write**, or **irreversible** (payments, deletes, sending email/messages).
- Irreversible or external-facing actions need human confirmation showing the exact final arguments.
- Tool results containing external content (web pages, emails, documents) are untrusted and can carry prompt injection. Do not give an agent private data access, untrusted content, and an exfiltration channel at the same time. See `security-guard-suite` → `agentic-security-audit`.
- Least privilege: separate credentials per tool, read-only DB users for query tools.

## When Not to Build an Agent

If the steps are known in advance, write a **workflow** (fixed sequence of LLM calls and code). It is cheaper, faster, and testable. Use an agent loop only when the path depends on intermediate results in ways you cannot enumerate.

## Checklist

- [ ] Native structured output used where available; schema defined once in code
- [ ] Output validated (shape and semantics); bounded repair retries; failure path defined
- [ ] Tool descriptions say when to use the tool and what it returns
- [ ] Tool auth scoped server-side, not by model-supplied IDs
- [ ] Step/token/cost budgets and loop detection in place
- [ ] Irreversible actions require human confirmation
- [ ] Every step traced
