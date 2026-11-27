"""The five fraction conversations and their keyless Telugu/English tutor."""

import re
import unicodedata
from fractions import Fraction


def compare(a, b):
    return {
        "kind": "compare", "operands": [a, b], "choices": [a, b],
        "answer": max((a, b), key=Fraction),
        "te": f"{a}, {b} లో ఏది పెద్దది? ఎందుకో చెప్పు.",
        "en": f"Which is bigger, {a} or {b}? Tell me why.",
    }


def addition(a, b, answer, distractors):
    return {
        "kind": "add", "operands": [a, b], "choices": [answer, *distractors],
        "answer": answer,
        "te": f"{a} కి {b} కలిపితే ఎంత? ఎందుకో చెప్పు.",
        "en": f"What is {a} plus {b}? Tell me why.",
    }


QUESTIONS = [
    dict(compare("1/3", "1/2"), id=1, check=compare("1/5", "1/4")),
    dict(compare("1/6", "1/4"), id=2, check=compare("1/8", "1/3")),
    dict(addition("1/2", "1/4", "3/4", ["2/6", "2/4"]), id=3,
         check=addition("1/2", "1/2", "1", ["2/4", "1/4"])),
    dict(compare("2/5", "2/3"), id=4, check=compare("3/8", "3/4")),
    dict(addition("1/3", "1/3", "2/3", ["2/6", "1/6"]), id=5,
         check=addition("1/4", "1/4", "1/2", ["2/8", "1/8"])),
]

NUMBERS = {
    1: "one|వన్|ఒకటి|ఒక|ఒక్క",
    2: "two|టూ|టు|రెండు",
    3: "three|త్రీ|మూడు",
    4: "four|ఫోర్|నాలుగు",
    5: "five|ఫైవ్|ఐదు",
    6: "six|సిక్స్|ఆరు",
    7: "seven|ఏడు",
    8: "eight|ఎయిట్|ఎనిమిది",
}
ORDINALS = {
    2: "halves|half|second|హాఫ్",
    3: "thirds?|థర్డ్",
    4: "fourths?|quarters?|ఫోర్త్|క్వార్టర్",
    5: "fifths?|ఫిఫ్త్",
    6: "sixths?|సిక్స్త్",
    8: "eighths?|ఎయిత్",
}
GENITIVE = {
    2: "రెండింట|రెండులో", 3: "మూడింట|మూడులో", 4: "నాలుగింట|నాలుగులో",
    5: "ఐదింట|ఐదులో", 6: "ఆరింట|ఆరులో", 8: "ఎనిమిదింట|ఎనిమిదిలో",
}


def normalized(text):
    text = unicodedata.normalize("NFKC", text.lower()).replace("-", " ")
    text = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in text)
    text = re.split(r"\bno wait\b|\bi mean\b|\bsorry\b|కాదు\s*కాదు|లేదు\s*లేదు", text)[-1]
    # Telugu vowel signs are not word characters in Python regex. Explicit
    # boundaries keep a short alias such as అర from matching a longer word.
    boundary = r"(?<![a-z\u0c00-\u0c7f])(?:{})(?![a-z\u0c00-\u0c7f])"
    for value, words in NUMBERS.items():
        text = re.sub(boundary.format(words), str(value), text)
    for den, words in GENITIVE.items():
        text = re.sub(rf"(?:{words})(?:ిలో|లో)?\s+(\d+)(?:\s+వంతు(?:లు)?)?", rf"\1/{den}", text)
    text = re.sub(r"(\d+)\s*(?:/|⁄|by|over|బై|బయ్)\s*(\d+)", r"\1/\2", text)
    for den, words in ORDINALS.items():
        text = re.sub(rf"(?<![/\d])(\d+)\s+(?:{words})(?![a-z])", rf"\1/{den}", text)
    for words, fraction in [
        ("ముప్పావు", "3/4"), ("half|a half|హాఫ్|సగం|అర|అర భాగం", "1/2"),
        ("a quarter|quarter|పావు", "1/4"), ("whole|మొత్తం రొట్టె|పూర్తి రొట్టె", "1"),
    ]:
        text = re.sub(boundary.format(words), fraction, text)
    return text


