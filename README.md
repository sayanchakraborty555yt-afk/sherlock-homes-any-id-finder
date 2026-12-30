<p align="center">
  <img src="./docs/banner.svg" alt="Sherlock Homes Any ID Finder — Zero-API Open-Source OSINT Skill" width="100%">
</p>

<p align="center">
  <a href="https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder/actions/workflows/ci.yml"><img src="https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-d89f4e.svg" alt="MIT License"></a>
  <a href="#optional-offline-helper-scripts-python-3-stdlib-only"><img src="https://img.shields.io/badge/APIs-Zero%20Required-1d6b47.svg" alt="Zero APIs"></a>
  <a href="./sherlock-home/scripts/generate_queries.py"><img src="https://img.shields.io/badge/Platforms-39%20Indexed-1c5b78.svg" alt="39 Platforms"></a>
  <a href="#60-second-quickstart"><img src="https://img.shields.io/badge/Works%20With-Any%20Web%20AI-63554e.svg" alt="Works with any web AI"></a>
</p>

<p align="center">
  <strong>Turn any AI tool with web access into a methodical, zero-API public-source investigator.</strong><br>
  Upload an image or drop tiny clues → trace exact &amp; closest public matches across 39 platforms → get a single offline <strong>HTML + CSS + JavaScript</strong> dossier.
</p>

<p align="center">
  <a href="#60-second-quickstart">Quickstart</a> ·
  <a href="#preview">Dossier Preview</a> ·
  <a href="#why-star-this">Why Star This?</a> ·
  <a href="#60-second-quickstart">Install</a> ·
  <a href="#optional-offline-helper-scripts-python-3-stdlib-only">Scripts</a> ·
  <a href="./sherlock-home/prompts/universal-system-prompt.md">Paste-In Prompt</a>
</p>

---

## Preview

<p align="center">
  <img src="./docs/dossier-preview.svg" alt="Preview of the offline Sherlock Home HTML dossier with interactive connection graph and profile cards" width="100%">
</p>

Open the interactive fictional demo directly in your browser (100% offline, zero external requests): [`sherlock-home/examples/sample-dossier.html`](./sherlock-home/examples/sample-dossier.html).

---

## Why Star This?

| Capability | Generic AI Web Search | Paid OSINT APIs | **Sherlock Homes Any ID Finder** |
| --- | :---: | :---: | :---: |
| Cost / API keys needed | Free | Paid / Rate-limited | **\$0 · Zero APIs forever** |
| Works with *any* web-access AI | Partial | Needs SDK integration | **Yes — `SKILL.md` + paste-in prompt** |
| Everyday & non-famous public accounts | Gives up fast | Varies | **Yes — 5-round sparse-input engine** |
| Reverse-image + GPS-redacted image forensics | No | Extra service | **Built in (`prep_image.py`)** |
| 39-platform query matrix + clickable Launchpad | No | API-only | **Built in (`generate_queries.py --html`)** |
| Contradiction & namesake auditor | No | Rare | **Built in (`score_candidates.py`)** |
| Standalone offline HTML/CSS/JS dossier | No | Usually raw JSON | **Built in (CSP-hardened, zero CDNs)** |
| Privacy & anti-doxxing guardrails | Inconsistent | Risky | **Enforced in skill, validator & CI** |

---

## 60-Second Quickstart

### Option A — Use in Antigravity, Claude Code, Codex, or Cursor

```bash
git clone https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder.git

# Copy the self-contained skill folder into your AI tool:
cp -r sherlock-homes-any-id-finder/sherlock-home .agents/skills/sherlock-home
# (or .claude/skills/sherlock-home  |  ~/.codex/skills/sherlock-home)
```

PowerShell:
```powershell
git clone https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder.git
Copy-Item -Recurse sherlock-homes-any-id-finder\sherlock-home .agents\skills\sherlock-home
```

Then prompt:
> *"Use the `sherlock-home` skill on this image and find all linked public profiles, closest matches, and generate the HTML dossier."*

### Option B — ChatGPT Web, Claude Web, Gemini Web, Perplexity, Open WebUI
Copy the prompt block from [sherlock-home/prompts/universal-system-prompt.md](./sherlock-home/prompts/universal-system-prompt.md), paste it into your chat, and attach your image or public clues.

---

## Core Promises

- **Zero APIs — Forever:** No API keys, no `.env`, no paid lookup services, no SDKs, no `fetch()` calls, no external fonts or CDNs inside the skill or generated reports.
- **Strong on Minimal Info:** 5-Round Sparse-Input Escalation Engine (12-point micro-clue audit, competing hypotheses, fuzzy/transliteration handle mutations, sliding-window phrase queries, bio-echo searches, indirect event/gallery/mention pivots, Wayback Machine rename checks, and "Next Best Clues" tie-breakers).
- **Works for Everyday & Public Profiles:** Supports finding already-public profiles for both everyday/non-famous users (small accounts, stolen/catfish photo checks, repost tracing) **and** creators, brands, or public figures.
- **Public Data Only:** Refuses private/locked accounts, leaked/breached databases, data brokers, home addresses, private phones/emails, minors, dedicated biometric face-recognition unmasking tools, and any login/paywall/CAPTCHA bypass.
- **Honest Confidence Scoring:** Every match is scored `0–100` across five tiers (`exact`, `cross-linked`, `visual-candidate`, `unverified`, `ruled-out`) so weak guesses and namesakes are never disguised as confirmed identity.

