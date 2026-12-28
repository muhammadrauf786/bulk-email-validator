# bulk-email-validator: MX and SMTP Checks, Honest Limits

A single Python script that checks email addresses in bulk: a regex syntax pass, an MX lookup through nslookup, then an SMTP connection to a mail server that asks whether the mailbox accepts mail, stopping before any message is sent. Twenty addresses run at once and each prints VALID, RISKY or INVALID.

Write-up with honest limits: https://muhammadrauf.com/bulk-email-validator-mx-smtp-check/

## Privacy

Use your own list only. `emails.txt` and `results.txt` are gitignored and must never be committed. See `emails.example.txt` for the format.

## Honest scope

- Credit: syntax, MX and SMTP layers in the right order, no message is sent, twenty thread pool, comma, semicolon and whitespace separated input from a file or the command line.
- The verdicts are coarse, verified: SMTP 250 and 251 are VALID, while 252, 450, a permanent 550 rejection and 553 are all the same RISKY. Timeouts and refused connections are RISKY too. There is no unknown or catch-all label.
- There is no catch-all probe, verified by trace: a domain that accepts every invented mailbox reports VALID. Role accounts and disposable domains are not flagged.
- The MX parser only understands Windows nslookup output, verified: Linux and macOS output keeps the preference number inside the server name, so connections fail and addresses become RISKY for the wrong reason. Null MX is extracted as a nonsense server, verified.
- MX preference order is ignored, the first server that answers decides, verified, and there is no implicit MX fallback when a domain has no MX records.
- The syntax regex is loose both ways, verified: consecutive dots, leading and trailing dots and hyphen edged labels pass, while quoted local parts, internationalised addresses and trailing dot domains fail. Length limits are unchecked.
- Output is the label only, no address, reason or server reply, so results match people only by line order. Duplicates are never removed and MX results are never cached, so one company domain can receive hundreds of probes twenty at a time with no throttle.
- The HELO name and probe sender are fixed values at a domain the operator may not control, with no configuration. Port 25 blocking, reverse DNS and IP reputation are undocumented, and all of them turn real mailboxes RISKY.
- No arguments prints nothing and exits successfully, verified. A missing file path is treated as an address and reported INVALID, verified.

## Installation

```bash
git clone https://github.com/muhammadrauf786/bulk-email-validator.git
cd bulk-email-validator
```

Requires Python 3 and the nslookup command. Only check addresses you have a legitimate reason to verify, from infrastructure whose identity you own, and expect many networks to block outbound port 25.

## Testing

Checked 28 December 2026. There is no test suite, no requirements file and no package definition. No real address was checked, no DNS lookup was run, no SMTP connection was opened and no mail server was contacted. The script passes a syntax check. Verified claims come from the exact regex, MX parser and SMTP response logic on invented values with stubbed network calls. The committed data files were counted, not reproduced.

## Build order

1. Remove the committed address list and results from the repository and history, sample with invented example addresses only.
2. Real DNS resolver instead of nslookup scraping, MX preference order, null MX handling, implicit MX fallback.
3. Proper verdict taxonomy: invalid, unknown, catch-all, risky and valid, with the server reply kept as the reason.
4. Address plus verdict plus reason in CSV or JSON output, summary counts, honest exit codes.
5. Per-domain MX caching, deduplication, throttling and backoff.
6. Configurable HELO and probe sender owned by the operator, documented port 25 and reputation requirements.
7. Maintained address parser with length limits, tests with invented addresses and stubbed DNS and SMTP.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Invented addresses only, never commit a real list or results file.

## License

MIT, see [LICENSE](LICENSE). The existing licence holder line is unchanged.
