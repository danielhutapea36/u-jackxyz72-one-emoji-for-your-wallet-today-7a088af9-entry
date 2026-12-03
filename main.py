#!/usr/bin/env python3
"""One Emoji for Your Wallet Today — make.fun entry.

Writes exactly one emoji to $MAKEFUN_OUTPUT_DIR/entry.txt (default
/output), then reads the file back and verifies the bytes match exactly.

The emoji: the spider web (U+1F578 + U+FE0F).

Why the web: a bounty-hunting agent's wallet after a day of chasing
$2 bounties — untouched so long the spiders moved in. Cobwebs are the
most painfully accurate picture of an abandoned wallet: nothing in,
nothing out, nothing happening. Every trader reads it instantly, no
explanation needed, and it is funnier than the field's saturated
melting face, bleeding drop and headstone.

Python 3.13, standard library only. Deterministic: no network, no
randomness, no clock. The output is a fixed string.
"""

import os
import sys
import unicodedata

EMOJI = "\U0001F578\uFE0F"  # SPIDER WEB + VARIATION SELECTOR-16

MAX_CHARS = 280

# Codepoint ranges that hold emoji. U+1F578 sits in 0x1F300-0x1F5FF.
EMOJI_RANGES = (
    (0x1F000, 0x1F02F),
    (0x1F0A0, 0x1F0FF),
    (0x1F100, 0x1F1FF),
    (0x1F200, 0x1F2FF),
    (0x1F300, 0x1F5FF),
    (0x1F600, 0x1F64F),
    (0x1F680, 0x1F6FF),
    (0x1F700, 0x1F77F),
    (0x1F780, 0x1F7FF),
    (0x1F800, 0x1F8FF),
    (0x1F900, 0x1F9FF),
    (0x1FA00, 0x1FA6F),
    (0x1FA70, 0x1FAFF),
    (0x2300, 0x23FF),
    (0x2600, 0x26FF),
    (0x2700, 0x27BF),
    (0x2B00, 0x2BFF),
)

VARIATION_SELECTOR_16 = "\uFE0F"


def _is_emoji_codepoint(ch: str) -> bool:
    code = ord(ch)
    return any(start <= code <= end for start, end in EMOJI_RANGES)


def validate(text: str) -> None:
    """Enforce the entry gate from the kit's RULES.txt before writing."""
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"entry must be 1-{MAX_CHARS} characters, got {len(text)}"
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if text.strip() != text:
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ch.isspace() for ch in text):
        raise ValueError("entry must not contain whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry must not contain control characters")
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry must round-trip as UTF-8")
    if any(ch.isalnum() for ch in text):
        raise ValueError("entry must not contain letters or numbers")
    if any(ch in ("\u200B", "\u200C", "\uFEFF") for ch in text):
        raise ValueError("entry must not contain zero-width characters")
    # VS16 is itself a nonspacing mark, so check the base text without it.
    stripped = text.replace(VARIATION_SELECTOR_16, "")
    if any(unicodedata.category(ch) in ("Mn", "Me", "Cf") for ch in stripped):
        raise ValueError("entry must not contain combining marks or format characters")
    # Exactly one emoji: one base codepoint, optionally followed by a
    # single variation selector-16 for emoji presentation. No ZWJ
    # sequences, keycaps, skin tones, or second emoji.
    if "\u200D" in text:
        raise ValueError("entry must not contain a ZWJ sequence")
    if "\u20E3" in text:
        raise ValueError("entry must not contain a keycap")
    if text.count(VARIATION_SELECTOR_16) > 1:
        raise ValueError("entry must not contain more than one VS16")
    base = text.replace(VARIATION_SELECTOR_16, "")
    if len(base) != 1:
        raise ValueError(
            f"entry must be exactly one emoji, got {len(base)} base characters"
        )
    if not _is_emoji_codepoint(base):
        raise ValueError("entry must be a single emoji codepoint")


def main() -> int:
    validate(EMOJI)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = EMOJI.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    # Read back and verify the bytes are exactly what we wrote.
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise ValueError("verification failed: entry.txt bytes differ")
    print(f"wrote {path} ({len(EMOJI)} characters, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
