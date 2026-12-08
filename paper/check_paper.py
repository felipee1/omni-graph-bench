import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
SOURCES = [ROOT / "PAPER_INDEX.md", *sorted((PAPER / "tables").glob("*.tex")), ROOT / "reports" / "EXP1_SWE_LITE_REPORT.md",
           ROOT / "results" / "arena" / "track1_report.md", ROOT / "results" / "code_stale" / "report.md",
           ROOT / "results" / "polyglot" / "phase1_audit.md", ROOT / "results" / "polyglot" / "phase2_report.md",
           ROOT / "results" / "realworld" / "report.md", ROOT / "results" / "paper_matrix" / "report.md",
           ROOT / "results" / "paper_matrix" / "SMOKE.md", ROOT / "PREREGISTRATION_PAPER_MATRIX.md",
           ROOT / "PREREGISTRATION_ARENA.md", ROOT / "PREREGISTRATION_CODE_STALE.md",
           ROOT.parent / "omni-graph-v2" / "docs" / "ARCHITECTURE.md"]
DERIVED = {
    "Haiku C6 vs C3 total": (44, 609802, 1086244), "Haiku C6 vs C0 total": (31, 609802, 878861),
    "Haiku C6 vs C0 non-cached": (22, 51023, 65605), "Haiku case 2 C6 vs C3 mean": (62, 889314, 2310287),
    "Haiku case 2 C6 vs C3 median": (74, 599227, 2348404), "Haiku case 2 C6 vs C0 median": (62, 599227, 1582555),
    "Sonnet case 2 C6 vs C0 median": (27, 484699, 666415), "Agy case 2 C6 vs C0 median": (21, 2817549, 3569076),
    "Haiku C3 vs C6 total": (78, 1086244, 609802), "Sonnet C6 vs C3 total": (10, 319933, 356521),
    "Agy C3 vs C0 turns": (22, 26.6, 34.3), "Agy C6 vs C0 turns": (24, 26.1, 34.3),
    "Track 1 C6 vs C3": (20, 46832, 58475), "Track 1 C6 vs C0": (23, 46832, 37939),
    "Track 1 C3 vs C0": (54, 58475, 37939), "Track 1 C1 vs C0": (170, 102329, 37939),
    "Smoke agy skill": (25, 330631, 442132), "Smoke haiku skill": (32, 226544, 331460),
    "Smoke sonnet skill": (5, 139423, 146515), "Smoke agy reads": (60, 6, 15),
}
NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)*")


def numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in NUMBER.findall(text.replace("{,}", ","))}


def body(tex: str) -> str:
    tex = re.sub(r"\\begin\{CCSXML\}.*?\\end\{CCSXML\}", "", tex, flags=re.S)
    tex = re.sub(r"(?m)(?<!\\)%.*$", "", tex)
    tex = re.sub(r"\\(?:cite|ref|label|input|includegraphics|ccsdesc|documentclass|url)(?:\[[^\]]*\])?\{[^}]*\}", "", tex)
    return re.sub(r"\\(?:begin|end)\{[^}]*\}", "", tex)


def main() -> None:
    tex = (PAPER / "main.tex").read_text(encoding="utf-8")
    bib = (PAPER / "references.bib").read_text(encoding="utf-8")
    imported = re.findall(r"\\(?:input|includegraphics)(?:\[[^\]]*\])?\{([^}]+)\}", tex)
    missing = [p for p in imported if not (PAPER / p).is_file()]
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs = set(re.findall(r"\\ref\{([^}]+)\}", tex))
    cites = {k.strip() for group in re.findall(r"\\cite\{([^}]+)\}", tex) for k in group.split(",")}
    keys = set(re.findall(r"@\w+\{([^,]+),", bib))
    assert not missing, f"missing files: {missing}"
    assert refs <= labels, f"undefined refs: {refs - labels}"
    assert cites <= keys, f"undefined citations: {cites - keys}"
    assert len(re.findall(r"@\w+\{", bib)) == len(keys), "duplicate bib keys"
    corpus = set().union(*(numbers(p.read_text(encoding="utf-8")) for p in SOURCES))
    for name, (printed, new, old) in DERIVED.items():
        assert round(abs(100 * (new - old) / old)) == printed, (name, 100 * (new - old) / old)
    derived = {str(v[0]) for v in DERIVED.values()}
    ungrounded = sorted(numbers(body(tex)) - corpus - derived, key=lambda n: float(n.split(".")[0]))
    assert not ungrounded, f"numbers not found in any source: {ungrounded}"
    print(f"files {len(imported)} ok, refs {len(refs)}/{len(labels)} ok, "
          f"citations {len(cites)} ok (unused bib keys: {sorted(keys - cites) or 'none'}), "
          f"{len(numbers(body(tex)))} distinct numbers grounded, {len(DERIVED)} derived percentages recomputed")


if __name__ == "__main__":
    main()
