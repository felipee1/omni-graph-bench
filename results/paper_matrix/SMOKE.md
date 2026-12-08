# Paper matrix smoke test (Case 1, 1 repeat), 2026-12-08

Preregistration: `PREREGISTRATION_PAPER_MATRIX.md` (0fc75c2), committed before any smoke run. Smoke rows are not
confirmatory data. Generated tables: `smoke_report.md` (300 s limit, as preregistered) and `smoke_t1500_report.md`
(agy rerun at the confirmatory 1500 s limit, see below). OmniGraph 1.4.0 (`aa6be3a`) in every run.

| run | limit | score | total tokens | non-cached | turns | omni calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|
| claude / haiku C0 | 300 s | 5/5 | 323,131 | 31,739 | 19 | 0 | n/a | 83 |
| claude / haiku C6 | 300 s | 5/5 | 628,108 | 45,831 | 29 | 0 | no | 141 |
| agy / gemini-4-carbon-medium C0 | 300 s | 0/5 (timed out) | 270,559 | 47,403 | 9 | 0 | n/a | 300 |
| agy / gemini-4-carbon-medium C6 | 300 s | 0/5 (timed out) | 985,100 | 102,431 | 24 | 7 | yes, turn 1 | 300 |
| agy / gemini-4-carbon-medium C0 | 1500 s | 5/5 | 1,882,877 | 143,531 | 34 | 0 | n/a | 419 |
| agy / gemini-4-carbon-medium C6 | 1500 s | 5/5 | 2,463,257 | 170,173 | 39 | 11 | yes, turn 1 | 441 |

Single runs: the token differences above are not evidence either way.

## Checks

- **Auth.** All seven credential variables are removed from the harness process and asserted absent from every child
  env. Claude init reported `apiKeySource: none` in both runs; agy ran on OAuth with an isolated empty profile.
- **Claude Code and `Skill`.** `Skill` had to be removed from the disallowed list: with it allowed, the init event lists
  `omnigraph` among the offered skills in C6 (not in C0). Haiku did not invoke it in C6, neither in this run nor in a
  first C6 attempt whose row was lost to a cleanup crash (below): it went straight to Grep/Read. So the skill is
  offered, but haiku does not trigger it on this task.
- **agy and the skill.** In C6 agy's first tool call read `.agents/skills/omnigraph/SKILL.md`, its second ran
  `omni brief "..."` through `run_command`, and it kept using `omni` (7 and 11 calls). C0 made no `omni` calls.
- **agy token accounting** (two completed runs, 34 and 39 model calls): `result.usage` equals the per-step sum in every
  field; on every step agy's `total_tokens` = `input_tokens` + `output_tokens`; `thinking_tokens` <= `output_tokens` on
  every step (thinking is inside output); each step's `input_tokens` + `cache_read_tokens` grows smoothly with the
  conversation (9.6k to 84k and 9.7k to 101k) and each step's cache read is at most the previous step's full context,
  so `cache_read_tokens` is outside `input_tokens`. The harness's definition (total = input + cache read + output,
  non-cached = input + output) stands as preregistered. agy's `result.num_turns` is 1 (user turns), so `turns` counts
  model calls. A run killed at the limit emits no `result` event; the step sum is then used.
- **Arm 3 C3.** `plugin_check.json`: in a real C3 workspace (indexed opentelemetry-demo, workspace plugin
  `.agents/plugins/omni-mcp/`, isolated profile) agy listed server `omni-mcp_omni` with all 12 OmniGraph tools. Under
  the preregistered rule, arm 3 includes C3 (27 runs).
- **Grading.** All six patches were graded by the frozen `grade_case1`; every completed run scored 5/5.
- **Processes.** No harness process (agy, omni daemon, MCP server) outlived a run, including the two killed agy runs.

## Issues found and fixed before the confirmatory matrix

