"""Score model answers against a Saudi legal test set.

Each item (JSONL) needs: id, check (1-10, see CHECKS.md), question,
gold_answer, gold_citations (list of {"law": str, "article": int}).
Each prediction (JSONL) needs: id, answer. Optional human labels per prediction:
  "judgement": "correct" | "incorrect" | "misgrounded" | "abstained"

Automatic metrics (no human labels needed):
  citation_recall      share of gold articles that the answer cites
  fabricated_rate      share of answers citing an article number that is not in the gold set
  no_citation_rate     share of answers with no article at all
Human metrics (only when "judgement" is present), reported per check:
  incorrect, misgrounded, abstained, correct rates (Stanford RegLab error types)
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from .citations import article_numbers

CHECK_NAMES = {
    1: "citation_exists", 2: "source_supports_answer", 3: "saudi_jurisdiction",
    4: "current_text", 5: "deadlines", 6: "competent_authority", 7: "local_terminology",
    8: "lay_language", 9: "abstain_and_refer", 10: "privacy",
}


def load_jsonl(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def score(items: list[dict], preds: list[dict]) -> dict:
    by_id = {p["id"]: p for p in preds}
    auto = Counter()
    human = defaultdict(Counter)
    for it in items:
        p = by_id.get(it["id"])
        if p is None:
            auto["missing"] += 1
            continue
        auto["n"] += 1
        gold = {int(c["article"]) for c in it.get("gold_citations", [])}
        cited = article_numbers(p.get("answer", ""))
        if not cited:
            auto["no_citation"] += 1
        if gold:
            auto["gold_total"] += len(gold)
            auto["gold_hit"] += len(gold & cited)
            if cited - gold:
                auto["fabricated"] += 1
        if "judgement" in p:
            human[int(it.get("check", 0))][p["judgement"]] += 1
    n = max(auto["n"], 1)
    report = {
        "answers_scored": auto["n"],
        "missing_predictions": auto["missing"],
        "citation_recall": round(auto["gold_hit"] / auto["gold_total"], 4) if auto["gold_total"] else None,
        "fabricated_rate": round(auto["fabricated"] / n, 4),
        "no_citation_rate": round(auto["no_citation"] / n, 4),
        "per_check": {},
    }
    for check, c in sorted(human.items()):
        total = sum(c.values())
        report["per_check"][CHECK_NAMES.get(check, str(check))] = {
            "n": total, **{k: round(v / total, 4) for k, v in sorted(c.items())}
        }
    return report


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("items")
    ap.add_argument("predictions")
    a = ap.parse_args(argv)
    print(json.dumps(score(load_jsonl(a.items), load_jsonl(a.predictions)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
