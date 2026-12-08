# Preregistration: paper matrix (3 agent arms x C0/C3/C6 x 3 real-world cases, OmniGraph v1.4.0)

Frozen before the smoke test and before any confirmatory run. Harness: `bench/paper_arena.py` (agent runs),
`bench/agy_stream.py` (Antigravity stream parser), `bench/paper_report.py` (summary). Outputs: `results/paper_matrix/`.

## Question

On three frozen implementation tasks in `opentelemetry-demo`, how do task success and token cost change when an agent
gets OmniGraph v1.4.0 as the shipped CLI skill (C6) or as an MCP server (C3), compared with no tool (C0), across two
agent harnesses and three models?

## Fixed material (reused verbatim, not edited)

- Repository `open-telemetry/opentelemetry-demo` at `dedc0178918e260823323b8d95005a8cb924b007`.
- Tasks, prompt template, case 3 pre-task refactor (`REFACTOR`), stale claim (`STALE_CLAIM`, `STALE_ANCHOR`), the
  runbook fixtures and the three 5-point graders: `bench/realworld_arena.py` (`PROMPTS`, `TEMPLATE`, `CASES`), frozen
  in `PREREGISTRATION_REALWORLD.md`.
- OmniGraph: `omni-graph` 1.4.0, source commit omni-graph-v2 `aa6be3a`, installed in the bench venv with the
  `langs` and `mcp` extras (`a87c702`). The harness refuses to run on any other version or commit. Every condition of
  every arm uses this one install.

## Arms

| arm | harness | `--model` | conditions | cases x repeats | runs |
|---|---|---|---|---|---|
| 1 | Claude Code (`claude -p`) | `sonnet` (Claude Sonnet 5.5) | C0, C3, C6 | 3 x 3 | 27 |
| 2 | Claude Code (`claude -p`) | `haiku` (Claude Haiku 5.5) | C0, C3, C6 | 3 x 3 | 27 |
| 3 | Antigravity CLI (`agy -p`) | `gemini-4-carbon-medium` (Addendum 1: `gemini-4-hydrogen-medium`) | C0, C6, and C3 if the smoke confirms the workspace plugin | 3 x 3 | 18 or 27 |

The reported model of every run is recorded (`model_reported`); a run whose reported model differs from the arm's
model is reported, not dropped.

## Conditions (set up on a fresh checkout per run)

All conditions first delete the repository's own `CLAUDE.md` (a one-line `@AGENTS.md` import) and `AGENTS.md`
(contribution policy), as the realworld study already did for `CLAUDE.md`, so neither harness reads
repository-supplied agent rules. Then the realworld `prepare` runs (case 3: runbooks copied, refactor applied), the
setup is committed, and the harness asserts that no `CLAUDE.md`, `GEMINI.md`, `AGENTS.md`, `.claude/skills`,
`.agents/skills`, `.agents/plugins`, `.mcp.json` or `.cursor/mcp.json` exists.

- **C0, no tool.** Nothing added. No MCP servers (Claude: `--strict-mcp-config` with an empty server list).
- **C6, OmniGraph CLI skill, no MCP.** The workspace is indexed into an isolated `OMNI_HOME` (the realworld C3
  indexing path; case 3 also imports the stale claim, which goes `stale` after the refactor). The daemon is warmed with
  one `omni search`. Then the shipped installer runs: `omni setup --agent claude --scope project --path <work>`
  (installs `.claude/skills/omnigraph/SKILL.md`) or `omni setup --agent antigravity --scope project --path <work>`
  (installs `.agents/skills/omnigraph/SKILL.md`). The harness asserts the skill file exists and that no `.mcp.json` or
  `.cursor/mcp.json` was written. The agent's `PATH` starts with the bench venv `Scripts/` (the v1.4.0 `omni`
  executable) and `OMNI_HOME` points at the isolated index. No rules file.
- **C3, OmniGraph MCP.** The same index and warm daemon. The server is the same v1.4.0 install
  (`python -m omni.cli mcp`, `OMNI_HOME` set). Claude: mounted through `--mcp-config`, with the realworld C3 directive
  (`bench/realworld_instructions/C3.md`) as `CLAUDE.md`. Antigravity: a workspace-scoped plugin
  `<work>/.agents/plugins/omni-mcp/` (`plugin.json` + `mcp_config.json`) and the same directive as `GEMINI.md`; the
  global `~/.gemini/config/mcp_config.json` is never touched. Decision rule for arm 3: C3 is included if, in the smoke
  check, agy lists the `omni-mcp` server's tools in a workspace carrying only that plugin. (A pre-freeze probe on
  2026-12-08 listed server `omni-mcp_omni` with all 12 OmniGraph tools.)

