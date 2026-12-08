# Preregistration: Track 1, the real-repo LLM payoff arena

This file is frozen at the commit that adds it, before the first confirmatory Track 1 run. Any later change is a deviation and is logged in the last section.

Question: when Claude Code localizes a real GitHub issue, does a code-graph MCP server (C1–C3) save tokens and turns against vanilla Claude Code (C0) without losing localization accuracy?

## 1. Systems under test

| Component | Pin |
|---|---|
| Agent | Claude Code 2.1.337, headless `claude -p`, `--model sonnet` (the init event reports `claude-sonnet-5-5`), billed to the Claude subscription. `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CLAUDECODE` and `CLAUDE_CODE_ENTRYPOINT` are removed from the environment. A row whose init event reports `apiKeySource` other than `none` stops the run |
| C0 | vanilla: no MCP server, no CLAUDE.md |
| C1 | codebase-memory-mcp v0.12.1, the release binary already pinned in `PREREGISTRATION.md`, run with an isolated HOME/APPDATA. Pre-indexed with `cli index_repository` |
| C2 | graphifyy 0.9.126 (`.cache/tools/graphify-venv`), `graphify extract <ws> --code-only`, served by `python -m graphify.serve graphify-out/graph.json` |
| C3 | OmniGraph v1.3, `omni-graph` at `81d5d580749e67851747e9fd01529ca93c5bc8f9`, `omni mcp` with a private `OMNI_HOME`, pre-indexed with the embedding cache |
| Harness | `bench/arena.py`, `bench/arena_report.py` at the commit that adds this file |

All indexing is local and uses 0 LLM tokens. Each condition gets its own fresh checkout of the base commit (HEAD only, so no future commits). The MCP server and any daemon are shut down, and the checkout is deleted, after every run.

## 2. Identical settings for every condition

- CLI flags: `-p --output-format stream-json --verbose --dangerously-skip-permissions --strict-mcp-config --mcp-config <run>/<cond>-mcp.json --setting-sources project,local --model sonnet`.
- No hooks in any condition.
- `ENABLE_TOOL_SEARCH=false`. Smoke 1 (`results/arena/smoke2/`) showed that with tool search on, MCP schemas are deferred behind ToolSearch, and no condition called its MCP tools. With it off, every schema is loaded up front.
- One `--disallowedTools` list, the same for C0–C3, so the model keeps only Bash, Glob, Grep, Read and its own MCP tools: `Edit, MultiEdit, Write, NotebookEdit, WebFetch, WebSearch, Agent, Task, TaskCreate, TaskGet, TaskList, TaskUpdate, TaskOutput, TaskStop, TodoWrite, CronCreate, CronDelete, CronList, DesignSync, EnterWorktree, ExitWorktree, EnterPlanMode, ExitPlanMode, AskUserQuestion, ListAgents, ListMcpResourcesTool, ReadMcpResourceTool, ReadMcpResourceDirTool, McpTaskCheck, Monitor, PowerShell, PushNotification, RemoteTrigger, ReportFindings, ScheduleWakeup, SendMessage, Skill, ToolSearch`. The extra MCP schema overhead in C1–C3 is part of what is measured.
- 10-minute wall-clock timeout per run. `--jobs 1`.
- Condition order is shuffled per issue by `sha256(seed:instance_id:condition)`, so prompt-cache warmth does not systematically favour one condition.
- One run per (issue, condition). No reruns of finished rows.

## 3. Instructions (CLAUDE.md written into the checkout)

C1, C2 and C3 get the same imperative workflow, about 115 words and 123–135 estimated tokens. Only the tool names differ:

| Cond | File | Bytes | sha256 |
|---|---|---|---|
| C1 | `bench/arena_instructions/C1.md` | 508 | `e6f3e0edd45f…` (full hash in every row) |
| C2 | `bench/arena_instructions/C2.md` | 493 | `a2e4405683fd…` |
| C3 | `bench/arena_instructions/C3.md` | 541 | `11017bda3401…` |

