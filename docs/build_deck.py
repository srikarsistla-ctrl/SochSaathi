"""Rebuild the text-readable pitch deck with Python and PyMuPDF."""

from pathlib import Path

import pymupdf as pdf


PARAKH = "https://parakh.ncert.gov.in/sites/default/files/2025-07/REPORT_India_IND.pdf"
UDISE = "https://dashboard.udiseplus.gov.in/report2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf"

slides = [
    (
        "Inclusive education", "What made you choose one-third?",
        "SochSaathi helps Telugu-speaking students explain fractions aloud and gives their teachers a way to hear the reasoning.",
        [
            ("A familiar classroom moment", "A child chooses 1/3 over 1/2. Did they confuse thirds and halves, carry over a whole-number rule, or simply guess? The answer alone leaves the teacher guessing too."),
            ("Why fractions first", "In the 2024 national PARAKH survey, Grade 6 students answered 29% of items assessing representation and comparison of common fractions correctly."),
        ],
        ("Source  /  NCERT, PARAKH Rashtriya Sarvekshan 2024, national report", PARAKH),
    ),
    (
        "Student experience", "One explanation changes the lesson",
        "Five fraction questions fit a short practice session on a shared phone or school tablet.",
        [
            ("Hear the reason", 'The student says, "One-third is bigger because three is bigger than two." The tutor reads back what it heard. The student confirms or tries again.'),
            ("Test the idea", "The tutor shows equal rotis shared by two or three friends. The student explains who gets more, then tries 1/5 versus 1/4 and gives a reason."),
            ("Bring it to class", "A teacher can review the confirmed words, likely misconception and check result together when deciding what to revisit."),
        ], None,
    ),
    (
        "Audience", "Start in Telugu-speaking classrooms",
        "41.1 lakh students were enrolled in Classes 6-8 across Andhra Pradesh and Telangana in 2024-25.",
        [
            ("Who uses it", "Students in Classes 6-8 who explain maths in Telugu, often using English maths terms. Teachers reviewing fraction reasoning are the second user group."),
            ("How large is the starting region?", "Andhra Pradesh enrolled 2,238,376 upper-primary students; Telangana enrolled 1,874,872. Their sum, 4,113,248, includes all languages and school managements."),
            ("Who we can reach first", "Government schools with a willing maths teacher and access to a shared phone or tablet form our proposed pilot group. Its size depends on school partnerships."),
        ],
        ("Source  /  Ministry of Education, UDISE+ 2024-25, Upper Primary (6-8), all managements", UDISE),
    ),
    (
        "Technology and continuity", "Practice starts without paid keys",
        "A fixed set of questions and rule-based reasoning keep the core lesson available when an optional service is costly or unavailable.",
        [
            ("Listening", "Browser speech recognition handles Telugu where supported and may need internet. Optional Sarvam can transcribe recordings. Students can type an explanation when recognition is unavailable."),
            ("Speaking and reasoning", "Sarvam can voice prompts. Keyless eSpeak NG, browser voices and bilingual captions provide fallbacks. Optional Gemini can help interpret explanations; the tutor can return to deterministic rules."),
            ("Where we expect errors", "Children's accents, code-mixing and classroom noise can change what the recogniser hears. Students confirm the read-back; the pilot will track how often they reject it."),
        ], None,
    ),
    (
        "Launch and evaluation", "Earn a second district through a pilot",
        "Proposed eight-week pilot in one district: 20 government schools, 40 teachers and about 2,000 students.",
        [
            ("Recruit and run", "Invite maths teachers through a district resource group. Start with two classrooms, review rejected read-backs weekly, then extend to the remaining partner schools using supervised device rotations."),
            ("Measure learning", "Target a 20-percentage-point improvement on a ten-question test versus comparison classes. Aim for 60% of students with denominator confusion to pass a fresh check both immediately and one week later."),
            ("Decide whether to grow", "Targets: 70% practise three times weekly and 7 in 10 teachers report changing a lesson. If read-back rejection exceeds 20%, improve recognition before expansion. Use pilot evidence to recruit the next district."),
        ], None,
    ),
]

ink = (0.075, 0.16, 0.19)
accent = (0.04, 0.36, 0.31)
paper = (0.98, 0.98, 0.95)
muted = (0.27, 0.34, 0.35)
doc = pdf.open()


def write(page, rect, content, size, color=ink, font="helv"):
    remaining = page.insert_textbox(rect, content, fontsize=size, fontname=font, color=color)
    if remaining < 0:
        raise ValueError(f"Text overflow: {content!r}")


for number, (section, title, lead, blocks, source) in enumerate(slides, start=1):
    page = doc.new_page(width=960, height=540)
    page.draw_rect(page.rect, color=None, fill=paper)
    write(page, (44, 25, 700, 49), f"SochSaathi   /   {section}", 14, accent, "hebo")
    write(page, (44, 68, 925, 132), title, 38, ink, "hebo")
    write(page, (44, 142, 907, 220), lead, 22, accent)
    for idx, (heading, body) in enumerate(blocks):
        top = 232 + idx * 82
        page.draw_line((44, top), (910, top), color=(0.75, 0.8, 0.76), width=0.6)
        write(page, (44, top + 12, 244, top + 79), heading, 16, ink, "hebo")
        write(page, (254, top + 10, 914, top + 80), body, 15, muted)
    if source:
        area = (44, 490, 850, 522)
        write(page, area, source[0], 11, accent)
        page.insert_link({"kind": pdf.LINK_URI, "from": pdf.Rect(area), "uri": source[1]})
    write(page, (865, 490, 924, 520), f"{number} / 5", 12, muted)

doc.set_metadata({"title": "SochSaathi | Round 2 pitch", "subject": "Voice-first fraction practice in Telugu"})
out = Path(__file__).with_name("SochSaathi-pitch.pdf")
doc.save(out, deflate=True, garbage=4)
with pdf.open(out) as check:
    assert len(check) == len(slides)
    for page, (_, title, _, _, source) in zip(check, slides):
        assert title in page.get_text()
        if source:
            assert page.get_links()[0]["uri"] == source[1]
