# Track 1 arena audit: `swe_lite_track1.jsonl`

8 runs, 0 unresolved infrastructure failures.

## Per-run audit

| issue | cond | auth | model | servers | 1st MCP | mcp | mcp err | grep/glob | read | whole reads | bash | total tok | non-cached tok | 1st-turn prompt | turns | wall s | File@1 | File@5 | Func@5 | parsed | ws clean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| django__django-14238 | C0 | subscription | claude-opus-5-5 | - | no | 0 | 0 | 1 | 0 | 0 | 0 | 45495 | 8768 | 22243 | 2 | 8.6 | 1 | 1 | 1 | yes | yes |
| django__django-14238 | C1 | subscription | claude-opus-5-5 | codebase-memory-mcp:connected | no | 0 | 0 | 1 | 0 | 0 | 0 | 47422 | 9757 | 23181 | 2 | 9.7 | 1 | 1 | 1 | yes | yes |
| django__django-14238 | C2 | subscription | claude-opus-5-5 | graphify:connected | no | 0 | 0 | 1 | 0 | 0 | 0 | 46976 | 9526 | 22966 | 2 | 12.7 | 1 | 1 | 1 | yes | yes |
| django__django-14238 | C3 | subscription | claude-opus-5-5 | omni:connected | no | 0 | 0 | 1 | 0 | 0 | 0 | 46744 | 9485 | 22775 | 2 | 12.3 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15678 | C0 | subscription | claude-opus-5-5 | - | no | 0 | 0 | 2 | 0 | 0 | 0 | 66428 | 8878 | 21481 | 3 | 11 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15678 | C1 | subscription | claude-opus-5-5 | codebase-memory-mcp:connected | no | 0 | 0 | 2 | 0 | 0 | 0 | 69351 | 9865 | 22425 | 3 | 11.3 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15678 | C2 | subscription | claude-opus-5-5 | graphify:connected | no | 0 | 0 | 1 | 0 | 0 | 0 | 46008 | 9314 | 22210 | 2 | 15.4 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15678 | C3 | subscription | claude-opus-5-5 | omni:connected | no | 0 | 0 | 2 | 1 | 0 | 0 | 90274 | 9260 | 22019 | 4 | 13.1 | 1 | 1 | 1 | yes | yes |

## Condition means

| metric | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| total_tokens | 5.6e+04 (n=2) | 5.84e+04 (n=2) | 4.65e+04 (n=2) | 6.85e+04 (n=2) |
| non_cached_tokens | 8.82e+03 (n=2) | 9.81e+03 (n=2) | 9.42e+03 (n=2) | 9.37e+03 (n=2) |
| first_turn_prompt_tokens | 2.19e+04 (n=2) | 2.28e+04 (n=2) | 2.26e+04 (n=2) | 2.24e+04 (n=2) |
| peak_prompt_tokens | 2.26e+04 (n=2) | 2.36e+04 (n=2) | 2.33e+04 (n=2) | 2.3e+04 (n=2) |
| turns | 2.5 (n=2) | 2.5 (n=2) | 2 (n=2) | 3 (n=2) |
| wall_seconds | 9.8 (n=2) | 10.5 (n=2) | 14.1 (n=2) | 12.7 (n=2) |
| mcp_calls | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0 (n=2) |
| grep_glob_calls | 1.5 (n=2) | 1.5 (n=2) | 1 (n=2) | 1.5 (n=2) |
| read_calls | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0.5 (n=2) |
| whole_file_reads | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0 (n=2) |
| file_acc@1 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| file_acc@3 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| file_acc@5 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| module_acc@5 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| func_acc@1 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| func_acc@5 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| file_hit@5 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |
| func_hit@5 | 1 (n=2) | 1 (n=2) | 1 (n=2) | 1 (n=2) |

## Tool sequences

- **django__django-14238 C0** (1 calls): Grep
- **django__django-14238 C1** (1 calls): Grep
- **django__django-14238 C2** (1 calls): Grep
- **django__django-14238 C3** (1 calls): Grep
- **sympy__sympy-15678 C0** (2 calls): Grep -> Grep
- **sympy__sympy-15678 C1** (2 calls): Grep -> Grep
- **sympy__sympy-15678 C2** (1 calls): Grep
- **sympy__sympy-15678 C3** (3 calls): Grep -> Grep -> Read(L565+25)

## Provenance

- models: ['claude-opus-5-5']
- omni_graph_commit: ['81d5d580749e67851747e9fd01529ca93c5bc8f9']
- C0 instruction sha256 None (~0 tokens)
- C1 instruction sha256 03b7ad0409cc7b233f2d395bce5ae90407a9b1c460111f949d9dac33e6bcbbe2 (~174 tokens)
- C2 instruction sha256 90d23b285553d2532f0433ecfcd22342123976d0c975c59d79bbbfa80cca2d03 (~238 tokens)
- C3 instruction sha256 11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b (~136 tokens)
