"""ScamSignal points out warning signs in a text message.

It runs on your computer, never opens a link, and keeps nothing.
Finding no warning signs does not mean a message is safe.
"""

import re
import sys
from dataclasses import dataclass


@dataclass
class Finding:
    """One warning sign found in a message."""

    sign: str  # what kind of warning sign, like "Urgency"
    evidence: str  # the words in the message that set it off
    why: str  # why scammers do this
    check: str  # a safe way to find out the truth
    points: int  # how much this sign raises the risk


def matches(pattern: re.Pattern, text: str) -> list[str]:
    """Return each different phrase the pattern finds, in lowercase."""
    found = []
    for match in pattern.finditer(text):
        phrase = match.group(0).lower()
        if phrase not in found:
            found.append(phrase)
    return found


# Urgency: pressure to act before you think

URGENCY = re.compile(
    r"\b(urgent|immediately|right away|act now|asap"
    r"|final (notice|warning)|last (chance|warning)"
    r"|expires? (today|tonight|soon)|within \d+ (minutes?|hours?|days?)"
    r"|suspended|locked|deactivated|frozen|legal action|arrest)\b",
    re.IGNORECASE,
)


def check_urgency(text: str) -> list[Finding]:
    """Flag words that rush the reader."""
    words = matches(URGENCY, text)
    if not words:
        return []
    return [
        Finding(
            sign="Urgency",
            evidence=", ".join(words),
            why="Scammers rush you so you act before you stop to think.",
            check="Slow down. Contact the company yourself, through its app or "
            "the number on your card or bill, not the one in this message.",
            points=2,
        )
    ]


def analyze(text: str) -> list[Finding]:
    """Run every check and collect the warning signs."""
    findings = []
    findings += check_urgency(text)
    return findings


def main() -> None:
    """Read a message from a file or the keyboard, then print its report."""
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], encoding="utf-8", errors="replace") as file:
                text = file.read()
        except OSError as error:
            sys.exit(f"ScamSignal can't read that file: {error}")
    else:
        print("Paste the message, then press Enter and Ctrl+D:")
        text = sys.stdin.read()
    findings = analyze(text)
    print(f"Warning signs found: {len(findings)}")
    for finding in findings:
        print(finding)


if __name__ == "__main__":
    main()
