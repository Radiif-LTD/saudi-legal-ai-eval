"""Extract statute citations (law name + article number) from Arabic legal text.

Handles forms such as:
  "المادة (84) من نظام التحكيم"   "م 35"   "المادة ١٦١"   "نظام المرافعات الشرعية: م 35"
Arabic-Indic digits are normalised to ASCII.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_ARABIC_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

_ARTICLE = re.compile(
    r"(?:المادة|المواد|مادة|م\.?)\s*[\(\[]?\s*(\d{1,4})\s*[\)\]]?"
)
_LAW = re.compile(r"(نظام\s+[^\d\(\)،,.:؛\n]{2,60}?)(?=\s*(?:[:،,.؛\n]|$|المادة|م\s*\d|\())")


@dataclass(frozen=True)
class Citation:
    article: int
    law: str | None = None


def normalise(text: str) -> str:
    text = text.translate(_ARABIC_INDIC)
    text = re.sub(r"[ًٌٍَُِّْـ]", "", text)  # tashkeel and tatweel
    text = re.sub(r"[إأآ]", "ا", text)
    return re.sub(r"\s+", " ", text).strip()


def _clean_law(name: str) -> str:
    name = normalise(name)
    name = re.sub(r"\s+(?:الصادر|الصادره|رقم|بالمرسوم).*$", "", name)
    return name.strip(" :،,.")


def extract(text: str) -> list[Citation]:
    """Return citations in reading order. A law name applies to the articles near it."""
    text = normalise(text)
    laws = [(m.start(), _clean_law(m.group(1))) for m in _LAW.finditer(text)]
    out: list[Citation] = []
    for m in _ARTICLE.finditer(text):
        law = None
        if laws:
            # nearest law mention, preferring one after the article ("المادة 84 من نظام X")
            after = [l for l in laws if l[0] >= m.end() and l[0] - m.end() < 40]
            before = [l for l in laws if l[0] < m.start()]
            if after:
                law = after[0][1]
            elif before:
                law = before[-1][1]
        out.append(Citation(int(m.group(1)), law))
    return out


def article_numbers(text: str) -> set[int]:
    return {c.article for c in extract(text)}
