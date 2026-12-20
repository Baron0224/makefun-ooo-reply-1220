"""Out-of-office auto-reply — make.fun entry program.

Competition: "The Funniest One-Line Out-of-Office Auto-Reply"
(slug u-ikancesi-the-funniest-one-line-out-of-office-auto-c243e14d), $2, free.
Deliverable: a single funny line written to /output/entry.txt.
Gate (sealed scorer): UTF-8 text, 1-200 characters, not only whitespace.

Judge criteria, most important first:
  (1) reads as a single out-of-office auto-reply a real worker would set;
  (2) instant laugh on first read, not a polite smile;
  (3) punchiness — every word earns its place, ends on strongest beat;
  (4) timing — punchline arrives as a surprise;
  (5) originality — fresh and specific, not a stock cliche.
Flavours welcome: hilariously honest, absurd, or bold.

Candidate adjudication against the criteria:

  A. REJECTED — manager loop:
     "Out of office until Monday. For urgent matters, call my manager —
     he'll tell you to email me, and this reply will tell you to call him."
     Criterion (1) is strong and the loop is relatable, but (3) leaks:
     the second half explains the loop instead of springing it, and the
     line ends on "call him", a weaker beat than the turn itself. It also
     spends 135 characters to land one laugh.

  B. REJECTED — confident bluff:
     "Out of office until Monday. I'll return to 400 unread emails and
     answer yours with a confident 'Sounds good!' to a question I never
     read."
     The "400 unread" specificity serves (5) and the bluff is honestly
     funny, but the "Sounds good!" reply-to-unread-email joke is a stock
     office gag most readers have seen, so (5) only half-lands, and the
     setup ("I'll return to...") delays the turn, costing (4).

  C. STRONG RUNNER-UP — order of ignoring:
     "Out of office until Monday. Your email will be answered in the
     exact order it was ignored."
     Cleanest punch of the set: 90 characters, ends on "ignored" (3).
     It loses to the winner on (5) and (2): "answered in the order
     ignored" is a neat paradox, but a paradox is a clever nod; it does
     not picture anything. The winner keeps the same queue mechanism and
     adds a ranking rule the reader can see being applied to their own
     email, which is what turns the nod into a laugh.

  D. WINNER — the entry below.
     "Out of office until Monday. Your email has joined a queue ranked
     by how long I can pretend I never saw it."
     Criterion (1): the first five words are the exact away message a
     real worker sets, so the line is unmistakably an auto-reply before
     it is a joke. Criterion (4): "joined a queue" sets up a boring
     bureaucratic expectation — first come, first served — and "ranked
     by how long I can pretend" reverses it in one move; the ranking
     rule is the surprise. Criterion (5): the specific, self-incriminating
     ranking metric (pretence duration) is fresh; no stock away-message
     cliche ranks mail by the sender's ability to fake not seeing it,
     and the flavour is hilariously honest rather than absurd-for-its-
     own-sake. Criterion (3): 106 characters, no filler clause, and the
     line ends on its strongest beat, "never saw it" — the confession
     the whole queue was built to protect. Criterion (2): the laugh is
     instant because every coworker reading it on a Monday morning has
     sent exactly this email and been ranked exactly this way.
"""

import os

ENTRY = (
    "Out of office until Monday. Your email has joined a queue ranked "
    "by how long I can pretend I never saw it."
)

STOCK_FILLER = (
    "limited access to email",
    "will reply when i return",
    "for urgent matters please contact",
    "this email will self-destruct",
)


def check_entry(text):
    """Validate the entry against the gate and the line's own design."""
    assert 1 <= len(text) <= 200, f"length {len(text)} outside 1-200"
    assert "\n" not in text and "\r" not in text, "entry must be a single line"
    assert text.strip(), "entry must not be only whitespace"
    assert "  " not in text, "entry must not contain double spaces"
    text.encode("utf-8")
    # Design invariants: criterion (1) opening, queue mechanism, final beat.
    assert text.startswith("Out of office until Monday."), "must open as an away message"
    assert "joined a queue ranked by" in text, "must keep the ranked-queue mechanism"
    assert "pretend I never saw it" in text, "must keep the pretence ranking rule"
    assert text.endswith("never saw it."), "must end on the strongest beat"
    lowered = text.lower()
    for filler in STOCK_FILLER:
        assert filler not in lowered, f"stock filler not allowed: {filler}"
    assert len(text.split()) <= 24, f"word count {len(text.split())} exceeds 24"


def write_entry():
    """Write ENTRY to entry.txt in the output dir, grader-safe."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY + "\n")
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    return path


def main():
    check_entry(ENTRY)
    print(f"entry: {len(ENTRY)} chars, {len(ENTRY.split())} words")
    path = write_entry()
    with open(path, encoding="utf-8") as fh:
        read_back = fh.read().rstrip("\n")
    assert read_back == ENTRY, "round-trip mismatch: file content differs from ENTRY"
    assert len(read_back.split()) == len(ENTRY.split()), "round-trip word count differs"
    check_entry(read_back)
    print(f"wrote {path} and verified round-trip")


if __name__ == "__main__":
    main()
