# Contributing

Thanks for your interest in bulk-email-validator.

## Setup

- Python 3 plus nslookup for manual runs
- Invented addresses at example domains only, never a real list
- Stub DNS and SMTP in tests, do not probe real mail servers from CI

## Pull requests

- Explain what changed and how it was tested
- Cover every verdict branch, including permanent rejection, temporary failure and catch-all
- Keep honest limits explicit and never commit address lists or results
