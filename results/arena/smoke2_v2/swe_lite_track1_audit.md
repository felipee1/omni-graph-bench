# Track 1 arena audit: `swe_lite_track1.jsonl`

8 runs, 0 unresolved infrastructure failures.

## Per-run audit

| issue | gold fns | cond | auth | model | servers | 1st MCP | mcp | mcp err | grep/glob | read | whole reads | bash | total tok | non-cached tok | 1st-turn prompt | turns | wall s | File@1 | File@5 | Func@5 | parsed | ws clean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| django__django-13158 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 2 | 1 | 0 | 0 | 27634 | 5287 | 8581 | 4 | 8 | 0 | 1 | 0 | yes | yes |
| django__django-13158 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | no | 0 | 0 | 2 | 1 | 0 | 0 | 54814 | 19444 | 17575 | 4 | 10.3 | 0 | 1 | 0 | yes | yes |
| django__django-13158 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | no | 0 | 0 | 2 | 1 | 0 | 0 | 39279 | 5839 | 12449 | 4 | 11.6 | 0 | 1 | 0 | yes | yes |
| django__django-13158 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 0 | 0 | 0 | 30365 | 16218 | 14149 | 2 | 10.2 | 1 | 1 | 0 | yes | yes |
| sympy__sympy-18087 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 3 | 6 | 0 | 1 | 121989 | 17286 | 8172 | 11 | 35.3 | 0 | 0 | 0 | yes | yes |
| sympy__sympy-18087 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | no | 0 | 0 | 5 | 9 | 0 | 0 | 297382 | 22053 | 17172 | 15 | 42.1 | 0 | 0 | 0 | yes | yes |
| sympy__sympy-18087 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | no | 0 | 0 | 6 | 7 | 0 | 1 | 243488 | 21918 | 12046 | 15 | 49.3 | 0 | 1 | 1 | yes | yes |
| sympy__sympy-18087 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 3 | 9 | 0 | 1 | 302784 | 25443 | 13746 | 15 | 49.8 | 0 | 0 | 0 | yes | yes |

## Condition means

| metric | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| total_tokens | 7.48e+04 (n=2) | 1.76e+05 (n=2) | 1.41e+05 (n=2) | 1.67e+05 (n=2) |
| non_cached_tokens | 1.13e+04 (n=2) | 2.07e+04 (n=2) | 1.39e+04 (n=2) | 2.08e+04 (n=2) |
| first_turn_prompt_tokens | 8.38e+03 (n=2) | 1.74e+04 (n=2) | 1.22e+04 (n=2) | 1.39e+04 (n=2) |
| peak_prompt_tokens | 1.38e+04 (n=2) | 2.46e+04 (n=2) | 1.91e+04 (n=2) | 2.29e+04 (n=2) |
| turns | 7.5 (n=2) | 9.5 (n=2) | 9.5 (n=2) | 8.5 (n=2) |
| wall_seconds | 21.6 (n=2) | 26.2 (n=2) | 30.4 (n=2) | 30 (n=2) |
| mcp_calls | 0 (n=2) | 0 (n=2) | 0 (n=2) | 1 (n=2) |
| grep_glob_calls | 2.5 (n=2) | 3.5 (n=2) | 4 (n=2) | 1.5 (n=2) |
| read_calls | 3.5 (n=2) | 5 (n=2) | 4 (n=2) | 4.5 (n=2) |
| whole_file_reads | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0 (n=2) |
| file_acc@1 | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0.5 (n=2) |
| file_acc@3 | 0.5 (n=2) | 0.5 (n=2) | 1 (n=2) | 0.5 (n=2) |
| file_acc@5 | 0.5 (n=2) | 0.5 (n=2) | 1 (n=2) | 0.5 (n=2) |
| module_acc@5 | 0.5 (n=2) | 0.5 (n=2) | 1 (n=2) | 0.5 (n=2) |
| func_acc@1 | 0 (n=2) | 0 (n=2) | 0 (n=2) | 0.5 (n=2) |
| func_acc@5 | 0 (n=2) | 0 (n=2) | 0.5 (n=2) | 0 (n=2) |
| file_hit@5 | 0.5 (n=2) | 0.5 (n=2) | 1 (n=2) | 0.5 (n=2) |
| func_hit@5 | 0.5 (n=2) | 0.5 (n=2) | 1 (n=2) | 0.5 (n=2) |

