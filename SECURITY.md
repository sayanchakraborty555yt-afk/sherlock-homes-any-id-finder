# Security & Responsible Use Policy

## Supported Scope

**Sherlock Homes Any ID Finder** (`sherlock-home/`) is an open-source, zero-API, offline-report workflow for **publicly accessible open-web sources only**.

It is explicitly **not** designed for, and must not be used for:
- Accessing breached, leaked, or private/locked accounts
- Collecting or publishing private PII / doxxing
- Profiling minors
- Biometric facial-recognition deanonymization of private individuals
- Bypassing authentication, paywalls, rate limits, or CAPTCHAs

## Reporting a Vulnerability or Privacy Concern

If you discover:
- An XSS, script-injection, CSP, or URL-sanitization flaw in `sherlock-home/assets/` or `sherlock-home/scripts/`
- Accidental real personal data, credentials, or API references inside the repository
- A metadata/GPS leakage bug in `sherlock-home/scripts/prep_image.py`

Please report it **privately** using **GitHub Security Advisories** (*Security → Advisories → Report a vulnerability*) on the repository instead of opening a public issue containing sensitive details or exploit payloads.

## Expected Handling

1. Confirm the report can be reproduced using synthetic/fictional data.
2. Patch the root cause (not just symptoms) and add a regression check in `.github/workflows/ci.yml`.
3. Disclose the fix cleanly in release notes without exposing any affected user's private data.