Why the instructions all have the same shape: the 2-issue re-audit `results/arena/smoke2_v2/` used the verbatim upstream texts for C1 and C2 (now in `bench/arena_instructions/upstream/`). With the schemas loaded, C1 and C2 made **0 MCP calls** in both issues, while C3 called `omni_brief` on turn 1 in both. The upstream texts are general, task-agnostic guidance: C1 is a long tool catalogue under "ALWAYS use codebase-memory-mcp tools FIRST" that also says "Use Grep/Glob/Read freely", and C2 says "For codebase or architecture questions … first run `graphify query` (CLI) or `query_graph` (MCP)". C3's text, by contrast, names one concrete first call, what to put in it, and when Grep/Read are allowed. That wording asymmetry would confound tool quality with prompt strength, so all three treatments now get the same template. Tool names that do not exist on a server are not used: cbm's trace tool is `trace_path`. codebase-memory-mcp also sends its own MCP `instructions` at initialize, which Claude Code adds to the system prompt. That is upstream behaviour and is left in place.

Verification before freezing (`results/arena/smoke2_v3/`, django__django-13158, C1 and C2 only): see section 8.

## 4. Data

- 20 SWE-bench Lite instances (`czlll/SWE-bench_Lite` test, revision pinned in `PREREGISTRATION.md`), listed in `results/arena/track1_ids.txt`: 8 django, 5 sympy, 4 scikit-learn, 3 matplotlib, seed 42.
- None is in the dev split `results/swe_lite/dev_split.txt`, so none was used to tune OmniGraph.
- Hard pool: an issue is eligible only if no gold function's leaf name appears as a whole word in the problem statement. Within each repo, instances are shuffled with seed 42 and multi-function issues come first. SWE-bench Lite has no multi-file gold patches.
- IDs: django__django-13158, sympy__sympy-18087, scikit-learn__scikit-learn-25638, matplotlib__matplotlib-24265, django__django-13265, sympy__sympy-24909, scikit-learn__scikit-learn-15512, matplotlib__matplotlib-23314, django__django-11019, sympy__sympy-14317, scikit-learn__scikit-learn-11281, matplotlib__matplotlib-24970, django__django-14608, sympy__sympy-11870, scikit-learn__scikit-learn-14092, django__django-13315, sympy__sympy-15609, django__django-13658, django__django-11910, django__django-11815.
- Django-13158 and sympy-18087 were also used in the smoke audits. Those smoke rows are not part of the confirmatory data.

## 5. Prompt, answer and scoring

- The prompt is `bench.arena.TEMPLATE` (sha256 `f96ce7a5fb6b67462087a63484597d9dd36f8cd93ddf76bd147f6d06e4bdc2d9`) with the problem statement substituted. It is byte-identical across conditions; `prompt_sha256` is logged per row. The model may not edit files. It must end with a fenced JSON block `{"files": [...], "functions": ["path:Class.method"]}` naming up to 5 files and 10 functions.
- The last valid JSON fence is parsed. Paths are made repo-relative, truncated to 5 files and 10 functions, and scored with `bench/metrics.py` against the official `edit_functions` gold (LocAgent transform, `.__init__` stripped).
- An unparsable answer scores 0 on every accuracy metric and stays in the analysis.

## 6. Outcomes and analysis

Per row: total, non-cached, cache-read and cache-creation tokens; first-turn and peak prompt tokens; turns; wall seconds; MCP calls and errors; Grep/Glob/Read/whole-file-read counts; the full tool sequence; File Acc@1/3/5, Module Acc@5, Func Acc@1/5, and Hit@5.

- **Primary family (12 tests, Holm–Bonferroni at α = 0.05, two-sided):** each of C1, C2 and C3 against C0 on:
  - `total_tokens` and `turns`: Wilcoxon signed-rank, `zero_method="wilcox"`
  - `file_acc@5` and `func_acc@5`: exact McNemar
- **Effect sizes:** the paired mean difference, with a 95% bootstrap CI (10,000 resamples, seed 42, `bench/stats.py`).
- **Secondary, no multiplicity claim:**
  - C3 against C1 and against C2 on the same four metrics
  - non-cached tokens, first-turn prompt tokens, wall time, File Acc@1, Func Acc@1
  - tool-use counts
  - the share of runs that called MCP on turn 1
- n = 20 is small. Results are reported as effect sizes first. A non-significant difference is not evidence of equivalence.

## 7. Failure and resume rules

