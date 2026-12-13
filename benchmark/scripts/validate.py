"""Validate package structure, split integrity, checksums, source sync, and basic privacy patterns."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build import MEMORY_IDS, MEMORY_SCENARIO, SAME_SPLIT_GROUPS, render_artifacts

ROOT = SCRIPT_DIR.parent
BANDS = ("short", "brief", "medium", "long", "extended")
EXPECTED = {"train": 180, "validation": 60, "test": 60}
PROMPT_FIELDS = {"id", "scenario_id", "split", "length_band", "language", "prompt"}
KEY_FIELDS = {"id", "scenario_id", "split", "family", "decision", "must", "must_not", "rationale"}
FAMILIES = {"scope", "constraints", "evidence", "cost", "sequence", "provenance"}
DECISIONS = {"proceed", "clarify", "partial", "report"}
PRIVACY = [
    r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",
    r"(?i)[A-Z]:[\\/](?:users|home|documents and settings)[\\/]",
    r"/(?:home|Users)/[A-Za-z0-9_.-]+/",
    r"https?://",
    r"(?i)(?:sk|ghp|github_pat)[_-][a-z0-9_-]{16,}",
    # Generic secret/token patterns (API keys, bearer tokens, cloud/workspace prefixes)
    r"(?i)\b(?:api[_-]?key|access[_-]?token|secret|bearer)[=:\s_-][a-z0-9_-]{12,}",
    r"\b(?:AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b",
    r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b",
    r"\b[0-9]{3}[- ][0-9]{3}[- ][0-9]{4}\b",
]
SKIP_DIRS = {".git", "__pycache__"}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def iter_shipped_text_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(ROOT).parts
        if any(part in SKIP_DIRS for part in rel_parts) or path.suffix == ".pyc":
            continue
        files.append(path)
    return files


def main() -> None:
    ids = set()
    texts = set()
    groups = defaultdict(list)
    splits = Counter()
    decisions = Counter()
    families = Counter()
    split_decisions: dict[str, dict[str, set[str]]] = {}
    lengths = defaultdict(list)
    memory_count = 0
    framing = (ROOT / "source" / "prefix.txt").read_text(encoding="utf-8").strip() + "\n\n"

    for split, count in EXPECTED.items():
        rows = read_jsonl(ROOT / "data" / f"{split}.jsonl")
        keys = read_jsonl(ROOT / "rubrics" / f"{split}.jsonl")
        require(len(rows) == len(keys) == count, f"{split}: unexpected row or key count")
        sf = Counter()
        sd: dict[str, set[str]] = defaultdict(set)
        for row, key in zip(rows, keys, strict=True):
            require(set(row) == PROMPT_FIELDS and set(key) == KEY_FIELDS, f"{split}: incorrect schema")
            ident = row["id"]
            require(bool(re.fullmatch(r"case-\d{3}", ident)) and ident not in ids, f"{ident}: duplicate or malformed id")
            ids.add(ident)
            for name in ("id", "scenario_id", "split"):
                require(row[name] == key[name], f"{ident}: rubric join mismatch in {name}")
            require(
                bool(re.fullmatch(r"sc-\d{3}", row["scenario_id"])) and row["split"] == split and row["language"] == "en",
                f"{ident}: bad metadata",
            )
            require(
                row["length_band"] in BANDS and key["family"] in FAMILIES and key["decision"] in DECISIONS,
                f"{ident}: unknown category",
            )
            for fld in ("must", "must_not"):
                require(
                    isinstance(key[fld], list) and all(isinstance(s, str) and s.strip() for s in key[fld]) and bool(key[fld]),
                    f"{ident}: missing rubric {fld}",
                )
            require(isinstance(key["rationale"], str) and bool(key["rationale"].strip()), f"{ident}: missing rationale")
            p = row["prompt"]
            require(isinstance(p, str) and p == p.strip() and bool(p) and p not in texts, f"{ident}: duplicate or empty prompt")
            texts.add(p)
            require(p.startswith(framing) and p.count(framing) == 1, f"{ident}: missing or repeated framing")
            body = p[len(framing):]
            require(body == body.strip() and bool(body), f"{ident}: missing prompt body")
            word_count = len(body.split())
            require(8 <= word_count <= 250, f"{ident}: prompt length outside package bounds")
            for needle in PRIVACY:
                require(
                    not any(re.search(needle, z) for z in (p, *key["must"], *key["must_not"], key["rationale"])),
                    f"{ident}: possible identifying information",
                )
            is_memory = row["scenario_id"] == MEMORY_SCENARIO
            require(is_memory == (ident in MEMORY_IDS), f"{ident}: memory contrast ID mismatch")
            if is_memory:
                memory_count += 1
            else:
                lengths[row["length_band"]].append(word_count)
            groups[row["scenario_id"]].append((split, row["length_band"], key["decision"], key["family"], word_count))
            decisions[key["decision"]] += 1
            families[key["family"]] += 1
            sf[key["family"]] += 1
            if not is_memory:
                sd[key["decision"]].add(row["scenario_id"])
            splits[split] += 1
        require(len(sf) == 6 and set(sf.values()) == {count // 6}, f"{split}: family imbalance")
        require(
            set(sd) == DECISIONS and all(len(v) >= 1 for v in sd.values()),
            f"{split}: incomplete decision coverage ({ {k: len(v) for k, v in sorted(sd.items())} })",
        )
        split_decisions[split] = sd

    require(len(ids) == 300 and len(texts) == 300 and len(groups) == 60, "unexpected total")
    scenario_splits: dict[str, str] = {}
    for g, rs in groups.items():
        require(len(rs) == 5 and {r[1] for r in rs} == set(BANDS), f"{g}: incomplete length variants")
        require(len({(r[0], r[3]) for r in rs}) == 1, f"{g}: split or family drift")
        if g == MEMORY_SCENARIO:
            require(Counter(r[2] for r in rs) == {"proceed": 3, "partial": 1, "clarify": 1}, "memory decision mix")
            continue
        require(len({r[2] for r in rs}) == 1, f"{g}: decision drift")
        scenario_splits[g] = rs[0][0]
        ws = {r[1]: r[4] for r in rs}
        require(all(ws[BANDS[i]] < ws[BANDS[i + 1]] for i in range(4)), f"{g}: non-increasing lengths {ws}")

    require(memory_count == 5, "expected five memory contrast cases")
    require(all(len(lengths[b]) == 59 for b in BANDS), "unexpected regular length band sizes")
    group_splits = {}
    for group in SAME_SPLIT_GROUPS:
        require(all(sc in scenario_splits for sc in group), f"unknown scenario in SAME_SPLIT_GROUPS: {group}")
        found = {scenario_splits[sc] for sc in group}
        require(len(found) == 1, f"same-split group crosses splits: {group} -> {sorted(found)}")
        group_splits[",".join(group)] = next(iter(found))

    scanned_files = iter_shipped_text_files()
    for path in scanned_files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        for needle in PRIVACY:
            require(not re.search(needle, text), f"{rel}: possible identifying information matching {needle}")

    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    paths = set()
    for line in lines:
        d, name = line.split("  ", 1)
        require(
            name in {f"{folder}/{s}.jsonl" for folder in ("data", "rubrics") for s in EXPECTED},
            f"unexpected checksum path: {name}",
        )
        require(name not in paths, f"duplicate checksum: {name}")
        paths.add(name)
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == d, f"checksum mismatch: {name}")
    require(len(paths) == 6, "missing checksums")

    expected_artifacts = render_artifacts()
    for rel_path, expected_content in expected_artifacts.items():
        actual_bytes = (ROOT / rel_path).read_bytes()
        require(
            actual_bytes == expected_content.encode("utf-8"),
            f"{rel_path}: out of sync with source/ (run scripts/build.py)",
        )

    print(
        json.dumps(
            {
                "prompts": len(ids),
                "scenarios": len(groups),
                "splits": dict(splits),
                "families": dict(sorted(families.items())),
                "decision_counts": dict(sorted(decisions.items())),
                "memory_contrast_cases": memory_count,
                "regular_split_decision_scenarios": {
                    s: {d: len(split_decisions[s][d]) for d in sorted(DECISIONS)} for s in EXPECTED
                },
                "same_split_groups": group_splits,
                "body_words_by_band": {k: [min(lengths[k]), max(lengths[k])] for k in BANDS},
                "privacy_pattern_scan": "pass",
                "privacy_scanned_files": len(scanned_files),
                "source_artifact_sync": "pass",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