---

## How the 5-Phase Workflow Works

1. **Phase 0 — Intake, Forensics & Scope Gate:** Logs the uploaded image / clues, optionally runs GPS-redacted offline forensics (`prep_image.py`), assigns a Case ID, and enforces public-only scope.
2. **Phase 1 — Reverse Image Search First:** Checks Google Lens / Google Images, Bing Visual Search, Yandex Images, and TinEye via standard web browsing (plus safe non-biometric crops: un-mirrored, border-trimmed, watermarks, posters, landmarks). Stops gracefully on CAPTCHAs or login walls.
3. **Phase 2 — Sparse-Input & Contextual Clue Escalation:** Runs the 12-point micro-clue audit (OCR/text, watermarks, UI chrome, aspect ratio, compression lineage, venue/event/brand clues, and broad observable style/scene descriptors), generates competing hypotheses, and builds a 39-platform query matrix.
4. **Phase 3 — Follow the Thread (Cross-Platform Pivot):** Never stops at the first hit. Follows explicit bio/link-in-bio hubs up to 2–3 hops across Instagram, X/Twitter, Threads, TikTok, YouTube, LinkedIn (public page), GitHub, Reddit, Facebook (public pages), Behance, Dribbble, ArtStation, Pinterest, Medium, Substack, Twitch, SoundCloud, Wikipedia, IMDb, and personal websites.
5. **Phase 4 — Offline HTML/CSS/JS Dossier:** Compiles all findings into one portable `.html` file featuring KPI filter cards, interactive inline SVG connection map, live search/filter/sort, copyable `@handle`/ID buttons, closest matches, ruled-out namesakes, search-trail audit log, light/dark themes, Print/PDF styles, JSON/Markdown export, strict offline CSP (`connect-src 'none'`), and XSS-safe DOM rendering.

---

## Optional Offline Helper Scripts (Python 3 Stdlib Only)

No `pip install` needed. Run from inside `sherlock-home/`:

```bash
cd sherlock-home

# 1. Offline image forensics (GPS-redacted, AI/app hints) + safe crops if Pillow exists
python scripts/prep_image.py path/to/image.jpg --variants-dir ./prep-crops

# 2. v2 query matrix (39 platforms) + clickable offline HTML Search Launchpad
python scripts/generate_queries.py --handle "maya.art" -k "poster" --location "Bristol" --fuzzy --exclude-aggregators --html search-launchpad.html

# 3. Validate schema, safe URLs, confidence ranges & PII/secret hygiene
python scripts/validate_findings.py examples/sample-case.json

# 4. Audit bidirectional links, bio echoes, contradictions & overconfidence caps
python scripts/score_candidates.py examples/sample-case.json

# 5. Compile one self-contained offline HTML dossier (zero external requests)
python scripts/build_report.py examples/sample-case.json -o examples/sample-dossier.html
```

AI tools without Python access can populate [sherlock-home/assets/report-template.html](./sherlock-home/assets/report-template.html) directly using [sherlock-home/references/report-schema.md](./sherlock-home/references/report-schema.md).

---

## Repository Structure

```text
sherlock-homes-any-id-finder/
├── README.md                              # Project showcase & quickstart
├── LICENSE                                # MIT License
├── CONTRIBUTING.md                        # Zero-API & ethics PR guidelines
├── SECURITY.md                            # Responsible use & private reporting
├── docs/
│   ├── banner.svg                         # README hero banner (local SVG)
│   └── dossier-preview.svg                # Dossier UI preview graphic (local SVG)
├── .github/
│   ├── workflows/ci.yml                   # Automated zero-API, XSS & link checks
│   └── ISSUE_TEMPLATE/                    # Bug report & feature request forms
└── sherlock-home/                         # Self-contained Agent Skill folder
    ├── SKILL.md                           # Canonical Agent Skill instructions
    ├── prompts/universal-system-prompt.md # Copy-paste prompt for any web-access AI
    ├── references/                        # 5 OSINT, low-info, fingerprint & schema guides
    ├── assets/                            # Offline CSP-hardened HTML/CSS/JS dossier UI
    ├── scripts/                           # 5 zero-dependency Python stdlib tools
    └── examples/                          # Fictional .example demo case & built HTML
```

---

## Contributing & Security

- If this project saves you time, **consider giving it a star** ⭐ — it helps other open-source builders discover zero-API tools!
- Contributions are welcome — see [CONTRIBUTING.md](./CONTRIBUTING.md) for the zero-API and ethics checklist.
- Report security or privacy concerns privately — see [SECURITY.md](./SECURITY.md).

## License

Released under the [MIT License](./LICENSE). Intended solely for lawful, good-faith, public-source attribution and research.
