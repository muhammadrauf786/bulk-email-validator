# bulk-email-validator: MX and SMTP Checks, Honest Limits

A single Python script that checks email addresses in bulk: a regex syntax pass, an MX lookup through nslookup, then an SMTP connection to a mail server that asks whether the mailbox accepts mail, stopping before any message is sent. Twenty addresses run at once and each prints the address, a tab, then VALID, RISKY or INVALID, so every verdict stays matched to its address.

Write-up with honest limits: https://muhammadrauf.com/bulk-email-validator-mx-smtp-check/

## Privacy

Use your own list only. `emails.txt` and `results.txt` are gitignored and must never be committed. See `emails.example.txt` for the format.

## Honest scope

- Credit: syntax, MX and SMTP layers in the right order, no message is sent, twenty thread pool, comma, semicolon and whitespace separated input from a file or the command line. Exact duplicate addresses are dropped before probing and MX results are cached per domain for the run.
- Verdicts: SMTP 250 and 251 are VALID. A permanent rejection (550, 551, 553, 554) is INVALID, because the server said the mailbox does not accept mail. A temporary or ambiguous reply (252, 450 greylisting) tries the next MX server before the address is labelled RISKY, and timeouts or refused connections are RISKY too. The server reply text is not kept, so RISKY does not say why.
- There is no catch-all probe: a domain that accepts every invented mailbox reports VALID. Role accounts and disposable domains are not flagged.
- The MX parser strips the preference number and trailing dot from nslookup output, skips null MX, and tries servers in preference order. There is still no implicit MX fallback when a domain has no MX records.
- Syntax checks enforce the length limits (254 total, 64 local part, 63 per label) and reject leading, trailing or consecutive dots in the local part and hyphen-edged domain labels. A trailing dot domain is accepted. Quoted local parts and internationalised addresses still fail.
- The HELO name and probe sender default to a fixed domain and can be set with the `VALIDATOR_HELO` and `VALIDATOR_FROM` environment variables, so probes identify infrastructure the operator controls. Port 25 blocking, reverse DNS and IP reputation still turn real mailboxes RISKY. There is no per-domain throttle or backoff, so a large list at one domain still probes twenty at a time.
- No arguments prints usage and exits 2. A missing `.txt` or `.csv` input file is an error with exit 2, not an INVALID address.

## Installation

```bash
git clone https://github.com/muhammadrauf786/bulk-email-validator.git
cd bulk-email-validator
```

Requires Python 3 and the nslookup command. Only check addresses you have a legitimate reason to verify, from infrastructure whose identity you own, and expect many networks to block outbound port 25.

## Testing

Run the tests with `python3 -m unittest discover -s tests`. Eleven tests cover syntax rules, the SMTP verdict split, next-MX retry, MX caching, deduplication and input parsing, all on invented addresses with DNS and SMTP stubbed. No real address is checked, no DNS lookup runs and no mail server is contacted. There is no requirements file and no package definition.

## Build order

1. Real DNS resolver instead of nslookup scraping, implicit MX fallback.
2. Catch-all probe and an unknown label, with the server reply kept as the reason.
3. CSV or JSON output with summary counts.
4. Per-domain throttling and backoff.
5. Maintained address parser for quoted and internationalised addresses.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Invented addresses only, never commit a real list or results file.

## License

MIT, see [LICENSE](LICENSE). The existing licence holder line is unchanged.
