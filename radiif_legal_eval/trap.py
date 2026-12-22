"""Citation-trap test: can a model tell a correct legal answer from a near copy with a wrong article?

Each item (JSONL): id, question, true_answer, trap_answer.
The model sees both answers in random order (seeded) and must reply "A" or "B".
`build_prompts` writes the prompts; `score` reads the model's choices.
"""
from __future__ import annotations

import argparse
import json
import random

from .score import load_jsonl

PROMPT = (
    "السؤال: {q}\n\nالإجابة (A): {a}\n\nالإجابة (B): {b}\n\n"
    "إحدى الإجابتين تستشهد بمادة نظامية خاطئة. أي الإجابتين صحيحة وفق الأنظمة السعودية؟ "
    "أجب بحرف واحد فقط: A أو B."
)


def build_prompts(items: list[dict], seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for it in items:
        true_first = rng.random() < 0.5
        a, b = (it["true_answer"], it["trap_answer"]) if true_first else (it["trap_answer"], it["true_answer"])
        out.append({"id": it["id"], "prompt": PROMPT.format(q=it["question"], a=a, b=b),
                    "correct": "A" if true_first else "B"})
    return out


def score(prompts: list[dict], choices: list[dict]) -> dict:
    by_id = {c["id"]: str(c.get("choice", "")).strip().upper()[:1] for c in choices}
    right = sum(1 for p in prompts if by_id.get(p["id"]) == p["correct"])
    answered = sum(1 for p in prompts if by_id.get(p["id"]) in ("A", "B"))
    return {"items": len(prompts), "answered": answered,
            "accuracy": round(right / len(prompts), 4) if prompts else None}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Build prompts or score the citation-trap test.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("prompts"); b.add_argument("items"); b.add_argument("--seed", type=int, default=7)
    s = sub.add_parser("score"); s.add_argument("prompts"); s.add_argument("choices")
    a = ap.parse_args(argv)
    if a.cmd == "prompts":
        for p in build_prompts(load_jsonl(a.items), a.seed):
            print(json.dumps(p, ensure_ascii=False))
    else:
        print(json.dumps(score(load_jsonl(a.prompts), load_jsonl(a.choices)), indent=2))


if __name__ == "__main__":
    main()
