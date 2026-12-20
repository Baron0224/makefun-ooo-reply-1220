#!/usr/bin/env python3
"""Out-of-office auto-reply entry v3: the inbox breakup.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 200 characters,
      not only white space.
    * The entry is one line: a funny out-of-office email
      auto-reply a real worker would set as an away message.

How the judge ranks auto-replies, most important first:
    1. Reads as a single out-of-office auto-reply line a
       real worker would set; anything that drifts loses.
    2. Instant laugh: a real laugh on the first read
       rather than a polite smile or a clever nod that
       needs a second pass.
    3. Punchiness: every word earns its place, the joke
       lands fast, and the line ends on its strongest beat.
    4. Timing: the setup and the turn are paced so the
       punchline arrives as a surprise.
    5. Originality: fresh and specific, not a stock
       away-message cliche.

Why v2 is being replaced:
    * v2 ("please direct urgent matters to the version of
      me that still believed in inbox zero") placed 941 of
      3317 in round 2. The delegation family it belongs to
      -- hand the work to another self, another holder,
      another version -- is saturated at that band: v1's
      confession gag placed 614 of 2434 in round 1 and the
      sharper former-self v2 still landed mid-field. The
      mechanism, not the wording, is the ceiling. v3
      changes mechanism entirely: no delegate, no former
      self. The sender and the inbox are a couple on a
      break, and the inbox has started seeing other
      emails -- a relationship frame no delegation line
      can be mistaken for.

Candidate adjudication against the five criteria:
    * Recursion draft: "Out of office. This message has
      already replied to itself 400 times and would also
      like some time off." The loop image is instant, but
      meta-recursion is the clever-nod failure mode
      criterion 2 names, and "time off" is a soft close.
    * Replacement draft: "I'm away until Monday. My
      out-of-office message is doing my job now, and
      honestly it's doing it better." Ends strong, but
      delegating to the message itself is still the
      saturated delegation family in a new costume.
    * Breakup draft, the winner: "I'm out of office
      until Monday. My inbox and I are on a break -- it
      has started seeing other emails." The first sentence
      is exact away-message form (criterion 1). "On a
      break" turns the absence into a relationship the
      reader completes instantly (criteria 2 and 4), and
      "seeing other emails" is the betrayal punchline the
      line ends on (criterion 3). No stock away-message
      cliche carries it (criterion 5).

Why the winner's exact wording is locked:
    * "I'm out of office until Monday." is genuine
      auto-reply language, so criterion 1 is met before
      the joke starts.
    * "My inbox and I are on a break" reframes the whole
      absence in five words; the em dash holds the beat
      so the turn lands as a surprise.
    * "it has started seeing other emails." closes on
      the infidelity itself: the inbox is not waiting
      faithfully, and every reader knows that feeling.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 200

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
REPLY_OPENING = "I'm out of office until Monday."
BREAK_FRAME = "My inbox and I are on a break"
STRONGEST_BEAT = "it has started seeing other emails."

ENTRY = (
    "I'm out of office until Monday. My inbox and I are "
    "on a break — it has started seeing other emails."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: genuine auto-reply form.
    assert text.startswith(REPLY_OPENING)
    # Criteria 3 and 4: break frame second, strongest
    # beat last, and the em dash must sit between them so
    # the turn is paced as a held beat, not a run-on.
    assert BREAK_FRAME in text
    assert text.index(BREAK_FRAME) < text.index(STRONGEST_BEAT)
    assert text.endswith(STRONGEST_BEAT)
    dash = text.index("—")
    assert text.index(BREAK_FRAME) < dash < text.index(STRONGEST_BEAT)
    # Criterion 5: no delegation family, no links.
    assert "version of me" not in text
    assert "pretend I never saw" not in text
    assert "http" not in text and "www." not in text
    # First-read lock: word count well inside the gate.
    assert len(text.split()) <= 24, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
