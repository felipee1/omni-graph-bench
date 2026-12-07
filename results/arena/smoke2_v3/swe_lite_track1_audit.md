# Track 1 arena audit: `swe_lite_track1.jsonl`

2 runs, 0 unresolved infrastructure failures.

## Per-run audit

| issue | gold fns | cond | auth | model | servers | 1st MCP | mcp | mcp err | grep/glob | read | whole reads | bash | total tok | non-cached tok | 1st-turn prompt | turns | wall s | File@1 | File@5 | Func@5 | parsed | ws clean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| django__django-13158 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 0 | 0 | 2 | 106650 | 27821 | 17479 | 5 | 17.3 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 4 | 0 | 0 | 60049 | 20837 | 12274 | 7 | 19.5 | 1 | 1 | 1 | yes | yes |

## Condition means

| metric | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| total_tokens | - | 1.07e+05 (n=1) | 6e+04 (n=1) | - |
| non_cached_tokens | - | 2.78e+04 (n=1) | 2.08e+04 (n=1) | - |
| first_turn_prompt_tokens | - | 1.75e+04 (n=1) | 1.23e+04 (n=1) | - |
| peak_prompt_tokens | - | 2.62e+04 (n=1) | 1.88e+04 (n=1) | - |
| turns | - | 5 (n=1) | 7 (n=1) | - |
| wall_seconds | - | 17.3 (n=1) | 19.5 (n=1) | - |
| mcp_calls | - | 2 (n=1) | 1 (n=1) | - |
| grep_glob_calls | - | 0 (n=1) | 1 (n=1) | - |
| read_calls | - | 0 (n=1) | 4 (n=1) | - |
| whole_file_reads | - | 0 (n=1) | 0 (n=1) | - |
| file_acc@1 | - | 1 (n=1) | 1 (n=1) | - |
| file_acc@3 | - | 1 (n=1) | 1 (n=1) | - |
| file_acc@5 | - | 1 (n=1) | 1 (n=1) | - |
| module_acc@5 | - | 1 (n=1) | 1 (n=1) | - |
| func_acc@1 | - | 1 (n=1) | 1 (n=1) | - |
| func_acc@5 | - | 1 (n=1) | 1 (n=1) | - |
| file_hit@5 | - | 1 (n=1) | 1 (n=1) | - |
| func_hit@5 | - | 1 (n=1) | 1 (n=1) | - |

## Tool sequences

- **django__django-13158 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Bash -> Bash
- **django__django-13158 C2** (6 calls): graphify__query_graph -> Grep -> Read(L428+90) -> Read(L285+60) -> Read(L1775+10) -> Read(L915+90)

## Provenance

- models: ['claude-sonnet-5-5']
- omni_graph_commit: ['81d5d580749e67851747e9fd01529ca93c5bc8f9']
- C1 instruction sha256 e6f3e0edd45f4c432330d3ab091a111da8b2bb99a3125c845bd61528dcc60c41 (~127 tokens)
- C2 instruction sha256 a2e4405683fd7da7a2222c35afe5de9694e16a084cb7289430f5c73ada4b529d (~124 tokens)

## Tools offered to the model (from the CLI init event)

- C1: Bash, Glob, Grep, Read, mcp__codebase-memory-mcp__check_index_coverage, mcp__codebase-memory-mcp__compare_graphs, mcp__codebase-memory-mcp__delete_project, mcp__codebase-memory-mcp__detect_changes, mcp__codebase-memory-mcp__get_architecture, mcp__codebase-memory-mcp__get_code_snippet, mcp__codebase-memory-mcp__get_file_outline, mcp__codebase-memory-mcp__get_graph_schema, mcp__codebase-memory-mcp__index_repository, mcp__codebase-memory-mcp__index_status, mcp__codebase-memory-mcp__ingest_traces, mcp__codebase-memory-mcp__list_projects, mcp__codebase-memory-mcp__manage_adr, mcp__codebase-memory-mcp__query_graph, mcp__codebase-memory-mcp__search_code, mcp__codebase-memory-mcp__search_graph, mcp__codebase-memory-mcp__trace_path
- C2: Bash, Glob, Grep, Read, mcp__graphify__affected, mcp__graphify__get_community, mcp__graphify__get_neighbors, mcp__graphify__get_node, mcp__graphify__get_pr_impact, mcp__graphify__get_section, mcp__graphify__god_nodes, mcp__graphify__graph_stats, mcp__graphify__import_cycles, mcp__graphify__list_prs, mcp__graphify__query_graph, mcp__graphify__shortest_path, mcp__graphify__triage_prs

