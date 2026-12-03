import json
import os
import random
import re
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from bench.symbols import definitions, innermost

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
RESULTS = Path(os.environ.get("BENCH_RESULTS", ROOT / "results"))
DATASETS = {"swe_lite": "czlll/SWE-bench_Lite", "loc_bench": "czlll/Loc-Bench_V1"}
SOURCE_EXT = {".py", ".pyx", ".pxd", ".pyi"}
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class Instance:
    instance_id: str
    repo: str
    base_commit: str
    problem_statement: str
    patch: str
    edit_functions: list[str]


@dataclass
class FilePatch:
    old_path: str | None
    new_path: str | None
    removed: set[int] = field(default_factory=set)
    insertions: list[tuple[int, int]] = field(default_factory=list)

    @property
    def path(self) -> str:
        return self.old_path or self.new_path or ""


@dataclass
class Gold:
    files: list[str]
    modules: list[str]
    functions: list[str]


def normalize_path(path: str) -> str:
    text = path.strip().replace("\\", "/")
    for prefix in ("a/", "b/"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    while text.startswith("./"):
        text = text[2:]
    return str(PurePosixPath(text))


def diff_path(text: str) -> str | None:
    value = text.split("\t")[0].strip()
    return None if value == "/dev/null" else normalize_path(value)


class PatchReader:
    def __init__(self) -> None:
        self.files: list[FilePatch] = []
        self.old = self.old_left = self.new_left = 0
        self.block: set[str] = set()
        self.start = 0
        self.hunks = 0

    def flush(self) -> None:
        # a pure insertion sits between old lines start-1 and start; replacements are covered by their removed lines
        if self.block == {"+"}:
            self.files[-1].insertions.append((self.start - 1, self.start))
        self.block = set()

    def hunk_line(self, line: str) -> None:
        tag = line[:1]
        if tag == "\\":
            return
        if tag in "+-" and tag and not self.block:
            self.start = self.old
        if tag == "-":
            self.block.add("-")
            self.files[-1].removed.add(self.old)
            self.old, self.old_left = self.old + 1, self.old_left - 1
        elif tag == "+":
            self.block.add("+")
            self.new_left -= 1
        else:
            self.flush()
            self.old, self.old_left, self.new_left = self.old + 1, self.old_left - 1, self.new_left - 1
        if self.old_left <= 0 and self.new_left <= 0:
            self.flush()

    def header_line(self, line: str) -> None:
        if git := re.match(r"^diff --git a/(.*) b/(.*)$", line):
            self.files.append(FilePatch(normalize_path(git.group(1)), normalize_path(git.group(2))))
            self.hunks = 0
        elif line.startswith("--- "):
            if not self.files or self.hunks:
                self.files.append(FilePatch(None, None))
                self.hunks = 0
            self.files[-1].old_path = diff_path(line[4:])
        elif line.startswith("+++ ") and self.files:
            self.files[-1].new_path = diff_path(line[4:])
        elif (match := HUNK.match(line)) and self.files:
            self.hunks += 1
            self.old_left, self.new_left = int(match.group(2) or 1), int(match.group(4) or 1)
            self.old = int(match.group(1)) + (1 if self.old_left == 0 else 0)

    def feed(self, line: str) -> None:
        if self.old_left > 0 or self.new_left > 0:
            self.hunk_line(line)
        else:
            self.header_line(line)


def parse_patch(patch: str) -> list[FilePatch]:
    reader = PatchReader()
    for line in patch.splitlines():
        reader.feed(line)
    if reader.files:
        reader.flush()
    return reader.files


def is_test_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    name = parts[-1] if parts else ""
    return ("tests" in parts[:-1] or name.startswith("test_") or name.endswith("_test.py")
            or name in {"conftest.py", "tests.py"})


def is_source(path: str) -> bool:
    return PurePosixPath(path).suffix in SOURCE_EXT and not is_test_path(path)


def touched_entities(fp: FilePatch, source: bytes) -> list[str]:
    defs = definitions(source)
    hits = [innermost(defs, line, line) for line in sorted(fp.removed)]
    hits += [innermost(defs, before, after) for before, after in fp.insertions if before >= 1]
    names: list[str] = []
    for hit in hits:
        if hit is not None and hit.name not in names:
            names.append(hit.name)
    return [f"{fp.path}:{name}" for name in names]


def gold_from_patch(patch: str, read: Callable[[str], bytes | None]) -> tuple[list[str], list[str]]:
    files: list[str] = []
    entities: list[str] = []
    for fp in parse_patch(patch):
        if not is_source(fp.path):
            continue
        if fp.path not in files:
            files.append(fp.path)
        source = read(fp.old_path) if fp.old_path else None
        if source is not None:
            entities += [e for e in touched_entities(fp, source) if e not in entities]
    return files, entities


def unique(items: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(items))


def strip_init(qualified: str) -> str:
    return qualified[: -len(".__init__")] if qualified.endswith(".__init__") else qualified


def levels(entities: list[str], files: list[str] | None = None) -> Gold:
    pairs = [(e.split(":")[0], e.split(":")[-1]) for e in entities]
    return Gold(
        files=unique(files if files is not None else [f for f, _ in pairs]),
        modules=unique(f"{f}:{q.split('.')[0]}" for f, q in pairs),
        functions=unique(f"{f}:{strip_init(q)}" for f, q in pairs),
    )


def official_gold(instance: Instance) -> Gold:
    return levels([normalize_path(e.split(":")[0]) + ":" + e.split(":")[-1] for e in instance.edit_functions])


def revision(dataset: str) -> str:
    pin = ROOT / "results" / dataset / "dataset_revision.txt"
    if pin.exists():
        return pin.read_text(encoding="utf-8").strip()
    from huggingface_hub import HfApi

    sha = str(HfApi().dataset_info(DATASETS[dataset]).sha)
    pin.parent.mkdir(parents=True, exist_ok=True)
    pin.write_text(sha + "\n", encoding="utf-8")
    return sha


def raw_rows(dataset: str) -> list[dict[str, Any]]:
    local = CACHE / "datasets" / f"{dataset}@{revision(dataset)}.jsonl"
    if not local.exists():
        os.environ.setdefault("HF_HOME", str(CACHE / "hf"))
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        from datasets import load_dataset

        rows: Any = load_dataset(DATASETS[dataset], split="test", revision=revision(dataset))
        local.parent.mkdir(parents=True, exist_ok=True)
        partial = local.with_suffix(".partial")
        partial.write_text("".join(json.dumps(dict(r), default=str) + "\n" for r in rows), encoding="utf-8")
        partial.replace(local)
    return [json.loads(line) for line in local.read_text(encoding="utf-8").splitlines() if line.strip()]


def load(dataset: str) -> list[Instance]:
    return [Instance(r["instance_id"], r["repo"], r["base_commit"], r["problem_statement"], r["patch"],
                     list(r["edit_functions"] or [])) for r in raw_rows(dataset)]


def sample(instances: list[Instance], limit: int | None, seed: int) -> list[Instance]:
    if limit is None or limit >= len(instances):
        return instances
    rng = random.Random(seed)
    groups: dict[str, list[Instance]] = defaultdict(list)
    for item in sorted(instances, key=lambda i: i.instance_id):
        groups[item.repo].append(item)
    for members in groups.values():
        rng.shuffle(members)
    exact = {repo: limit * len(m) / len(instances) for repo, m in groups.items()}
    quota = {repo: int(value) for repo, value in exact.items()}
    by_remainder = sorted(groups, key=lambda r: (quota[r] - exact[r], r))
    for repo in by_remainder[: limit - sum(quota.values())]:
        quota[repo] += 1
    picked = [i for repo, members in groups.items() for i in members[: quota[repo]]]
    return sorted(picked, key=lambda i: (i.repo, i.base_commit, i.instance_id))


def write_gold(path: Path, instance_id: str, files: list[str], entities: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as out:
        out.write(json.dumps({"instance_id": instance_id, "files": files, "entities": entities}) + "\n")


def read_gold(path: Path) -> dict[str, Gold]:
    if not path.exists():
        return {}
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {r["instance_id"]: levels(r["entities"], r["files"]) for r in rows}


def as_dict(instance: Instance) -> dict[str, Any]:
    return asdict(instance)
