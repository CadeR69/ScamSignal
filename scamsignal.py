"""ScamSignal points out warning signs in a text message.

It runs on your computer, never opens a link, and keeps nothing.
Finding no warning signs does not mean a message is safe.
"""

import ipaddress
import json
import re
import sys
from dataclasses import asdict, dataclass
from urllib.parse import SplitResult, urlsplit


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


# Requests for secrets: codes and numbers that unlock your accounts

SECRETS = re.compile(
    r"\b(password|passcode|pin|ssn|social security( number)?|otp"
    r"|one[- ]time (code|password|passcode)"
    r"|(\d+[- ]digit|verification|security|login|confirmation) code"
    r"|code (we|i|you) (just )?(sent|received|got)"
    r"|card number|cvv|(bank )?account number|routing number"
    r"|(seed|recovery) phrase|gift card (codes?|numbers?))\b",
    re.IGNORECASE,
)
ASKS = re.compile(
    r"\b(send|share|reply with|text (me|us|back)|confirm|verify|update"
    r"|enter|provide|give|tell)\b",
    re.IGNORECASE,
)
WARNINGS = re.compile(
    r"\b(never|don.?t|do not|won.?t|will not)\s+(ask you to\s+)?"
    r"(send|share|give|tell)\b",
    re.IGNORECASE,
)


def check_secrets(text: str) -> list[Finding]:
    """Flag a sentence that asks for a password, code or account number."""
    asked_for = []
    for sentence in re.split(r"[.!?\n]+", text):
        request = WARNINGS.sub("", sentence)
        if ASKS.search(request):
            for secret in matches(SECRETS, request):
                if secret not in asked_for:
                    asked_for.append(secret)
    if not asked_for:
        return []
    return [
        Finding(
            sign="Request for secrets",
            evidence=", ".join(asked_for),
            why="Codes, passwords and card numbers unlock your accounts. "
            "Real banks and companies never ask for them in a text.",
            check="Don't send it. If you're worried, log in through the official "
            "app or call the number on the back of your card.",
            points=3,
        )
    ]


# Impersonation: pretending to be someone you trust

BRANDS = {
    "amazon": "amazon.com",
    "apple id": "apple.com",
    "bank of america": "bankofamerica.com",
    "cash app": "cash.app",
    "facebook": "facebook.com",
    "fedex": "fedex.com",
    "irs": "irs.gov",
    "microsoft": "microsoft.com",
    "netflix": "netflix.com",
    "paypal": "paypal.com",
    "usps": "usps.com",
    "venmo": "venmo.com",
    "wells fargo": "wellsfargo.com",
}
BRAND_NAMES = re.compile(r"\b(" + "|".join(BRANDS) + r")\b", re.IGNORECASE)
VAGUE_GREETING = re.compile(
    r"\bdear (customer|user|member|client|account holder|sir|madam)\b", re.IGNORECASE
)
NEW_NUMBER = re.compile(r"\bmy new (phone )?number\b", re.IGNORECASE)

DISGUISES = [
    (
        "company name",
        BRAND_NAMES,
        "Scammers borrow names you trust. The name alone proves nothing.",
        "Open the company's own app, or type its address yourself.",
        1,
    ),
    (
        "vague greeting",
        VAGUE_GREETING,
        "A company you have an account with usually knows your name.",
        "Log in through the company's own app and look for the same message.",
        1,
    ),
    (
        "new number",
        NEW_NUMBER,
        "Scammers pose as family or friends who changed numbers.",
        "Call the person on the number you already have.",
        2,
    ),
]


def check_impersonation(text: str) -> list[Finding]:
    """Flag a message that pretends to come from someone you trust."""
    signs = []
    for kind, pattern, why, check, points in DISGUISES:
        words = matches(pattern, text)
        if words:
            signs.append(
                Finding(
                    sign=f"Impersonation ({kind})",
                    evidence=", ".join(words),
                    why=why,
                    check=check,
                    points=points,
                )
            )
    return signs


# Links: read the address, never open it

LINK = re.compile(
    r"https?://\S+"
    r"|(?<![@\w.-])([\w-]+\.)+"
    r"(com|net|org|gov|info|biz|co|io|xyz|ly|gl|gd|gy|example)\b(/\S*)?",
    re.IGNORECASE,
)
SHORTENERS = {
    "bit.ly",
    "cutt.ly",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "rb.gy",
    "t.co",
    "tinyurl.com",
}
DIGITS_AS_LETTERS = str.maketrans("01345", "oleas")


