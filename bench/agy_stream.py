import json
import re
import shutil
import subprocess
import threading
import time
from contextlib import suppress
from pathlib import Path
from typing import Any

import psutil

from bench.claude_stream import events

FIELDS = ("input_tokens", "output_tokens", "thinking_tokens", "cache_read_tokens", "total_tokens")
OMNI_CMD = re.compile(r"(?:^|[\s;&|(`\"'])omni(?:\.exe)?\s+(brief|impact|search|read|trace|get|sync)\b")
SKILL_FILE = re.compile(r"omnigraph(?:\\\\|/)+SKILL\.md")
LIMIT = re.compile(r"quota|rate.?limit|resource.?exhausted|usage limit|too many requests|\b429\b", re.I)


def run_tree(command: list[str], cwd: Path, env: dict[str, str], stdin: str, timeout: int) -> tuple[str, str, int | None, bool, float]:
    started = time.perf_counter()
    proc = psutil.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        text=True, encoding="utf-8", errors="replace")
    seen: set[int] = set()
    done = threading.Event()

    def watch() -> None:
        while not done.wait(1.0):
            with suppress(psutil.Error):
                seen.update(c.pid for c in proc.children(recursive=True))

    threading.Thread(target=watch, daemon=True).start()
    timed_out = False
    try:
        out, err = proc.communicate(stdin, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        with suppress(psutil.Error):
            seen.update(c.pid for c in proc.children(recursive=True))
        kill(seen | {proc.pid})
        out, err = proc.communicate()
    finally:
        done.set()
        kill(seen)
    return out or "", err or "", proc.returncode, timed_out, round(time.perf_counter() - started, 1)


def kill(pids: set[int]) -> None:
    for pid in pids:
        with suppress(psutil.Error):
            psutil.Process(pid).kill()


def run_agy(workspace: Path, prompt: str, model: str, timeout: int, env: dict[str, str]) -> tuple[str, str, int | None, bool, float]:
    # the prompt is one argv element (-p=<prompt>): no shell, so spaces, quotes and newlines reach agy intact
    command = [shutil.which("agy") or "agy", f"-p={prompt}", "--model", model, "--output-format", "stream-json",
               "--dangerously-skip-permissions", "--print-timeout", f"{timeout}s"]
    return run_tree(command, workspace, env, "", timeout)


def usage_of(raw: dict[str, Any] | None) -> dict[str, int]:
    return {k: int((raw or {}).get(k, 0) or 0) for k in FIELDS}


def tool_calls(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"tool": str(s.get("tool_name") or (s.get("tool_info") or {}).get("name") or "?"),
             "parameters": (s.get("tool_info") or {}).get("parameters") or {}, "step": s.get("step_index")} for s in steps
            if s.get("step_type") == "tool"]


def summary(stdout: str) -> dict[str, Any]:
    init: dict[str, Any] = {}
    result: dict[str, Any] = {}
    done: list[dict[str, Any]] = []
    for event in events(stdout):
        kind = event.get("event")
        if kind == "init":
            init = {"conversation_id": event.get("conversation_id"), **(event.get("init") or {})}
        elif kind == "step_update" and (event.get("step_update") or {}).get("state") == "DONE":
            done.append(event["step_update"])
        elif kind == "result":
            result = event.get("result") or {}
    responses = [s for s in done if s.get("usage")]
    step_sum = {k: sum(usage_of(s["usage"])[k] for s in responses) for k in FIELDS}
    final = usage_of(result.get("usage")) if result.get("usage") else step_sum
    calls = tool_calls(done)
    commands = [str(c["parameters"].get("CommandLine", "")) for c in calls if c["tool"] == "run_command"]
    contexts = [usage_of(s["usage"])["input_tokens"] + usage_of(s["usage"])["cache_read_tokens"] for s in responses]
    # verified on real runs: input_tokens excludes cache_read_tokens, output_tokens includes thinking_tokens, and agy's
    # own total_tokens is input + output; total here also counts cache reads, like the Claude rows
    return {"usage_raw": result.get("usage"), "usage_step_sum": step_sum, "step_sum_matches_result": step_sum == final,
            **{k: final[k] for k in FIELDS if k != "total_tokens"}, "agy_total_tokens": final["total_tokens"],
            "total_tokens": final["input_tokens"] + final["cache_read_tokens"] + final["output_tokens"],
            "non_cached_tokens": final["input_tokens"] + final["output_tokens"],
            "turns": len(responses), "num_turns_reported": result.get("num_turns"), "turn_context_tokens": contexts,
            "initial_context_tokens": contexts[0] if contexts else 0, "model_reported": str(init.get("model", "")),
            "conversation_id": init.get("conversation_id"), "cwd": init.get("cwd"), "tools_offered": init.get("tools", []),
            "status": result.get("status"), "duration_seconds": result.get("duration_seconds"),
            "final_message": str(result.get("response", "")), "is_error": result.get("status") != "SUCCESS",
            "tool_sequence": [c["tool"] for c in calls], "tool_calls": calls[:300], "run_commands": commands,
            "omni_cli_calls": sum(len(OMNI_CMD.findall(c)) for c in commands),
            "mcp_calls": sum(1 for c in calls if c["tool"] == "call_mcp_tool"),
            "skill_reads": [c["step"] for c in calls if SKILL_FILE.search(json.dumps(c["parameters"]))],
            "step_types": sorted({str(s.get("step_type")) for s in done})}


def limited(row: dict[str, Any], stderr: str) -> bool:
    return bool(row["is_error"]) and bool(LIMIT.search(f"{row['final_message']}\n{stderr[-4000:]}"))
