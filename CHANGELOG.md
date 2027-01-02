# Changelog

## [Unreleased]

- Permanent SMTP rejections (550, 551, 553, 554) are now INVALID instead of RISKY, and a temporary reply such as 450 greylisting tries the next MX server before the address is labelled RISKY.
- Output is address, tab, verdict, so results no longer match people only by line order.
- Exact duplicates are dropped before probing and MX lookups are cached per domain for the run.
- Syntax checks enforce length limits and reject leading, trailing or consecutive dots and hyphen-edged labels; a trailing dot domain is accepted.
- HELO name and probe sender are configurable with VALIDATOR_HELO and VALIDATOR_FROM.
- No arguments prints usage and exits 2; a missing .txt or .csv input file is an error, not an INVALID address.
- Added tests/test_validator.py: eleven tests on invented addresses with DNS and SMTP stubbed.

- MX parser fixed for Linux and macOS nslookup output: the preference number and trailing dot are stripped from the server name, null MX ("0 .") is skipped instead of becoming a nonsense server, and servers are tried in preference order.

## [0.1.0] - 2026-12-28

Initial public release, published 2026-12-28.

Repository created: 2026-07-23. First commit committer date: 2026-07-23. Both dates are labelled here for honesty, not as the release date.

Scope: Python bulk email checker with regex syntax, nslookup MX parsing and SMTP recipient probes printing VALID, RISKY or INVALID. Coarse verdicts, no catch-all detection, Windows only MX parsing, label only output, and a committed real address list that must be removed. See README honest limits.
