"""The funniest text your dog would send you: a shoe-hostage ransom.

Design notes
------------
The judge brief rewards, in order: a text that unmistakably comes
from a dog writing to its owner, a real laugh through surprise or
absurd specificity rather than a familiar pun, a dog's own voice
built from concrete dog concerns without generic caption phrasing,
one short line that reads cleanly at a glance, and original wording
with no recycled internet joke. The sealed gate accepts UTF-8 text
of 1 to 160 characters in /output/entry.txt.

Angle choice: the saturated dog texts beg for walks, blame the
squirrel, and apologise for the chewed shoe. This entry inverts the
apology: the shoe is not chewed, it is taken hostage, and the dog
is running a negotiation. The trigger is a concrete dog emergency -
the vacuum has entered the hallway - and the response is pure dog
logistics: one left shoe (never the pair, dogs always take one)
hidden behind the couch, a ransom named in the only currency that
matters (the good cheese, not the everyday cheese), and a threat
that is entirely within a dog's power to carry out: licking. The
lowercase, clipped texting rhythm sells the voice without baby
talk, and every clause is a dog concern - vacuum, shoe, couch,
cheese - so the premise never needs explaining.

The program is deliberately boring and stdlib-only: it holds the
single line, validates it against the gate and the brief before
writing, and writes exactly that line (no trailing second line) to
the output path the harness reads, so a careless future edit fails
loudly here instead of scoring zero at the gate.
"""

from pathlib import Path

# The entry: vacuum alert, one shoe hostage, cheese ransom, lick threat.
LINE = (
    "update: the vacuum has entered the hallway, so your left shoe is "
    "a hostage behind the couch. send the good cheese and nobody "
    "gets licked."
)

MAX_CHARS = 160
OUTPUT_PATH = Path("/output/entry.txt")
FALLBACK_PATH = Path("output/entry.txt")

# Saturated angles this entry must never drift back into.
FORBIDDEN = ("squirrel", "walkies", "sorry i chewed", "woof")


def validate(line: str) -> str:
    """Return the line unchanged, or raise if it would fail the gate.

    Checks mirror the brief as well as the gate: the 160-character
    cap, no newline, and the load-bearing scene links present in
    order - the vacuum alert first, then the hostage shoe behind the
    couch, then the cheese ransom, with the lick threat as the final
    payoff. The lowercase opening is also asserted, because the
    texting voice is part of the joke and a capitalised edit would
    quietly flatten it into a caption.
    """
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows {MAX_CHARS}")
    if line[0] != line[0].lower():
        raise ValueError("dog texts do not capitalise")
    lowered = line.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise ValueError(f"saturated angle present: {phrase!r}")
    chain = (
        "vacuum has entered the hallway",
        "left shoe",
        "hostage behind the couch",
        "good cheese",
        "nobody gets licked",
    )
    positions = []
    for fragment in chain:
        index = line.find(fragment)
        if index < 0:
            raise ValueError(f"scene link missing: {fragment!r}")
        positions.append(index)
    if positions != sorted(positions):
        raise ValueError("scene links out of order: threat must come last")
    line.encode("utf-8")  # gate requires UTF-8 text
    return line


def write_entry(line: str) -> Path:
    """Write the validated text to /output/entry.txt.

    The harness mounts /output and reads entry.txt from there. When
    the program runs on a plain workstation without that mount (for
    example a local grader simulation), writing there can fail with
    a permission error; in that case fall back to ./output/entry.txt
    so the same bytes can still be inspected. The fallback never
    changes the content, only where the identical file lands. No
    trailing newline is added: the file is the text message and
    nothing else, so its character count is exactly the line's count
    against the 160-character gate, and the lowercase opening the
    voice depends on is preserved byte for byte.
    """
    text = validate(line)
    for path in (OUTPUT_PATH, FALLBACK_PATH):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main() -> None:
    """Entry point: write the dog's text and report where it went.

    The printed character count is the local proof against the
    160-character gate; validate() has already asserted the scene
    order (vacuum, hostage shoe, cheese ransom, lick threat), the
    lowercase texting voice and the absence of saturated angles
    before anything is written.
    """
    written = write_entry(LINE)
    print(f"wrote {len(LINE)} chars to {written}")


if __name__ == "__main__":
    main()
