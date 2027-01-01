# Changelog

## [Unreleased]

- MX parser fixed for Linux and macOS nslookup output: the preference number and trailing dot are stripped from the server name, null MX ("0 .") is skipped instead of becoming a nonsense server, and servers are tried in preference order.

## [0.1.0] - 2026-12-28

Initial public release, published 2026-12-28.

Repository created: 2026-07-23. First commit committer date: 2026-07-23. Both dates are labelled here for honesty, not as the release date.

Scope: Python bulk email checker with regex syntax, nslookup MX parsing and SMTP recipient probes printing VALID, RISKY or INVALID. Coarse verdicts, no catch-all detection, Windows only MX parsing, label only output, and a committed real address list that must be removed. See README honest limits.