## Tool sequences

- **django__django-13158 C0** (3 calls): Grep -> Read(L1775+10) -> Grep
- **django__django-13158 C1** (3 calls): Grep -> Grep -> Read(L1775+10)
- **django__django-13158 C2** (3 calls): Grep -> Read(L1775+10) -> Grep
- **django__django-13158 C3** (1 calls): omni__omni_brief
- **sympy__sympy-18087 C0** (10 calls): Grep -> Read(L511+96) -> Grep -> Read(L490+40) -> Read(L575+30) -> Read(L1075+30) -> Grep -> Read(L1370+60) -> Bash -> Read(L1429+70)
- **sympy__sympy-18087 C1** (14 calls): Grep -> Read(L511+95) -> Grep -> Read(L490+45) -> Read(L1600+50) -> Read(L1380+30) -> Grep -> Read(L1095+70) -> Read(L605+45) -> Read(L300+30) -> Grep -> Read(L1535+25) -> Grep -> Read(L1473+30)
- **sympy__sympy-18087 C2** (14 calls): Grep -> Grep -> Grep -> Read(L494+36) -> Read(L1473+32) -> Grep -> Read(L1925+50) -> Read(L1069+60) -> Read(L1370+100) -> Bash -> Read(L1895+30) -> Read(L1886+10) -> Grep -> Grep
- **sympy__sympy-18087 C3** (14 calls): omni__omni_brief -> Grep -> Read(L468+60) -> Bash -> Grep -> Read(L1040+30) -> Read(L1380+30) -> Read(L1535+30) -> Read(L1600+70) -> Grep -> Read(L1473+55) -> Read(L1085+80) -> Read(L575+110) -> Read(L1355+130)

## Provenance

- models: ['claude-sonnet-5-5']
- omni_graph_commit: ['81d5d580749e67851747e9fd01529ca93c5bc8f9']
- C0 instruction sha256 None (~0 tokens)
- C1 instruction sha256 03b7ad0409cc7b233f2d395bce5ae90407a9b1c460111f949d9dac33e6bcbbe2 (~174 tokens)
- C2 instruction sha256 90d23b285553d2532f0433ecfcd22342123976d0c975c59d79bbbfa80cca2d03 (~238 tokens)
- C3 instruction sha256 11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b (~136 tokens)

## Tools offered to the model (from the CLI init event)

- C0: Bash, Glob, Grep, Read
- C1: Bash, Glob, Grep, Read, mcp__codebase-memory-mcp__check_index_coverage, mcp__codebase-memory-mcp__compare_graphs, mcp__codebase-memory-mcp__delete_project, mcp__codebase-memory-mcp__detect_changes, mcp__codebase-memory-mcp__get_architecture, mcp__codebase-memory-mcp__get_code_snippet, mcp__codebase-memory-mcp__get_file_outline, mcp__codebase-memory-mcp__get_graph_schema, mcp__codebase-memory-mcp__index_repository, mcp__codebase-memory-mcp__index_status, mcp__codebase-memory-mcp__ingest_traces, mcp__codebase-memory-mcp__list_projects, mcp__codebase-memory-mcp__manage_adr, mcp__codebase-memory-mcp__query_graph, mcp__codebase-memory-mcp__search_code, mcp__codebase-memory-mcp__search_graph, mcp__codebase-memory-mcp__trace_path
- C2: Bash, Glob, Grep, Read, mcp__graphify__affected, mcp__graphify__get_community, mcp__graphify__get_neighbors, mcp__graphify__get_node, mcp__graphify__get_pr_impact, mcp__graphify__get_section, mcp__graphify__god_nodes, mcp__graphify__graph_stats, mcp__graphify__import_cycles, mcp__graphify__list_prs, mcp__graphify__query_graph, mcp__graphify__shortest_path, mcp__graphify__triage_prs
- C3: Bash, Glob, Grep, Read, mcp__omni__omni_brief, mcp__omni__omni_commit_knowledge, mcp__omni__omni_feedback, mcp__omni__omni_get, mcp__omni__omni_impact, mcp__omni__omni_ingest_external, mcp__omni__omni_propose_knowledge, mcp__omni__omni_read_symbol, mcp__omni__omni_review_queue, mcp__omni__omni_search, mcp__omni__omni_trace, mcp__omni__omni_write_skill

