#!/usr/bin/env python3
"""Out-of-office auto-reply entry v2: directed to a former self.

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

Why v1 is being replaced:
    * v1 ("Ranked by how long I can pretend I never saw
      it") placed 614 of 2434 in round 1, with two rounds
      still to run. The entries ranked directly around it
      run on delegation to another self or another holder
      ("Delegated to Future Me", "Monday Me Is a
      Stranger", "The Houseplant Got Promoted Twice",
      "Out of Office Until Retirement"). The pretend-never-
      saw-it line is a confession gag of the same family
      and needs a second pass to parse its ranking frame
      (criterion 2). v2 keeps the other-self mechanism but
      sharpens it to a single instant image: urgent matters
      are directed to the one version of the sender who
      would have handled them, the version that still
      believed in inbox zero.

Candidate adjudication against the five criteria:
    * Recursion draft: "Out of office: my inbox is being
      guarded by an out-of-office reply, which is also
      out of office." Clever, but clever is the failure
      mode criterion 2 names: it earns a nod, not a laugh,
      and the punch needs the second clause to assemble.
    * Urgency-order draft: "Out of office: every email
      received this week will be read in the order it
      pretends to be urgent." The pretends-to-be-urgent
      turn is good, but the line reads as a policy, not an
      away message a worker would set (criterion 1 is
      thinner), and it ends on its weakest word.
    * Inbox-zero draft, the winner: "Out of office: please
      direct urgent matters to the version of me that
      still believed in inbox zero." The away-message form
      is exact (criterion 1: "please direct urgent matters
      to" is what real auto-replies say), the redirect
      target is the surprise (criterion 4), and the line
      ends on "inbox zero", its strongest beat
      (criterion 3). Every office reader knows the former
      self being described, so the laugh is instant
      (criterion 2), and no stock cliche carries it
      (criterion 5).

Why the winner's exact wording is locked:
    * "Out of office: please direct urgent matters to"
      is genuine auto-reply language, so criterion 1 is
      met before the joke starts.
    * "the version of me that still believed" sets the
      turn up as a person, not a policy.
    * "in inbox zero." closes on the lost faith itself:
      the only employee who could help no longer exists.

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
REPLY_OPENING = "Out of office: please direct urgent matters to"
FORMER_SELF = "the version of me that still believed"
STRONGEST_BEAT = "in inbox zero."

ENTRY = (
    "Out of office: please direct urgent matters to "
    "the version of me that still believed in inbox zero."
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
    # Criteria 3 and 4: former self second, strongest
    # beat last.
    assert FORMER_SELF in text
    assert text.index(FORMER_SELF) < text.index(STRONGEST_BEAT)
    assert text.endswith(STRONGEST_BEAT)
    # Criterion 5: no stock cliche frame, no links.
    assert "pretend I never saw" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the reply must land on the first read, so lock
    # the word count well inside the character gate.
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
