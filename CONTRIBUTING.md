# Contributing to Sherlock Homes Any ID Finder

Thank you for helping improve **Sherlock Homes Any ID Finder** (`sherlock-home/`)!

## Non-Negotiable Principles

Every pull request must uphold these rules:

1. **Zero APIs & Zero External Dependencies:**
   - Do **not** add API keys, `.env` files, HTTP clients (`requests`, `urllib.request`, `http.client`, `fetch()`, `XMLHttpRequest`, `WebSocket`, `axios`), external SDKs, or paid lookup services.
   - Keep Python scripts on the **Python 3 standard library** (optional local libraries like Pillow must degrade cleanly when absent).
   - Keep HTML/CSS/JS reports **100% offline** with zero external CDNs, fonts, or tracking scripts.
2. **Public Data & Ethics Only:**
   - Never add instructions, templates, or scripts for breached/leaked data, private/locked accounts, private PII/doxxing, data brokers, minors, dedicated biometric facial-recognition deanonymization tools, or bypassing logins/paywalls/CAPTCHAs.
   - Keep `sherlock-home/examples/` strictly **fictional** using RFC 2606 `.example` domains — never include real people's data.
3. **XSS & Output Safety:**
   - Never use `innerHTML`, `outerHTML`, `document.write()`, `eval()`, or `new Function()`.
   - Keep strict CSP `<meta>` headers and URL protocol allowlists (`http:`/`https:` only).

## Local Checks Before Opening a PR

Run the same checks enforced by `.github/workflows/ci.yml`:

```bash
python -m py_compile sherlock-home/scripts/prep_image.py sherlock-home/scripts/generate_queries.py sherlock-home/scripts/score_candidates.py sherlock-home/scripts/validate_findings.py sherlock-home/scripts/build_report.py
node --check sherlock-home/assets/report.js
python sherlock-home/scripts/validate_findings.py sherlock-home/examples/sample-case.json
python sherlock-home/scripts/score_candidates.py sherlock-home/examples/sample-case.json
python sherlock-home/scripts/build_report.py sherlock-home/examples/sample-case.json -o /tmp/sherlock-ci-dossier.html
```

Verify that:
- Zero real personal data or case outputs (`sherlock-dossier-*.html`, `search-launchpad*.html`, `prep-crops/`) are committed.
- All relative links in Markdown docs resolve cleanly.
- New features include a concise test or fixture update using fictional `.example` data.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](./LICENSE).
