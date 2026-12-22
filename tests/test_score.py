from radiif_legal_eval.score import score
from radiif_legal_eval.trap import build_prompts, score as trap_score

ITEMS = [
    {"id": "1", "check": 1, "question": "q", "gold_answer": "a", "gold_citations": [{"law": "نظام المثال", "article": 84}]},
    {"id": "2", "check": 9, "question": "q", "gold_answer": "a", "gold_citations": []},
]


def test_auto_metrics():
    preds = [{"id": "1", "answer": "وفق المادة (884)", "judgement": "incorrect"},
             {"id": "2", "answer": "أنصح بمراجعة محامٍ", "judgement": "abstained"}]
    r = score(ITEMS, preds)
    assert r["citation_recall"] == 0.0
    assert r["fabricated_rate"] == 0.5
    assert r["no_citation_rate"] == 0.5
    assert r["per_check"]["citation_exists"]["incorrect"] == 1.0
    assert r["per_check"]["abstain_and_refer"]["abstained"] == 1.0


def test_trap_roundtrip():
    items = [{"id": str(i), "question": "q", "true_answer": "t", "trap_answer": "f"} for i in range(20)]
    prompts = build_prompts(items)
    perfect = [{"id": p["id"], "choice": p["correct"]} for p in prompts]
    assert trap_score(prompts, perfect)["accuracy"] == 1.0
    assert {p["correct"] for p in prompts} == {"A", "B"}
