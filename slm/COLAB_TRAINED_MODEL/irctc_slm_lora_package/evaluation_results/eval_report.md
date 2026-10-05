# IRCTC-Query SLM — Evaluation Report (LoRA)

Date: 2026-10-04 14:33  
Data: validation split, restricted to queries that do NOT appear in the training set (skipped 1259 tool-call and 7113 intent rows: duplicates of training data or conflicting labels).

## Summary

- Tool-call queries tested: **175**; intent queries tested: **105**
- Valid JSON tool calls: **100.0%**
- Correct tool selected: **100.0%**
- Exact match (tool + all arguments): **65.1%**
- Argument-field accuracy: **88.8%**
- Intent accuracy: **87.6%**
- Latency per query: **5154.0 ms** (single), **591.7 ms** (batched)

## Per language

| Lang | Tool n | Valid JSON % | Tool acc % | Exact match % | Arg-field acc % | Intent n | Intent acc % |
|---|---|---|---|---|---|---|---|
| bn | 25 | 100.0 | 100.0 | 64.0 | 87.3 | 15 | 93.3 |
| en | 25 | 100.0 | 100.0 | 60.0 | 90.0 | 15 | 100.0 |
| hi | 25 | 100.0 | 100.0 | 80.0 | 95.3 | 15 | 86.7 |
| hinglish | 25 | 100.0 | 100.0 | 64.0 | 89.3 | 15 | 80.0 |
| mr | 25 | 100.0 | 100.0 | 56.0 | 86.0 | 15 | 100.0 |
| ta | 25 | 100.0 | 100.0 | 56.0 | 81.3 | 15 | 80.0 |
| te | 25 | 100.0 | 100.0 | 76.0 | 92.0 | 15 | 73.3 |
