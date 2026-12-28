# Security Policy

Supported version: v0.1.0, the initial public release.

Known limits: email lists and results are gitignored and must never be committed. The script probes mail servers from a fixed HELO identity and sender that the operator may not own, twenty connections at a time with no per-domain throttle, which can damage the probing IP reputation.

Report vulnerabilities through the repository issue tracker without sensitive details, or contact the maintainer through his public profile. Never paste a real address list into an issue.