Disallowed for every condition: `Edit,MultiEdit,Write,NotebookEdit,WebFetch,WebSearch,Agent,Task,TaskCreate,TaskGet,TaskList,TaskUpdate,TaskOutput,TaskStop,TodoWrite,CronCreate,CronDelete,CronList,DesignSync,EnterWorktree,ExitWorktree,EnterPlanMode,ExitPlanMode,AskUserQuestion,ListAgents,ListMcpResourcesTool,ReadMcpResourceTool,ReadMcpResourceDirTool,McpTaskCheck,Monitor,PowerShell,PushNotification,RemoteTrigger,ReportFindings,ScheduleWakeup,SendMessage,Skill,ToolSearch`
Agent env: {'ENABLE_TOOL_SEARCH': 'false'}

## Instruction texts (CLAUDE.md written into the workspace, verbatim)

### C0

Source: none

(no CLAUDE.md)

### C1

Source: C3's workflow template with codebase-memory-mcp v0.12.1 tool names (search_graph query, get_code_snippet, trace_path, query_graph); the verbatim upstream reminder in arena_instructions/upstream/C1.md got 0 MCP calls in smoke2_v2

sha256 `e6f3e0edd45f4c432330d3ab091a111da8b2bb99a3125c845bd61528dcc60c41`

````markdown
Before using Grep, Glob, or Read, call `search_graph` once with a concise `query` containing the core symptom, key symbols, and any error strings. Inspect candidate functions with `get_code_snippet` (or `Read` with the exact `offset`/`limit` line range from the search results) rather than reading whole files. Use `trace_path` or `query_graph` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by codebase-memory-mcp.
````

The server also returns MCP `instructions` at initialize; Claude Code adds them to the system prompt:

> Graph first: search_graph for symbols, trace_path for relationships, get_code_snippet for source, query_graph for multi-hop, and get_architecture for overview. Use search_code/grep for literals or coverage gaps. The session project's index auto-refreshes; re-index others. Check cited-path coverage; paginate.

### C2

Source: C3's workflow template with graphifyy 0.9.126 MCP tool names (query_graph question, get_node, get_neighbors, shortest_path); the verbatim upstream antigravity-rules.md block in arena_instructions/upstream/C2.md got 0 MCP calls in smoke2_v2

sha256 `a2e4405683fd7da7a2222c35afe5de9694e16a084cb7289430f5c73ada4b529d`

````markdown
Before using Grep, Glob, or Read, call `query_graph` once with a concise `question` containing the core symptom, key symbols, and any error strings. Inspect candidate symbols with `get_node` (or `Read` with the exact `offset`/`limit` line range from the graph results) rather than reading whole files. Use `get_neighbors` or `shortest_path` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by Graphify.
````

### C3

Source: task specification (OmniGraph general workflow instruction)

sha256 `11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b`

````markdown
Before using Grep, Glob, or Read, call `omni_brief` once with `workspace_path`, `intent="debug"`, and a concise query containing the core symptom, key symbols, and any error strings. Inspect candidate functions with `omni_read_symbol` (or `Read` with the exact `offset`/`limit` line range from the brief) rather than reading whole files. Use `omni_impact`, `omni_trace`, or `omni_search` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by OmniGraph.
````

