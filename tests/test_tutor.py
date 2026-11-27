import pytest

from backend.tutor import QUESTIONS, analyze, normalized


@pytest.mark.parametrize(("spoken", "expected"), [
    ("one by three", "1/3"), ("one-third", "1/3"), ("వన్ బై త్రీ", "1/3"),
    ("మూడింట ఒక వంతు", "1/3"), ("హాఫ్", "1/2"), ("అర", "1/2"),
    ("పావు", "1/4"), ("ముప్పావు", "3/4"), ("౧ / ౨", "1/2"),
    ("three quarters", "3/4"), ("two thirds", "2/3"),
])
def test_spoken_forms(spoken, expected):
    assert normalized(spoken) == expected


@pytest.mark.parametrize(("spoken", "answer", "tag"), [
    ("One-third పెద్దది, because three ఎక్కువ.", "1/3", "BIGGER_DENOMINATOR"),
    ("half is bigger because fewer friends share the roti", "1/2", "CORRECT"),
    ("half because I like it", "1/2", "GUESS"),
    ("1/2 కంటే 1/3 పెద్దది ఎందుకంటే మూడు ఎక్కువ", "1/3", "BIGGER_DENOMINATOR"),
    ("1/2 కంటే 1/3 చిన్నది", "1/2", "GUESS"),
    ("1/3 is smaller than 1/2", "1/2", "GUESS"),
    ("one third, no wait, one half", "1/2", "GUESS"),
    ("one third కాదు కాదు half", "1/2", "GUESS"),
    ("one third because it just is", "1/3", "UNCLEAR"),
    ("half has a smaller denominator", "1/2", "CORRECT"),
    ("half because two is smaller than three", "1/2", "CORRECT"),
    ("సగం ఎందుకంటే మూడు కంటే రెండు తక్కువ", "1/2", "CORRECT"),
])
def test_comparison(spoken, answer, tag):
    event = analyze(1, "main", spoken, 0)
    assert (event["answer"], event["tag"], event["action"]) == (answer, tag, "confirm")


@pytest.mark.parametrize(("question", "stage", "spoken", "tag"), [
    (3, "main", "two by six", "ADD_ACROSS"),
    (3, "check", "two by four because I added the denominators", "ADD_ACROSS"),
    (5, "main", "two thirds because we keep the denominator", "CORRECT"),
    (5, "check", "two quarters because I added the numerators", "CORRECT"),
    (1, "check", "quarter because fewer equal parts means a bigger piece", "CORRECT"),
    (4, "check", "three quarters", "GUESS"),
])
def test_main_and_transfer_checks(question, stage, spoken, tag):
    event = analyze(question, stage, spoken)
    assert event["tag"] == tag
    assert event["passed"] == (tag == "CORRECT")


@pytest.mark.parametrize(("spoken", "confidence", "action"), [
    ("half", 0.3, "retry"), ("", 1, "retry"), ("తెలియదు", 1, "hint"),
    ("we played cricket", 0, "hint"),
])
def test_unheard_or_off_topic_has_no_tag(spoken, confidence, action):
    event = analyze(1, "main", spoken, confidence)
    assert (event["action"], event["tag"]) == (action, None)


def test_questions_and_checks_have_captions_and_tappable_answers():
    for entry in QUESTIONS:
        for item in (entry, entry["check"]):
            assert item["answer"] in item["choices"]
            assert len(item["te"].split()) < 20 and len(item["en"].split()) < 20
