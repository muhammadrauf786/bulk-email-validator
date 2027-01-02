"""Invented addresses only. DNS and SMTP are stubbed, nothing is contacted."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import validator


class FormatTests(unittest.TestCase):
    def test_valid(self):
        for email in ["a@example.com", "first.last+tag@sub.example.co.uk",
                      "a@example.com."]:
            self.assertTrue(validator.validate_format(email), email)

    def test_dot_and_hyphen_placement(self):
        for email in [".a@example.com", "a.@example.com",
                      "a..b@example.com", "a@-example.com",
                      "a@example-.com", "a@example..com"]:
            self.assertFalse(validator.validate_format(email), email)

    def test_length_limits(self):
        self.assertFalse(validator.validate_format("a" * 65 + "@example.com"))
        self.assertFalse(validator.validate_format("a@" + "b" * 64 + ".com"))
        self.assertFalse(validator.validate_format("a@example.c"))
        self.assertFalse(validator.validate_format("no-at-sign.example.com"))


class SmtpVerdictTests(unittest.TestCase):
    def run_check(self, replies):
        """replies: one SMTP code per MX server, or an exception class."""
        servers = []

        class FakeSMTP:
            def __init__(self, host, port, timeout):
                self.reply = replies[len(servers)]
                servers.append(host)

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def helo(self, name):
                pass

            def mail(self, sender):
                pass

            def rcpt(self, email):
                if isinstance(self.reply, type):
                    raise self.reply("boom")
                return self.reply, b"reply"

        with mock.patch.object(validator.smtplib, "SMTP", FakeSMTP):
            return validator.check_smtp(
                "a@example.com", [f"mx{i}.example.com"
                                  for i in range(len(replies))])

    def test_accepted(self):
        self.assertEqual(self.run_check([250]), "VALID")
        self.assertEqual(self.run_check([251]), "VALID")

    def test_permanent_rejection_is_invalid_not_risky(self):
        for code in (550, 551, 553, 554):
            self.assertEqual(self.run_check([code]), "INVALID", code)

    def test_temporary_reply_tries_next_mx(self):
        self.assertEqual(self.run_check([450, 250]), "VALID")
        self.assertEqual(self.run_check([450, 550]), "INVALID")

    def test_inconclusive_everywhere_is_risky(self):
        self.assertEqual(self.run_check([450, 252]), "RISKY")
        self.assertEqual(self.run_check([OSError, 450]), "RISKY")

    def test_no_mx_is_invalid(self):
        self.assertEqual(validator.check_smtp("a@example.com", []), "INVALID")


class ProcessTests(unittest.TestCase):
    def setUp(self):
        validator._mx_cache.clear()

    def test_mx_cached_per_domain(self):
        calls = []

        def fake_mx(domain):
            calls.append(domain)
            return ["mx.example.com"]

        with mock.patch.object(validator, "get_mx_records", fake_mx), \
                mock.patch.object(validator, "check_smtp",
                                  return_value="VALID"):
            self.assertEqual(validator.process_email("a@example.com"), "VALID")
            self.assertEqual(validator.process_email("b@EXAMPLE.com"), "VALID")
        self.assertEqual(calls, ["example.com"])

    def test_bad_format_never_looks_up_mx(self):
        with mock.patch.object(validator, "get_mx_records") as mx:
            self.assertEqual(validator.process_email("a..b@example.com"),
                             "INVALID")
        mx.assert_not_called()


class ParseTests(unittest.TestCase):
    def test_separators_and_dedup_keep_order(self):
        raw = "a@example.com, b@example.com; a@example.com\nc@example.com"
        self.assertEqual(validator.parse_emails(raw),
                         ["a@example.com", "b@example.com", "c@example.com"])


if __name__ == "__main__":
    unittest.main()