def equivalent(left, right):
    try:
        return Fraction(left) == Fraction(right)
    except (ValueError, ZeroDivisionError, TypeError):
        return False


def chosen_answer(text, item):
    clause = re.split(r"\bbecause\b|\bsince\b|ఎందుకంటే|ఎందువల్ల", text)[0]
    if item["kind"] == "add":
        clause = re.split(r"\bequals?\b|\bgives?\b|\bis\b|=", clause)[-1]
        numbers = re.findall(r"(?<![/\d])(?:\d+/\d+|1)(?![/\d])", clause)
        return numbers[-1] if numbers else None
    numbers = [m for m in re.finditer(r"\d+/\d+", clause) if m.group() in item["choices"]]
    if not numbers:
        return None
    choice = numbers[0].group()
    if "కంటే" in clause and len(numbers) > 1:
        # A కంటే B పెద్దది => B. B పెద్దది A కంటే => B.
        after = [m for m in numbers if m.start() > clause.index("కంటే")]
        if after:
            choice = after[0].group()
    if re.search(r"\b(?:is\s+)?smaller(?!\s+denominator)|less than|చిన్నది|తక్కువది", clause):
        choice = next(x for x in item["choices"] if x != choice)
    return choice


def reasoning(text, item, answer):
    wrong = not equivalent(answer, item["answer"])
    if item["kind"] == "compare":
        denominators = sorted(int(value.split("/")[1]) for value in item["operands"])
        low, high = denominators
        smaller_number = re.search(
            rf"(?<![/\d]){low}\s+(?:is\s+)?(?:less|smaller|lower)\s+than\s+{high}(?![/\d])"
            rf"|(?<![/\d]){low}\s+(?:is\s+)?(?:less|smaller|తక్కువ|చిన్నది)(?!\s+than)"
            rf"|(?<![/\d]){high}\s+కంటే\s+{low}\s+(?:చిన్న|తక్కువ)", text)
        large_den = re.search(
            r"(?:larger|greater|bigger|higher) denominator|denominator.{0,14}(?:bigger|larger|ఎక్కువ|పెద్ద)"
            r"|\d+\s+(?:is\s+)?(?:more|greater|larger|bigger|ఎక్కువ|పెద్ద)"
            r"|\d+\s+కంటే\s+\d+\s+(?:పెద్ద|ఎక్కువ)", text)
        if wrong and large_den:
            return "BIGGER_DENOMINATOR", "The student used the larger denominator to choose the larger fraction."
        smaller_den = re.search(
            r"smaller denominator|lower denominator|denominator.{0,20}(?:smaller|less|చిన్న|తక్కువ)"
            r"|(?:తక్కువ|చిన్న)\s*(?:denominator|హారం)|fewer (?:equal )?(?:pieces|parts|friends|people)"
            r"|(?:halves|quarters|thirds) are (?:larger|bigger) than"
            r"|(?:తక్కువ మందికి|తక్కువ భాగాలు|తక్కువ ముక్కలు)"
            r"|more (?:people|pieces|parts|friends).{0,35}smaller", text)
        if not wrong and (smaller_den or smaller_number):
            return "CORRECT", "The student linked fewer equal shares to a larger piece."
    else:
        a, b = item["operands"]
        top1, bottom1 = map(int, a.split("/"))
        top2, bottom2 = map(int, b.split("/"))
        across = f"{top1 + top2}/{bottom1 + bottom2}"
        if wrong and equivalent(answer, across):
            # An equivalent value alone (e.g. half) doesn't establish how it was formed.
            if answer == across or re.search(r"add.{0,30}(?:bottom|denominator)|హారాల.{0,12}కలిప", text):
                return "ADD_ACROSS", "The answer fits adding the numerators and denominators separately."
        same_parts = re.search(
            r"(?:same|common|keep the|same sized) (?:denominator|size|pieces|parts)"
            r"|(?:add|added|adding) (?:only )?(?:the )?(?:top|numerator)"
            r"|(?:denominator|హారం).{0,15}(?:మారదు|అలాగే|same)"
            r"|సమాన భాగాలు|ఒకే హారం|లవాల.{0,14}కలిప"
            r"|(?:1/2|2/4)\s*(?:is|equals|=|అంటే)\s*(?:1/2|2/4)"
            r"|(?:2 halves|2/2).{0,15}(?:make|form|equal).{0,8}1"
            r"|(?:2/4|2/2).{0,12}(?:simplif|reduce)"
            r"|(?:denominator|హారం).{0,10}(?:stays|remains)"
            r"|(?:1/2|2/4).{0,12}(?:అంటే|is|equals)\s+2\s+(?:quarter|పావు)", text)
        if not wrong and same_parts:
            return "CORRECT", "The student reasoned with equal-sized fractional parts."
    if not wrong:
        return "GUESS", "The answer matches. The explanation needs clarification."
    return "UNCLEAR", "The tutor could not identify the student's reasoning."


