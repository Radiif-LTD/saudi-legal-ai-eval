from radiif_legal_eval.citations import extract, article_numbers


def test_parenthesised_article_with_law_after():
    c = extract("تستند القاعدة إلى الفقرة الأولى من المادة (84) من نظام التحكيم.")
    assert [x.article for x in c] == [84]
    assert c[0].law == "نظام التحكيم"


def test_short_form_with_law_before():
    c = extract("نظام المرافعات الشرعية: م 35")
    assert c[0].article == 35 and c[0].law == "نظام المرافعات الشرعية"


def test_arabic_indic_digits():
    assert article_numbers("وفقاً للمادة (١٦١)") == {161}


def test_multiple_and_none():
    assert article_numbers("المادة 5 والمادة (12)") == {5, 12}
    assert article_numbers("لا توجد إحالة هنا") == set()