C6 delivers its instructions as an on-demand skill (the shipped product) and C3 as an always-loaded rules file (the
realworld directive); this difference is part of what is compared.

## Harness settings

- **Auth: subscription only.** `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`,
  `VERTEX_API_KEY`, `CLAUDECODE` and `CLAUDE_CODE_ENTRYPOINT` are removed from the harness process and asserted absent
  from every child environment. Claude runs whose init event reports `apiKeySource` other than `none` stop the matrix
  and are not recorded.
- **Claude Code:** `claude -p --output-format stream-json --verbose --dangerously-skip-permissions --strict-mcp-config
  --setting-sources project,local --disallowedTools <list>`, `ENABLE_TOOL_SEARCH=false`. The disallowed list is the
  realworld list minus `Skill`, identical in C0, C3 and C6: Claude Code offers `.claude/skills/` only through the
  `Skill` tool, so C6 cannot load the shipped skill without it.
- **Antigravity:** `agy -p=<prompt> --model <model> --output-format stream-json --dangerously-skip-permissions
  --print-timeout <T>s`. No `--disable-slash-commands` (it disables skill discovery). The prompt is one argv element
  (no shell). Every agy run gets a fresh empty user profile (`USERPROFILE` and `HOME` point at a per-run folder), so
  the user's global `GEMINI.md`, global skills, plugins and MCP servers do not load in any condition; subscription
  OAuth still works with the isolated profile. The harness also asserts `~/.gemini/config/skills/omnigraph` does not
  exist.
- **Timeouts:** T = 1500 s per confirmatory agent run (300 s in the smoke); on expiry the whole child process tree is
  killed. Every other subprocess (git, indexing, `omni` CLI, daemon stop) has its own explicit timeout. OmniGraph
  daemons are stopped and their home deleted after each run.
- **Order:** within each (case, repeat) the conditions run in the order of `sha256("42:<harness>:<model>:<case>:<repeat>:<condition>")`.
- **Resume and limits:** a resumed run skips every recorded `(harness, model, case, condition, repeat)` that is not an
  infrastructure failure. A run that ends on a usage, quota or rate limit is not recorded and stops the matrix; it is
  rerun on resume. Infrastructure failures (setup errors) are recorded with the error and retried on resume. Timed-out
  runs are graded as they stand and kept.

## Per-run record

Raw NDJSON stream (`results/paper_matrix/streams/<run_id>.jsonl`), the diff against the setup commit
(`patches/<run_id>.diff`), the five grader checks, the score and strict pass (5/5), and the token record: every raw
usage field (`usage_raw`), `total_tokens`, `non_cached_tokens`, `turns`, `wall_seconds`, `model_reported`, `harness`,
`omni_cli_calls` (shell commands invoking `omni brief|impact|search|read|trace|get|sync`), `mcp_calls`,
`omni_graph_version`, whether the skill was triggered, the tool sequence, and the offered tools, skills and servers.

**Token definitions.**
- Claude (result event usage): total = input + cache creation + cache read + output; non-cached = input + cache
  creation + output; turns = `num_turns`.
- Antigravity: `result.usage` (all fields saved raw). Total = input + cache read + output; non-cached = input + output;
  turns = model calls (`agent_response` steps with usage). Pre-freeze probes showed `result.usage` equals the sum of
  per-step usage, `input_tokens` excludes `cache_read_tokens` (a later step's input + cache read equals its full
  context), and agy's own `total_tokens` is input + output. The smoke re-checks the step sum on real multi-turn runs;
  if it contradicts these probes, the definition is corrected before the confirmatory runs and the change is recorded
  here as a deviation.

## Analysis (per arm; arms are not pooled)

Per condition: strict pass rate, mean score, total tokens mean ± sd and median, mean non-cached tokens, turns, `omni`
CLI calls, MCP calls, skill-trigger count, wall time. Paired comparisons C6 − C0 and C6 − C3 on total tokens,
non-cached tokens and score, paired by (case, repeat), with 95% percentile bootstrap intervals (10,000 resamples, seed
42). No hypothesis tests and no multiplicity correction: the intervals are descriptive.

## Smoke test (before the confirmatory matrix, into `results/paper_matrix/smoke.jsonl`)

