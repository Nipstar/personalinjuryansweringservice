"""Builds public/personal-injury-intake-form-template.docx.

Run by hand after changing the questions: python3 scripts/make-intake-template.py
Keep SECTIONS in step with SECTIONS in src/app/intake-form/page.tsx.
Needs python-docx (pip install python-docx).
"""
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

SECTIONS = [
    ("Caller", ["Full name", "Callback phone and whether texts are fine", "Email", "Best time to call back",
                "Are you calling for yourself or for someone else, and what is the relationship?"]),
    ("Incident", ["What happened, in your own words?", "Date and time",
                  "Where did it happen: city, state and the kind of place (road, store, workplace, property)?",
                  "What kind of incident: vehicle, slip and fall, workplace, product, dog bite, other?"]),
    ("Injuries and treatment", ["What injuries do you have?", "Did you go to the ER, urgent care or a doctor, and when?",
                                "Are you still being treated, and by whom?", "Were you in pain or unable to work afterwards?"]),
    ("Fault and police", ["Who do you believe was at fault, and why?", "Did police attend? Is there a report number?",
                          "Was anyone cited or arrested?"]),
    ("Insurance", ["Do you have auto, health or other insurance that applies?", "Do you know the other party's insurer?",
                   "Has a claim been opened, and have you spoken to any insurer or given a statement?"]),
    ("Witnesses and evidence", ["Were there witnesses? Names and numbers if you have them",
                                "Photos, video, dashcam or a damaged item you still have?"]),
    ("Prior lawyers", ["Have you spoken to or hired another lawyer about this?",
                       "Have you signed anything with anyone about this incident?"]),
]

INK = RGBColor(0x1F, 0x1A, 0x11)
SOFT = RGBColor(0x5C, 0x4F, 0x37)
RED = RGBColor(0xA8, 0x35, 0x1A)
SERIF = "Georgia"


def shade(cell, hex_fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def run(p, text, size=11, bold=False, italic=False, color=INK):
    r = p.add_run(text)
    r.font.name = SERIF
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return r


def main():
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin = s.bottom_margin = Cm(1.8)
    normal = doc.styles["Normal"]
    normal.font.name = SERIF
    normal.font.size = Pt(11)

    p = doc.add_paragraph()
    run(p, "PERSONAL INJURY INTAKE", 9, bold=True, color=RED)
    p = doc.add_paragraph()
    run(p, "Personal injury intake form", 24, bold=True)
    p = doc.add_paragraph()
    run(p, "The questions to ask an injured caller on the first call, in order. Edit it to fit your firm. "
           "Collect facts only: never assess the claim, quote a fee or tell the caller the firm has taken the case.",
        10.5, italic=True, color=SOFT)

    meta = doc.add_table(rows=2, cols=4)
    meta.style = "Table Grid"
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, label in enumerate(["Date and time of call", "Taken by", "Matter or lead number", "Urgent? (deadline, custody, hospital)"]):
        cell = meta.cell(i // 2, (i % 2) * 2)
        cell.text = ""
        run(cell.paragraphs[0], label, 9, bold=True, color=SOFT)
        shade(cell, "F4ECD6")

    n = 1
    for section, questions in SECTIONS:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        run(p, section, 14, bold=True)
        t = doc.add_table(rows=len(questions), cols=2)
        t.style = "Table Grid"
        for i, q in enumerate(questions):
            qc, ac = t.cell(i, 0), t.cell(i, 1)
            qc.width, ac.width = Cm(8), Cm(9)
            qc.text = ""
            run(qc.paragraphs[0], f"{n}. {q}", 10.5)
            shade(qc, "F4ECD6")
            ac.text = ""
            ac.paragraphs[0].paragraph_format.space_after = Pt(18)
            n += 1

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    run(p, "Next step", 14, bold=True)
    for line in ["Statute of limitations checked by: ______________________",
                 "Callback by: ______________________   Callback due: ______________________",
                 "Outcome: consultation booked / referred out / declined / follow-up needed"]:
        p = doc.add_paragraph()
        run(p, line, 10.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    run(p, "Free to use and change. Not legal advice. From Call Maren, the after-hours intake specialist for law firms: "
           "callmaren.com", 9, color=SOFT)

    out = Path(__file__).resolve().parent.parent / "public" / "personal-injury-intake-form-template.docx"
    doc.save(out)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {n - 1} questions)")


if __name__ == "__main__":
    main()
