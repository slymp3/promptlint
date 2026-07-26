from promptlint import lint


def test_short_prompt_flagged():
    report = lint("write something")
    assert report.score < 100
    assert any(f.rule == "length" for f in report.findings)


def test_good_prompt_scores_high():
    good = (
        "You are a technical writer. Write a 200-word blog post about the "
        "benefits of unit testing, for a junior developer audience. "
        "Format the output in markdown with a heading and 3 bullet points. "
        "For example: 'Unit tests catch regressions before deploy.'"
    )
    report = lint(good)
    assert report.score >= 80


def test_vague_language_detected():
    report = lint("just do something with the stuff, kind of make it good, whatever works basically")
    assert any(f.rule == "vague_language" for f in report.findings)


def test_multiple_questions_detected():
    report = lint(
        "Can you help me write this? Should it be long? What tone should I use? "
        "Do you think markdown is better?"
    )
    assert any(f.rule == "multiple_questions" for f in report.findings)