Case 1, one repeat, T = 300 s: `claude --model haiku` C0 and C6; `agy --model gemini-4-carbon-medium` C0 and C6; plus
the arm 3 C3 plugin check. Smoke rows are not part of the confirmatory data.

## Known limitations

- Three tasks; with 3 repeats each comparison has 9 pairs, and pairing by repeat index is arbitrary (repeats are
  exchangeable). The intervals ignore the clustering by case.
- With Sonnet the realworld study scored 5/5 in every condition, so strict pass may sit at ceiling in arm 1; token
  cost then carries the comparison.
- One attempt per cell; models and CLIs are live services whose behaviour can drift during the matrix. The CLI
  versions are recorded per run.
- Harnesses differ in built-in tools (Antigravity offers browser, web and image tools that Claude Code runs do not):
  compare conditions within an arm, not arms with each other.

## Addendum 1 (2026-12-08, pre-confirmatory; no confirmatory run had started)

Based on the smoke test (`results/paper_matrix/SMOKE.md`, commit 8e2a51b). Everything not named here stays as frozen
above.

1. **Arm 3 model.** `gemini-4-carbon-medium` is replaced by `gemini-4-hydrogen-medium` for subscription quota and wall
   time (carbon needed about 7 minutes per Case 1 run). The carbon runs were smoke-only and are not confirmatory data.
2. **Claude Code C6 instruction delivery.** In the smoke, Antigravity loaded `.agents/skills/omnigraph/SKILL.md` on its
   first tool call in 2/2 C6 runs with no rules file, while Claude Code (`haiku`) ignored the offered
   `.claude/skills/omnigraph/SKILL.md` in 2/2 C6 runs, and C3 had an always-loaded `CLAUDE.md`. To compare MCP (C3)
   with the CLI skill (C6) on Claude Code without confounding passive skill discovery:
   - Claude Code C6 (arms 1 and 2): `omni setup --agent claude --scope project --path <work>` as before, plus a
     one-line `CLAUDE.md` (about 25 tokens): `Before grepping or reading files broadly, invoke the omnigraph skill (or
     run omni brief "<task>" --intent edit) and follow its instructions.`
   - Antigravity C6 (arm 3): unchanged, `omni setup --agent antigravity --scope project --path <work>` and no
     `GEMINI.md`.
   - C0 unchanged and empty (no rules file, no skills, no MCP). C3 unchanged.
   Each row records the SHA-256 of the rules file it received (`rules_file_sha256`).
3. **Micro-smoke before the matrix** (Case 1, one repeat, `results/paper_matrix/smoke_v2.jsonl`, not confirmatory):
   `claude --model haiku` C6 (300 s), `claude --model sonnet` C6 (600 s), `agy --model gemini-4-hydrogen-medium` C0,
   C3 and C6 (1500 s).

## Addendum 2 (2026-12-08, pre-confirmatory; no confirmatory run had started)

The matrix runs on **omni-graph v1.4.1** (omni-graph-v2 tag `v1.4.1`, commit
`382ae16f7af9c1ae89edbbc1cc11533cf986027f`), installed in the bench venv with the `langs` and `mcp` extras, instead of
v1.4.0 (`aa6be3a`). v1.4.1 changes only the packaged `omnigraph` `SKILL.md` (trust-first wording) and adds
`omni --version`; indexing, retrieval and the MCP server are unchanged. Reason: the skill refinement A/B in
`results/paper_matrix/SMOKE.md` (smoke v3), run on pilot data only. Every condition of every arm uses this one
install; the harness refuses any other version or commit and records the installed skill's SHA-256 per C6 run.

## Addendum 3 (2026-12-08, after Arms 3 and 2, before Arm 1)

**Claude token totals sum every `result` event.** When Claude Code backgrounds a long Bash command, it emits one
`result` event per resumed segment, and each event covers only its own segment. The harness read only the last one.
From Arm 1 on, `bench.paper_arena.result_totals` sums tokens and `num_turns` over all `result` events and records
`result_events`. Recomputed from the committed streams, this gives identical values for 26 of the 27 Arm 2 rows. The
one exception is `runs-claude-haiku-case2-C0-r3` (2 events): recorded as 77,710 total / 2,107 non-cached / 1 turn,
its stream sums to 1,582,555 / 105,476 / 50. That row stays in `runs.jsonl` as recorded (commit `91a63d6`); whether
the analysis uses the re-derived values is decided and reported separately, with both versions shown. agy rows are
unaffected: their totals come from the step sum, which matched `result.usage` in all 27 Arm 3 rows.