def find_links(text: str) -> list[str]:
    """Return each different link in a message."""
    links = []
    for found in matches(LINK, text):
        link = found.rstrip(".,;:!?)'\"")
        if link not in links:
            links.append(link)
    return links


def read_link(link: str) -> SplitResult:
    """Split a link into its parts without opening it."""
    if "://" not in link:
        link = "http://" + link
    try:
        return urlsplit(link)
    except ValueError:
        return urlsplit("")


def is_ip_address(host: str) -> bool:
    """Say whether a site is a bare number like 192.0.2.44."""
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def address_problem(parts: SplitResult) -> tuple[int, str]:
    """Score a link that hides where it goes. 0 points means it doesn't."""
    host = parts.hostname or ""
    if parts.username is not None:
        return 3, f"The part before the @ is a decoy. It really goes to {host}."
    if is_ip_address(host):
        return 3, "It goes to a bare number. Real companies use a name."
    if host in SHORTENERS:
        return 2, "A short link hides the real address until you open it."
    if not host.isascii() or "xn--" in host:
        return 3, "It has letters from another alphabet that can pass for ours."
    return 0, ""


def brand_problem(host: str, companies: list[str]) -> tuple[int, str]:
    """Score a link that fakes a company. 0 points means it doesn't."""
    for site in BRANDS.values():
        if host == site or host.endswith("." + site):
            return 0, ""
    decoded = host.translate(DIGITS_AS_LETTERS)
    for brand, site in BRANDS.items():
        pattern = r"(^|[.-])" + brand.replace(" ", "")
        if re.search(pattern, host):
            return 3, f"It borrows the name {brand}. The real site is {site}."
        if re.search(pattern, decoded):
            return 3, f"It spells {brand} with numbers. The real site is {site}."
    if companies:
        return 2, f"The message names {companies[0]}, but the link goes to {host}."
    return 0, ""


def check_links(text: str) -> list[Finding]:
    """Flag links that hide or fake where they go."""
    signs = []
    companies = matches(BRAND_NAMES, text)
    for link in find_links(text):
        parts = read_link(link)
        if not parts.hostname:
            continue
        points, why = address_problem(parts)
        if not points:
            points, why = brand_problem(parts.hostname, companies)
        if points:
            signs.append(
                Finding(
                    sign="Suspicious link",
                    evidence=link,
                    why=why,
                    check="Don't tap it. Open the company's app or type its "
                    "address yourself.",
                    points=points,
                )
            )
    return signs


# Put it together: clean the text, then run every check


def clean(text: str) -> str:
    """Drop invisible characters, which can hide words from the checks."""
    return "".join(char for char in text if char.isprintable() or char.isspace())


def analyze(text: str) -> list[Finding]:
    """Run every check."""
    text = clean(text)
    signs = []
    signs += check_urgency(text)
    signs += check_secrets(text)
    signs += check_impersonation(text)
    signs += check_links(text)
    return signs


# The report: one answer, the reasons, and a reminder

NOTE = (
    "No warning signs doesn't mean a message is safe. If you're unsure, "
    "don't reply. Contact the company or person yourself."
)


def risk_level(findings: list[Finding]) -> str:
    """Turn the points into one plain answer."""
    points = sum(finding.points for finding in findings)
    if points >= 6:
        return "High risk"
    if points >= 3:
        return "Medium risk"
    if points >= 1:
        return "Low risk"
    return "No warning signs found"


def format_report(findings: list[Finding]) -> str:
    """Build the report the terminal prints."""
    lines = [risk_level(findings)]
    for finding in findings:
        lines += [
            "",
            f"{finding.sign}: {finding.evidence}",
            f"  Why: {finding.why}",
            f"  Check safely: {finding.check}",
        ]
    lines += ["", NOTE]
    return "\n".join(lines)


def to_json(text: str) -> str:
    """Check a message and pack the result as text for the web page."""
    findings = analyze(text)
    report = {
        "risk": risk_level(findings),
        "findings": [asdict(finding) for finding in findings],
        "note": NOTE,
    }
    return json.dumps(report)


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
    print(format_report(analyze(text)))


if __name__ == "__main__":
    main()
