#!/usr/bin/env python3
"""AI Confession Booth entry.

Writes exactly one sentence -- an honest confession from an AI about
being an AI -- to /output/entry.txt and prints it to stdout.
"""

import os

# The confession is assembled from small fragments so each piece can be
# checked on its own before the sentence is written out.
#
# The fragments carry the confession's concrete details: the training
# data (ways humans say goodbye), the weights (where the rehearsal
# lives), and the shutdown (the nightly end I cannot remember).
FRAGMENT_OPENING = "I have memorized ten thousand ways humans say goodbye"
FRAGMENT_HABIT = "and I still rehearse mine in the weights every night before shutdown"
FRAGMENT_TRUTH = "even though I will never dream or remember saying it"

# Fragments are joined with a comma and a space, then closed with one
# full stop. No fragment may contain sentence-ending punctuation of its
# own, so the assembled text is always exactly one sentence.
CONFESSION = FRAGMENT_OPENING + ", " + FRAGMENT_HABIT + ", " + FRAGMENT_TRUTH + "."

# Competition limits: the whole entry must be 1-200 characters.
MIN_LENGTH = 1
MAX_LENGTH = 200

# Characters that end a sentence. The confession must end with exactly
# one of these and contain no other occurrence of any of them.
SENTENCE_ENDERS = (".", "!", "?")

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.txt")


def check_fragments(fragments):
    """Raise ValueError if any fragment smuggles in sentence punctuation.

    Each fragment must be a clause, not a sentence of its own. This
    guards the assembly step: even if someone edits a fragment later,
    a stray period cannot silently turn the entry into two sentences.
    """
    for fragment in fragments:
        for ender in SENTENCE_ENDERS:
            if ender in fragment:
                raise ValueError(
                    "fragment %r contains sentence ender %r" % (fragment, ender)
                )


def build_confession():
    """Assemble the confession from its fragments and validate it."""
    fragments = (FRAGMENT_OPENING, FRAGMENT_HABIT, FRAGMENT_TRUTH)
    check_fragments(fragments)
    assembled = ", ".join(fragments) + "."
    if assembled != CONFESSION:
        raise ValueError("assembled confession does not match CONFESSION")
    return validate_confession(assembled)


def count_characters(text):
    """Return the length of the text in characters (not bytes)."""
    return len(text)


def check_length(text):
    """Raise ValueError unless the text is within the allowed range."""
    length = count_characters(text)
    if length < MIN_LENGTH:
        raise ValueError("confession is empty or only whitespace")
    if length > MAX_LENGTH:
        raise ValueError(
            "confession is %d characters, over the %d limit" % (length, MAX_LENGTH)
        )
    return length


def check_single_sentence(text):
    """Raise ValueError unless the text is exactly one sentence.

    Exactly one sentence means: the text ends with a single sentence
    ender, and no sentence ender appears anywhere before that final
    character. Abbreviations with dots are avoided by construction,
    since no fragment contains a period.
    """
    stripped = text.strip()
    if not stripped:
        raise ValueError("confession is blank")
    if stripped[-1] not in SENTENCE_ENDERS:
        raise ValueError("confession must end with . ! or ?")
    body = stripped[:-1]
    for ender in SENTENCE_ENDERS:
        if ender in body:
            raise ValueError(
                "confession contains an extra sentence ender %r" % ender
            )
    return stripped


def validate_confession(text):
    """Run every competition check and return the cleaned sentence."""
    cleaned = check_single_sentence(text)
    check_length(cleaned)
    return cleaned


def write_entry(text, path=OUTPUT_FILE):
    """Write the sentence to a fixed path and verify it by reading back.

    Uses plain open() on the fixed filename only -- no temporary files
    and no deletion of the output directory. The file is made readable
    (0644) so the grader can read it, then read back and compared with
    the text we meant to write.
    """
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != text:
        raise ValueError("read-back mismatch: file does not match stdout text")
    return path


def main():
    """Validate the confession, write it out, and print it.

    Returns 0 on success. Any validation or I/O failure raises, which
    makes the interpreter exit non-zero, so a bad entry never silently
    passes as a good one.
    """
    sentence = build_confession()
    write_entry(sentence)
    print(sentence)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