Disallowed for every condition: `Edit,MultiEdit,Write,NotebookEdit,WebFetch,WebSearch,Agent,Task,TaskCreate,TaskGet,TaskList,TaskUpdate,TaskOutput,TaskStop,TodoWrite,CronCreate,CronDelete,CronList,DesignSync,EnterWorktree,ExitWorktree,EnterPlanMode,ExitPlanMode,AskUserQuestion,ListAgents,ListMcpResourcesTool,ReadMcpResourceTool,ReadMcpResourceDirTool,McpTaskCheck,Monitor,PowerShell,PushNotification,RemoteTrigger,ReportFindings,ScheduleWakeup,SendMessage,Skill,ToolSearch`
Agent env: {'ENABLE_TOOL_SEARCH': 'false'}

## Instruction texts (CLAUDE.md written into the workspace, verbatim)

### C0

Source: none

(no CLAUDE.md)

### C1

Source: codebase-memory-mcp v0.12.1 Claude Code SessionStart reminder, verbatim from the release binary (sha256 39f6a789cd858d7428561ac5afaefb9a47b018dcba0ad6fa41ae71a45e0ed656, byte offset 25008693); upstream ships no CLAUDE.md text

sha256 `03b7ad0409cc7b233f2d395bce5ae90407a9b1c460111f949d9dac33e6bcbbe2`

````markdown
CRITICAL - Code Discovery Protocol:
1. ALWAYS use codebase-memory-mcp tools FIRST for ANY code exploration:
   - search_graph(name_pattern/label/qn_pattern) to find functions/classes/routes
   - trace_path(function_name, mode=calls|data_flow|cross_service) for call chains
   - get_code_snippet(qualified_name) for exact symbol source (precise ranges)
   - query_graph(query) for complex Cypher patterns
   - get_architecture(aspects) for project structure
   - search_code(pattern) for text search (graph-augmented grep)
2. Use Grep/Glob/Read freely for text, configs, non-code files, and
   always Read a file before editing it.
3. If a project is not indexed yet, run index_repository FIRST.
````

The server also returns MCP `instructions` at initialize; Claude Code adds them to the system prompt:

> Graph first: search_graph for symbols, trace_path for relationships, get_code_snippet for source, query_graph for multi-hop, and get_architecture for overview. Use search_code/grep for literals or coverage gaps. The session project's index auto-refreshes; re-index others. Check cited-path coverage; paginate.

### C2

Source: graphifyy 0.9.126 graphify/always_on/antigravity-rules.md (sha256 425b0299888345497043aeebcd2591ed87fc7cf6e7c95758b21e7150243c2643) from '## graphify' on, front matter dropped; the only upstream always-on block naming the MCP tools (claude-md.md is CLI-only)

sha256 `90d23b285553d2532f0433ecfcd22342123976d0c975c59d79bbbfa80cca2d03`

````markdown
## graphify

This project has a graphify knowledge graph at graphify-out/.

Rules:
- For codebase or architecture questions, when `graphify-out/graph.json` exists, first run `graphify query "<question>"` (CLI) or `query_graph` (MCP). Use `graphify path "<A>" "<B>"` / `shortest_path` for relationships and `graphify explain "<concept>"` / `get_node` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` / `get_section` returns that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than `GRAPH_REPORT.md` or raw grep output.
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context
- After modifying code files in this session, run `graphify update .` to keep the graph current (AST-only, no API cost)
````

### C3

Source: task specification (OmniGraph general workflow instruction)

sha256 `11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b`

````markdown
Before using Grep, Glob, or Read, call `omni_brief` once with `workspace_path`, `intent="debug"`, and a concise query containing the core symptom, key symbols, and any error strings. Inspect candidate functions with `omni_read_symbol` (or `Read` with the exact `offset`/`limit` line range from the brief) rather than reading whole files. Use `omni_impact`, `omni_trace`, or `omni_search` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by OmniGraph.
````

