"""Tests for ScamSignal. Every message in here is made up.

Fake links use .example addresses and 192.0.2.x numbers, which never reach a real
site. The two real addresses, bit.ly and paypal.com, are only read, never opened.
"""

# A test's name already says what it proves, so it skips the docstring. And
# "[finding] = ..." should fail unless a check finds exactly one sign.
# pylint: disable=missing-function-docstring,unbalanced-tuple-unpacking

import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from scamsignal import (
    BRANDS,
    NOTE,
    Finding,
    analyze,
    check_impersonation,
    check_links,
    check_secrets,
    check_urgency,
    format_report,
    risk_level,
    to_json,
)

HERE = Path(__file__).parent


def example(name: str) -> str:
    """Return one of the made-up messages in the examples folder."""
    return (HERE / "examples" / name).read_text(encoding="utf-8")


def run_tool(*args: str) -> subprocess.CompletedProcess:
    """Run ScamSignal the way a person does, from the terminal."""
    return subprocess.run(
        [sys.executable, "scamsignal.py", *args],
        cwd=HERE,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


class UrgencyTests(unittest.TestCase):
    """Words that rush the reader."""

    def test_flags_words_that_rush_you(self):
        [finding] = check_urgency("Act now! Your card is LOCKED.")
        self.assertEqual(finding.evidence, "act now, locked")

    def test_ignores_a_calm_message(self):
        self.assertEqual(check_urgency("See you at 6."), [])


class SecretsTests(unittest.TestCase):
    """Requests for codes, passwords and numbers."""

    def test_flags_a_request_for_a_code(self):
        [finding] = check_secrets("Reply with the verification code.")
        self.assertEqual(finding.evidence, "verification code")

    def test_ignores_a_warning_not_to_share(self):
        self.assertEqual(check_secrets("Don't give your PIN to anyone."), [])

    def test_ignores_a_warning_with_a_curly_apostrophe(self):
        self.assertEqual(check_secrets("Don’t give your PIN to anyone."), [])


class ImpersonationTests(unittest.TestCase):
    """Messages that pretend to come from someone you trust."""

    def test_flags_all_three_disguises(self):
        text = "Dear customer, this is Netflix. This is my new number."
        evidence = [finding.evidence for finding in check_impersonation(text)]
        self.assertEqual(evidence, ["netflix", "dear customer", "my new number"])

    def test_a_company_name_alone_is_low_risk(self):
        self.assertEqual(risk_level(analyze("Your Amazon order arrived.")), "Low risk")


class LinkTests(unittest.TestCase):
    """Links that hide or fake where they go."""

    def assert_flagged(self, text: str, reason: str):
        """Check that a message has one bad link, flagged for this reason."""
        [finding] = check_links(text)
        self.assertIn(reason, finding.why)

    def test_flags_a_bare_number(self):
        self.assert_flagged("You won! http://192.0.2.44/prize", "bare number")

    def test_flags_the_at_sign_trick(self):
        self.assert_flagged("http://paypal.com@login.example/", "decoy")

    def test_flags_a_short_link(self):
        self.assert_flagged("Track it: https://bit.ly/", "short link")

    def test_flags_letters_from_another_alphabet(self):
        self.assert_flagged("http://p\u0430ypal.example/", "another alphabet")

    def test_flags_digits_posing_as_letters(self):
        self.assert_flagged("http://paypa1-help.example/", "spells paypal")

    def test_flags_a_borrowed_name(self):
        self.assert_flagged("http://paypal.com.login.example/", "borrows the name")

    def test_flags_a_company_that_links_somewhere_else(self):
        self.assert_flagged("Netflix: http://billing.example/", "names netflix")

    def test_a_company_address_has_to_match_in_full(self):
        with mock.patch.dict(BRANDS, {"paypal": "paypal.example"}):
            self.assert_flagged("http://fake-paypal.example/", "borrows the name")

    def test_reads_a_link_without_http(self):
        [finding] = check_links("Log in at paypa1-help.example today")
        self.assertEqual(finding.evidence, "paypa1-help.example")

    def test_drops_the_full_stop_after_a_link(self):
        [finding] = check_links("You won! http://192.0.2.44/prize.")
        self.assertEqual(finding.evidence, "http://192.0.2.44/prize")

    def test_a_broken_link_does_not_crash(self):
        self.assertEqual(check_links("Go to http://[broken now"), [])

    def test_leaves_a_real_company_link_alone(self):
        self.assertEqual(check_links("PayPal: https://www.paypal.com/activity"), [])

    def test_does_not_see_irs_inside_first(self):
        self.assertEqual(check_links("http://first-bank.example/"), [])


class ReportTests(unittest.TestCase):
    """The points, the level and the words people read."""

    def test_points_decide_the_level(self):
        levels = {
            0: "No warning signs found",
            1: "Low risk",
            2: "Low risk",
            3: "Medium risk",
            5: "Medium risk",
            6: "High risk",
        }
        for points, level in levels.items():
            with self.subTest(points=points):
                finding = Finding("Test", "words", "why", "check", points)
                self.assertEqual(risk_level([finding]), level)

    def test_an_empty_message_is_never_called_safe(self):
        report = format_report(analyze(""))
        self.assertEqual(report, f"No warning signs found\n\n{NOTE}")

    def test_report_explains_every_sign(self):
        findings = analyze(example("bank.txt"))
        report = format_report(findings)
        for finding in findings:
            self.assertIn(finding.why, report)
            self.assertIn(finding.check, report)

    def test_json_says_the_same_as_the_report(self):
        report = json.loads(to_json(example("bank.txt")))
        self.assertEqual(report["risk"], "High risk")
        self.assertEqual(len(report["findings"]), 4)
        self.assertEqual(report["note"], NOTE)

    def test_invisible_letters_cannot_hide_a_word(self):
        [finding] = analyze("Send me your pass\u200bword")
        self.assertEqual(finding.evidence, "password")


class ExampleTests(unittest.TestCase):
    """The four made-up messages in the examples folder."""

    def test_three_scams_are_high_risk_and_dinner_is_clear(self):
        levels = {
            "bank.txt": "High risk",
            "package.txt": "High risk",
            "family.txt": "High risk",
            "dinner.txt": "No warning signs found",
        }
        for name, level in levels.items():
            with self.subTest(name=name):
                self.assertEqual(risk_level(analyze(example(name))), level)


class PrivacyTests(unittest.TestCase):
    """Proof that a message never leaves the computer."""

    def test_works_with_the_network_blocked(self):
        blocked = AssertionError("ScamSignal tried to use the network")
        with mock.patch("socket.socket", side_effect=blocked):
            self.assertEqual(risk_level(analyze(example("bank.txt"))), "High risk")

    def test_never_loads_the_network_module(self):
        code = "import sys, scamsignal; print('socket' in sys.modules)"
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=HERE,
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        self.assertEqual(result.stdout.strip(), "False")


class TerminalTests(unittest.TestCase):
    """The program as a person runs it."""

    def test_reads_a_message_from_a_file(self):
        result = run_tool("examples/bank.txt")
        self.assertTrue(result.stdout.startswith("High risk"))

    def test_a_missing_file_gets_a_plain_message(self):
        result = run_tool("missing.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("ScamSignal can't read that file", result.stderr)


if __name__ == "__main__":
    unittest.main()