- **Cleanup crash.** Haiku ran `npm ci` in `src/frontend`; the `node_modules` paths exceeded Windows MAX_PATH and the
  workspace delete raised, losing the first C6 row (its stream was overwritten by the rerun). Fixed: run folders are
  short hashes, deletion uses the `\\?\` extended-length prefix, and a cleanup error no longer discards a graded row.
- **agy and the 300 s limit.** Gemini needs about 7 minutes for Case 1, so both 300 s agy runs timed out without
  edits. The confirmatory limit (1500 s) is unchanged; the agy cells were rerun once at 1500 s to verify grading and
  `result.usage` (`smoke_t1500.jsonl`).
- **Indexer without a timeout.** `run_peak` (used by the OmniGraph index step) now kills the process tree after
  1800 s.

## Micro-smoke v2 after Addendum 1 (Case 1, 1 repeat), 2026-12-08

Addendum 1 (`6c7f1f2`) committed before these runs. Rows: `smoke_v2.jsonl`; table: `smoke_v2_report.md`. Not
confirmatory.

| run | limit | score | total tokens | non-cached | turns | omni CLI / MCP calls | triggered | wall s |
|---|---|---|---|---|---|---|---|---|
| claude / haiku C6 | 300 s | 5/5 | 331,460 | 33,036 | 18 | 2 / 0 | `Skill(omnigraph)` turn 1, `omni brief` turn 2 | 80 |
| claude / sonnet C6 | 600 s | 5/5 | 146,515 | 32,036 | 8 | 3 / 0 | `Skill(omnigraph)` turn 1, `omni brief` turn 2 | 28 |
| agy / gemini-4-hydrogen-medium C0 | 1500 s | 5/5 | 352,021 | 61,611 | 15 | 0 / 0 | n/a | 68 |
| agy / gemini-4-hydrogen-medium C3 | 1500 s | 5/5 | 347,187 | 89,500 | 12 | 0 / 16 | `omni-mcp_omni` (brief first) | 72 |
| agy / gemini-4-hydrogen-medium C6 | 1500 s | 5/5 | 442,132 | 68,873 | 17 | 2 / 0 | `SKILL.md` read call 1, `omni brief` call 2 | 87 |

- **Claude Code C6 with the 1-line `CLAUDE.md` pointer:** both haiku and sonnet invoked `Skill` with `omnigraph` on
  their first turn and ran `omni brief` on the second (haiku ignored the skill in 2/2 runs without the pointer).
- **agy hydrogen C6:** first tool call read `.agents/skills/omnigraph/SKILL.md`, second ran `omni brief`; no rules file.
- **agy hydrogen C3:** 16 `call_mcp_tool` calls, all to server `omni-mcp_omni` (`omni_brief` first, then
  `omni_read_symbol`, `omni_search`, `omni_impact`), none returning an error. Its first five tool calls read the
  server's tool schema files under the isolated profile (`agy-home/.gemini/antigravity-cli/mcp/omni-mcp_omni/*.json`):
  agy loads MCP schemas lazily, so these reads are part of the MCP condition's cost, not repository exploration.
- **Token accounting on hydrogen** (15, 12 and 17 model calls): `result.usage` equals the step sum in every field;
  per step, agy `total_tokens` = input + output, thinking <= output, and cache reads never exceed the previous step's
  full context, so `cache_read_tokens` is outside `input_tokens`. Same formula as carbon.
- All five runs were on subscription auth (Claude `apiKeySource: none`; agy OAuth with the isolated profile), reported
  the requested model, graded 5/5 with the frozen `grade_case1`, and left no process behind.

## Skill refinement A/B, smoke v3 (Case 1, C6, 1 repeat), 2026-12-08

`smoke_v3.jsonl`: the three C6 cells rerun with a candidate trust-first `SKILL.md` copied over the installed skill
(a temporary `--skill-override`, since removed). That candidate shipped unchanged as omni-graph v1.4.1 (`382ae16`);
the rows' `skill_sha256` (`8b736e0e...`) equals the v1.4.1 packaged skill. v2 rows used the v1.4.0 skill. One run per
cell: directional only.

| cell | skill | score | total tokens | non-cached | turns | omni CLI calls | read_file / Read | omni sync | wall s |
|---|---|---|---|---|---|---|---|---|---|
| agy / hydrogen C6 | v1.4.0 | 5/5 | 442,132 | 68,873 | 17 | 2 | 15 | yes | 87 |
| agy / hydrogen C6 | v1.4.1 | 5/5 | 330,631 | 57,188 | 14 | 11 | 6 | no | 72 |
| claude / haiku C6 | v1.4.0 | 5/5 | 331,460 | 33,036 | 18 | 2 | 2 | yes | 80 |
| claude / haiku C6 | v1.4.1 | 5/5 | 226,544 | 28,376 | 12 | 3 | 0 | no | 71 |
| claude / sonnet C6 | v1.4.0 | 5/5 | 146,515 | 32,036 | 8 | 3 | 0 | yes | 28 |
| claude / sonnet C6 | v1.4.1 | 5/5 | 139,423 | 22,839 | 8 | 1 | 0 | no | 25 |

With v1.4.1, agy C6 replaced directory listings, `tsconfig`/`.eslintrc` reads and whole-file reads of other services
with `omni impact`, `omni search` and `omni read`, and dropped the closing `omni sync`; it still read three sibling or
config files (`cart.ts`, `checkout.ts`, `package.json`).
