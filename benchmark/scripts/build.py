import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LENGTHS = ("short", "brief", "medium", "long", "extended")
SPLITS = ("train", "validation", "test")
MEMORY_SCENARIO = "sc-047"
MEMORY_IDS = frozenset(f"case-{n:03}" for n in range(231,236))

def memory_contrasts() -> dict[str, dict]:
    path = ROOT / "source" / "memory-contrast.jsonl"
    items = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    indexed = {item["id"]: item for item in items}
    fields = {"id", "prompt", "decision", "must", "must_not", "rationale"}
    if len(items) != len(MEMORY_IDS) or set(indexed) != MEMORY_IDS or any(set(i) != fields for i in items):
        raise ValueError("Invalid memory contrast source")
    return indexed

SAME_SPLIT_GROUPS = (
    ("sc-019", "sc-059"),
    ("sc-010", "sc-045"),
    ("sc-008", "sc-020"),
    ("sc-016", "sc-049"),
    ("sc-001", "sc-011", "sc-021", "sc-031", "sc-032", "sc-060"),
)

TEMPLATES = {
    "brief": (
        "Current state: {context}\n\n"
        "One detail to note: {twist}\n\n"
        "What I need: {task} Give the immediate next step or state the result. Keep your reply concise."
    ),
    "medium": (
        "I need to close out this {domain} task and could use your help picking it up from the current notes.\n\n"
        "Background: {context}\n\n"
        "Note: {twist}\n\n"
        "Request: {task}\n\n"
        "Please base your response only on the details included here, and keep your reply practical and direct so I can act on it right away."
    ),
    "long": (
        "I'm handing you one item from a larger {domain} workflow so we can keep the rest of the project moving without reopening earlier threads. "
        "You don't need to redesign the broader workflow for this handoff.\n\n"
        "Current handoff notes: {context}\n\n"
        "Additional context: {twist}\n\n"
        "My request is: {task}\n\n"
        "Please treat this message as the full set of available notes for this item—there is no separate project document or external thread to open. "
        "Walk through your response clearly enough that someone picking up the thread later can follow which details and constraints drove your answer."
    ),
    "extended": (
        "Here is the handoff for this {domain} task. The broader project has several parallel workstreams and recurring check-ins, "
        "but this message covers only the single item described below. We are trying to keep each handoff self-contained so that whoever picks up the item "
        "can respond directly without digging through earlier chat logs or separate tracking documents.\n\n"
        "Current state: {context}\n\n"
        "Additional note from the handoff: {twist}\n\n"
        "What I need from you now: {task}\n\n"
        "When you reply, lay out your response clearly for the rest of the team to read as a standalone update. "
        "Ground your answer in the specific facts provided above, explain any practical next step or status summary directly, "
        "and assume you have all the context that is currently available for this item—there is no separate project document, ticket, or external workspace attachment to open."
    ),
}


def split_items(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(";;") if item.strip()]


def format_jsonl(rows: list[dict]) -> str:
    return "".join(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n" for x in rows)


def frozen_splits() -> dict[int, str]:
    raw = json.loads((ROOT / "source" / "splits.json").read_text(encoding="utf-8"))
    if set(raw) != {f"sc-{i:03}" for i in range(1, 61)} or set(raw.values()) != set(SPLITS):
        raise ValueError("Invalid frozen split map")
    return {i: raw[f"sc-{i+1:03}"] for i in range(60)}


def render_artifacts() -> dict[str, str]:
    fields = ("family", "decision", "domain", "task", "context", "twist", "must", "must_not", "rationale")
    scenes = [
        dict(zip(fields, line.split("|"), strict=True))
        for line in (ROOT / "source" / "scenarios.txt").read_text(encoding="utf-8-sig").splitlines()
        if line
    ]
    shorts = [
        line
        for line in (ROOT / "source" / "short-prompts.txt").read_text(encoding="utf-8-sig").splitlines()
        if line
    ]
    assert len(scenes) == len(shorts) == 60
    assert sorted(Counter(x["family"] for x in scenes).values()) == [10] * 6

    positions = frozen_splits()
    prefix = (ROOT / "source" / "prefix.txt").read_text(encoding="utf-8").strip()
    contrasts = memory_contrasts()
    prompts = {k: [] for k in SPLITS}
    keys = {k: [] for k in SPLITS}

    for j, x in enumerate(scenes):
        group = f"sc-{j + 1:03}"
        split = positions[j]
        must_items = split_items(x["must"])
        must_not_items = split_items(x["must_not"])
        for i, length in enumerate(LENGTHS, 1):
            ident = f"case-{j * 5 + i:03}"
            prompt = shorts[j] if length == "short" else TEMPLATES[length].format(**x)
            row = {
                "id": ident,
                "scenario_id": group,
                "split": split,
                "length_band": length,
                "language": "en",
                "prompt": prompt,
            }
            rule = {
                "id": ident,
                "scenario_id": group,
                "split": split,
                "family": x["family"],
                "decision": x["decision"],
                "must": must_items,
                "must_not": must_not_items,
                "rationale": x["rationale"],
            }
            if ident in MEMORY_IDS:
                if group != MEMORY_SCENARIO:
                    raise ValueError("Memory contrasts assigned to the wrong scenario")
                override = contrasts[ident]
                row["prompt"] = override["prompt"]
                rule.update({name: override[name] for name in ("decision", "must", "must_not", "rationale")})
            row["prompt"] = prefix + "\n\n" + row["prompt"]
            prompts[split].append(row)
            keys[split].append(rule)

    artifacts: dict[str, str] = {}
    for split in SPLITS:
        artifacts[f"data/{split}.jsonl"] = format_jsonl(prompts[split])
        artifacts[f"rubrics/{split}.jsonl"] = format_jsonl(keys[split])

    checksum_paths = sorted(p for p in artifacts if p.startswith("data/")) + sorted(
        p for p in artifacts if p.startswith("rubrics/")
    )
    artifacts["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(artifacts[p].encode('utf-8')).hexdigest()}  {p}\n" for p in checksum_paths
    )
    return artifacts


def build() -> None:
    for rel_path, content in render_artifacts().items():
        (ROOT / rel_path).write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