def guidance(item, tag):
    a, b = item["operands"]
    if item["kind"] == "compare":
        d1, d2 = [v.split("/")[1] for v in (a, b)]
        hint = (f"ఒకే సైజు రొట్టెలను {d1} మంది, {d2} మంది పంచుకుంటే, ఎవరికి పెద్ద ముక్క వస్తుంది?",
                f"Equal rotis go to {d1} friends and {d2} friends. Who gets a bigger piece?")
        link = (f"తక్కువ మందికి పంచితే ఒక్కో ముక్క పెద్దది. అందుకే {item['answer']} పెద్దది.",
                f"Fewer friends get larger pieces. So {item['answer']} is the larger fraction.")
    else:
        hint = (f"{a} రొట్టెకి {b} రొట్టె కలిపితే, ముందు కంటే ఎక్కువా తక్కువా?",
                f"Add {b} of a roti to {a}. Do you now have more or less than {a}?")
        link = (f"ఒకే పరిమాణం ముక్కలను లెక్కిద్దాం. {a} ఇంకా {b} కలిపితే {item['answer']}.",
                f"Count equal-sized pieces together. {a} plus {b} makes {item['answer']}.")
    prompts = {
        "GUESS": ("మంచిది! ఎందుకో చెప్పగలవా?", "Good answer! Can you tell me why?"),
        "UNCLEAR": ("మరోలా వివరిస్తావా?", "Can you explain that another way?"),
        "CORRECT": ("బాగా వివరించావు!", "You explained that well!"),
    }
    return prompts.get(tag, hint), link


def analyze(question_id, stage, transcript, confidence=None):
    if question_id < 1 or question_id > len(QUESTIONS):
        raise ValueError("Unknown question")
    item = QUESTIONS[question_id - 1]
    if stage == "check":
        item = item["check"]
    raw = transcript.strip()
    text = normalized(raw)
    answer = chosen_answer(text, item)
    tag = None
    summary = ""
    if not raw or (confidence is not None and 0 < confidence < 0.5):
        action = "retry"
    elif re.search(r"don't know|don’t know|do not know|తెలియదు", text) or (
        answer is None and not re.search(r"fraction|denominator|piece|roti|భాగం|రొట్టె|హారం", text)
    ):
        action = "hint"
    else:
        action = "confirm"
        tag, summary = reasoning(text, item, answer)
    followup, feedback = guidance(item, tag)
    if action == "retry":
        followup = ("సరిగ్గా వినిపించలేదు. కాస్త దగ్గరగా మళ్లీ చెప్పు.", "Please come a little closer and say that again.")
    spoken = " ".join(raw.split()[:12])
    readback_te = f"నువ్వు “{spoken}” అన్నావు. అదేనా?"
    readback_en = f"You said “{spoken}”. Is that right?"
    if action == "confirm" and re.search(r"[\u0c00-\u0c7f]", raw):
        readback_en = f"Did I hear {answer} correctly?" if answer else "Did I hear your explanation correctly?"
    english = raw if raw.isascii() else " ".join(filter(None, [f"Answer: {answer}." if answer else "", summary]))
    return {
        "action": action, "answer": answer, "tag": tag, "reason_summary_en": summary,
        "transcript_en": english, "readback_te": readback_te, "readback_en": readback_en,
        "followup_te": followup[0], "followup_en": followup[1],
        "feedback_te": feedback[0], "feedback_en": feedback[1], "passed": tag == "CORRECT",
    }
