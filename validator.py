import sys
import re
import subprocess
import socket
import smtplib
import os
import threading
import concurrent.futures

_LOCAL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+$")
_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?$")
_TLD_RE = re.compile(r"^[A-Za-z]{2,}$")

# SMTP replies that permanently reject the recipient. A 550/551/553/554
# from a mail server means the mailbox does not accept mail, which is a
# different answer from a temporary 450 greylisting reply, so the two
# must not share one label.
_PERMANENT_REJECTION = {550, 551, 553, 554}

_mx_cache = {}
_mx_cache_lock = threading.Lock()


def validate_format(email):
    """Checks if the email format is valid.

    Beyond the character set this enforces the length limits (254 total,
    64 for the local part, 63 per domain label) and rejects dot and
    hyphen placement that no mail server accepts: leading, trailing or
    consecutive dots in the local part and hyphen-edged domain labels.
    A single trailing dot on the domain is a fully qualified name and
    is accepted.
    """
    if not email or len(email) > 254 or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if not local or len(local) > 64:
        return False
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return False
    if not _LOCAL_RE.match(local):
        return False
    domain = domain[:-1] if domain.endswith(".") else domain
    labels = domain.split(".")
    if len(labels) < 2:
        return False
    if any(not label or len(label) > 63 or not _LABEL_RE.match(label)
           for label in labels):
        return False
    return _TLD_RE.match(labels[-1]) is not None


def get_mx_records(domain):
    """Gets MX records for a domain using nslookup."""
    try:
        result = subprocess.run(
            ["nslookup", "-type=mx", domain],
            capture_output=True,
            text=True,
            timeout=5
        )
        found = []
        for line in result.stdout.splitlines():
            if "mail exchanger =" not in line:
                continue
            parts = line.split("mail exchanger =")[-1].strip().split()
            if not parts:
                continue
            if parts[0].isdigit() and len(parts) > 1:
                preference, mx_server = int(parts[0]), parts[1]
            else:
                preference, mx_server = 0, parts[0]
            mx_server = mx_server.rstrip(".")
            if not mx_server:
                continue  # null MX ("0 ."): the domain accepts no mail
            found.append((preference, mx_server))
        found.sort()
        return [mx_server for _, mx_server in found]
    except Exception:
        return []


def get_mx_records_cached(domain):
    """MX lookup with a per-domain cache.

    A bulk list often holds hundreds of addresses at one company domain.
    Without a cache every address repeats the same DNS lookup; with one,
    each domain is looked up once per run.
    """
    key = domain.lower()
    with _mx_cache_lock:
        if key in _mx_cache:
            return _mx_cache[key]
    records = get_mx_records(domain)
    with _mx_cache_lock:
        _mx_cache.setdefault(key, records)
        return _mx_cache[key]


def check_smtp(email, mx_records):
    """Attempts to check deliverability via SMTP RCPT TO.

    250/251 is VALID. A permanent rejection (550, 551, 553, 554) is
    INVALID: the server said the mailbox does not accept mail. Any
    other reply (252, 450 greylisting, ...) or a connection failure is
    inconclusive, so the next MX server is tried before the address is
    labelled RISKY.

    The HELO name and probe sender can be set with the VALIDATOR_HELO
    and VALIDATOR_FROM environment variables so probes identify
    infrastructure the operator actually controls.
    """
    if not mx_records:
        return "INVALID"
    helo_name = os.environ.get("VALIDATOR_HELO", "deliverability-check.com")
    probe_sender = os.environ.get(
        "VALIDATOR_FROM", "verify@deliverability-check.com")
    for mx in mx_records:
        try:
            with smtplib.SMTP(mx, port=25, timeout=10) as server:
                server.helo(helo_name)
                server.mail(probe_sender)
                code, message = server.rcpt(email)
                if code in (250, 251):
                    return "VALID"
                if code in _PERMANENT_REJECTION:
                    return "INVALID"
                # Temporary or ambiguous reply: another MX server may
                # give a definite answer, so keep trying.
        except (socket.timeout, socket.error, smtplib.SMTPException):
            continue
    return "RISKY"


def process_email(email):
    email = email.strip()
    if not email:
        return None
    if not validate_format(email):
        return "INVALID"
    domain = email.split("@")[-1].rstrip(".")
    mx_records = get_mx_records_cached(domain)
    if not mx_records:
        return "INVALID"
    return check_smtp(email, mx_records)


def parse_emails(raw_input):
    """Split comma, semicolon and whitespace separated input, dropping
    exact duplicates while keeping first-seen order, so one address is
    never probed twice in a run."""
    cleaned = raw_input.replace(";", " ").replace(",", " ")
    seen = set()
    emails = []
    for token in cleaned.split():
        if token not in seen:
            seen.add(token)
            emails.append(token)
    return emails


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Usage: python3 validator.py <emails.txt | address ...>",
              file=sys.stderr)
        return 2

    if len(argv) == 1 and argv[0].lower().endswith((".txt", ".csv")):
        if not os.path.isfile(argv[0]):
            print(f"Input file not found: {argv[0]}", file=sys.stderr)
            return 2
        with open(argv[0], "r", encoding="utf-8", errors="replace") as f:
            raw_input = f.read()
    elif os.path.isfile(argv[0]):
        with open(argv[0], "r", encoding="utf-8", errors="replace") as f:
            raw_input = f.read()
    else:
        raw_input = " ".join(argv)

    emails = parse_emails(raw_input)

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(process_email, emails))

    for email, result in zip(emails, results):
        if result:
            # Address first, tab separated, so a verdict can always be
            # matched back to its address instead of by line order.
            print(f"{email}\t{result}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