- **Subscription usage limit:** the run stops cleanly and writes no row for the interrupted (issue, condition). Rerunning the same command resumes from the next unfinished pair.
- **Infrastructure failure** (an indexing error or a harness exception): an `infrastructure_failure` row is written and the pair is retried on the next invocation. It is excluded from the analysis only if it never succeeds; this is reported.
- **Timeout** (10 minutes): the row is kept with `timed_out: true` and is scored on whatever answer exists, usually 0.
- **Integrity:** any row with `subscription_auth` false, or with changes in the checkout outside the harness's own files, is reported as a protocol violation.

## 8. Pre-freeze verification and deviations

- **smoke2_v3 (pre-freeze, `results/arena/smoke2_v3/`):** django__django-13158, same-shape instructions, both runs on subscription auth with `claude-sonnet-5-5`, 0 MCP errors, clean workspaces.
  - C1 called MCP on turn 1: `list_projects -> search_graph -> Bash -> Bash`. 2 MCP calls, 5 turns, 106,650 tokens, first-turn prompt 17,479, File@1 = Func@5 = 1.
  - C2 called MCP on turn 1: `query_graph -> Grep -> Read(L428+90) -> Read(L285+60) -> Read(L1775+10) -> Read(L915+90)`. 1 MCP call, 7 turns, 60,049 tokens, first-turn prompt 12,274, File@1 = Func@5 = 1.

  Smoke rows are not confirmatory data.
- **Deviations:** none in data collection. After the run, I added the section 6 tests to `bench/arena_report.py` exactly as specified there, reusing `bench/stats.py` (no change to the protocol).

## 9. Addendum (registered 2026-12-07, before any C6 run): C6, OmniGraph through a CLI skill instead of MCP

- **Condition C6:**
  - The same OmniGraph index and daemon as C3 (omni-graph-v2 `9af9319`).
  - No MCP server: the `--mcp-config` file is `{"mcpServers": {}}`.
  - The model reaches OmniGraph only by running `omni-cli` through Bash. `omni-cli` is `bench/omni_cli.py`, the helper already used for C6 in the real-world arena.
  - `omni-cli` calls the same daemon route as the MCP proxy and prints the same text, via `omni.mcp.tool_text`.
  - Its commands are `brief`, `search`, `impact` and `read-symbol`. They map to `omni_brief`, `omni_search`, `omni_impact` and `omni_read_symbol`.
- **Instruction:** `bench/arena_instructions/C6.md`, 82 words, sha256 `337815b871905cf298f1c240e5b2b769bc2e860fd4c7705a83f1ee0e1c0c347a`. It is C3's instruction with the tool calls rewritten as `omni-cli` commands. Two differences from C3 follow from the helper:
  - `omni-cli brief` cannot pass `intent="debug"`, so the daemon's default intent applies.
  - `omni_trace` has no CLI command, so the instruction names only impact and search.
- **Settings identical to sections 2 and 7:**
  - the same 20 issues from `results/arena/track1_ids.txt`
  - `--model sonnet` on subscription auth, with `ANTHROPIC_API_KEY` removed
  - `--setting-sources project,local` and `--strict-mcp-config`
  - `ENABLE_TOOL_SEARCH=false` and the identical `--disallowedTools` list
  - 0 hooks, a 10-minute timeout, and the same prompt template, answer parsing and scoring
  - rows appended to `results/arena/swe_lite_track1.jsonl` with `condition = "C6"`; existing rows are never rewritten
- **Known confound:** C0–C3 ran interleaved in one session, while C6 runs later on its own. Any drift in model serving or prompt caching between the two dates is confounded with the condition.
- **Addendum family (4 tests, Holm–Bonferroni at α = 0.05, two-sided):** C6 against C3 and against C0, each on `total_tokens` and `non_cached_tokens`.
  - Test: Wilcoxon signed-rank, `zero_method="wilcox"`.
  - Effect sizes: paired mean difference with a 95% bootstrap CI (10,000 resamples, seed 42).
- **Secondary, no multiplicity claim:** C6 against C3 and against C0 on File Acc@5 and Func Acc@5 (exact McNemar), turns, and first-turn prompt tokens.
- **Report:** `python -m bench.arena_report` adds an "Addendum: C6" section whenever C6 rows exist. The section 6 family is unchanged.
