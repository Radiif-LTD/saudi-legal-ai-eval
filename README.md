# Saudi Legal AI Eval

**Open toolkit for testing legal AI models against Saudi law before launch.** Built by [Radiif](https://radiif.com), which reviews Arabic AI data with legal and medical specialists.

[العربية](README.ar.md)

## What it does

- **10 checks** for Saudi legal answers: citation accuracy, Saudi jurisdiction, current law, deadlines, competent court, abstaining, privacy and more ([CHECKS.md](CHECKS.md)).
- **Citation extractor** for Arabic legal text: finds article numbers and law names in forms like `المادة (84) من نظام التحكيم` or `م 35`, including Arabic-Indic digits.
- **Scorer** that reports citation recall, fabricated-article rate and no-citation rate automatically, plus per-check human error rates (incorrect, misgrounded, abstained).
- **Citation-trap test**: the model sees a correct answer and a near copy with a wrong article number, and must pick the correct one.

## Quick start

```bash
pip install -e .
python -m radiif_legal_eval.score examples/items.example.jsonl examples/predictions.example.jsonl
python -m radiif_legal_eval.trap prompts your_trap_items.jsonl > prompts.jsonl
python -m radiif_legal_eval.trap score prompts.jsonl model_choices.jsonl
```

Item format: [schema/item.schema.json](schema/item.schema.json). The files in `examples/` show the format only; they are not legal content.

## Data

Test sets reviewed by Saudi legal specialists are released separately on Hugging Face under [RADIIF-LTD](https://huggingface.co/RADIIF-LTD), each with a dataset card that states how it was built and reviewed.

## Need a private test set?

Radiif builds Saudi legal and medical test sets reviewed by licensed specialists, and reports error rates per check. [Contact us](https://radiif.com/contact?lang=en).

## License

Code: Apache-2.0. See [LICENSE](LICENSE).
