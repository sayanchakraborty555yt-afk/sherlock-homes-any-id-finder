# Sherlock Homes Any ID Finder 🔍

**Open-source, zero-API public-source (OSINT) investigation skill for any AI tool with web access.**

Give your AI assistant the methodical deductive workflow of **Sherlock Home**:
trace an uploaded image or public clue across the open web, locate exact or
closest **publicly available** matches, follow explicit cross-platform links to
gather public IDs and handles, separate unrelated namesakes, and generate a
self-contained **offline HTML + CSS + JavaScript dossier report**.

---

## Core Promises

- **Zero APIs — Forever:** No API keys, no `.env`, no paid lookup services, no
  SDKs, no `fetch()` calls, no external fonts or CDNs. Works purely with your
  AI tool's built-in web search/browsing and offline local files.
- **Strong on Minimal Info:** Built-in 5-Round Sparse-Input Escalation Engine
  (12-point micro-clue audit, competing hypotheses, handle mutation matrix,
  bio-echo searches, indirect event/gallery/mention pivots, Wayback Machine
  rename checks, and "Next Best Clues" tie-breakers) so it doesn't quit after
  one weak search.
- **Public Data Only:** Returns only publicly visible open-web information
  (public URLs, `@handles`, visibly displayed platform IDs, display names,
  public bios, dated public aggregate counts, explicit cross-links, and public
  press/business credits).
- **Works for Everyday & Public Profiles:** Supports finding already-public
  profiles for both everyday/non-famous users (e.g., small accounts, stolen /
  catfish photo checks, repost tracing) **and** creators, brands, or public
  figures — strictly limited to publicly accessible data.
- **Privacy & Anti-Doxxing Guardrails:** Refuses private/locked accounts,
  leaked/breached databases, data brokers, home addresses, private phones/emails,
  minors, dedicated biometric face-recognition unmasking tools, and any
  login/paywall/CAPTCHA bypass.
- **Honest Confidence Scoring:** Every match is scored `0–100` across five tiers
  (`exact`, `cross-linked`, `visual-candidate`, `unverified`, `ruled-out`) so
  weak guesses and namesakes are never disguised as confirmed identity.

---

## How the Workflow Works

1. **Phase 0 — Intake, Forensics & Scope Gate:** Logs the uploaded image /
   public clues, optionally runs GPS-redacted offline image forensics, assigns a
   Case ID, and verifies the request stays strictly public.
2. **Phase 1 — Reverse Image Search First:** Checks Google Lens / Google Images,
   Bing Visual Search, Yandex Images, and TinEye via standard web browsing
   (plus safe non-biometric crops like logos, watermarks, posters, or landmarks).
   Stops gracefully if any engine shows a CAPTCHA or login gate.
3. **Phase 2 — Deep Contextual Clue Search:** If no exact hit is found, extracts
   OCR/text, watermarks, platform UI chrome, venue/event/brand clues, and broad
   observable style/scene descriptors (hair color/style, outfit, eyewear,
   setting — for everyday public posts as well as creators or public figures)
   as descriptive `site:` and `"exact phrase"` web searches. Appearance-only
   leads stay labeled `visual-candidate` (unverified).
4. **Phase 3 — Follow the Thread (Cross-Platform Pivot):** Never stops at the
   first match. Follows explicit bio/link-in-bio hubs up to 2–3 hops across
   Instagram, X/Twitter, Threads, TikTok, YouTube, LinkedIn (public page),
   GitHub, Reddit, Facebook (public pages), Behance, Dribbble, Pinterest,
   Medium, Substack, Twitch, SoundCloud, Wikipedia, IMDb, and personal websites.
   Applies entity resolution to avoid merging unrelated namesakes.
5. **Phase 4 — Offline HTML/CSS/JS Dossier:** Compiles all findings into a
   single portable `.html` report with:
   - Executive summary, KPI tier filter cards, and public-only notice banner
   - Interactive inline SVG **Cross-Platform Connection Map**
   - Live search, platform filter, confidence filter, and sorting
   - Profile cards with copyable `@handle`/ID buttons, public bios, counts,
     evidence, caveats, and verified `https://` source links
   - Closest Matches visual comparison grid & Ruled-Out Namesakes panel
   - Full Search Trail / Audit Log (including any blocked engines)
   - Light/dark theme toggle, Print/PDF layout, JSON & Markdown export
   - Strict offline Content Security Policy (`connect-src 'none'`) and XSS-safe
     DOM rendering (`textContent` only)

---

## Install & Use in Any AI Tool

### Antigravity / Claude Code / Codex / Cursor (Skill-Compatible Tools)

Clone this repository, then copy the self-contained **`sherlock-home/`** folder
into your AI tool's `skills/` directory:

```bash
git clone https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder.git

# Workspace skill (Antigravity / generic Agent Skills)
cp -r sherlock-homes-any-id-finder/sherlock-home .agents/skills/sherlock-home

# Or Claude Code
cp -r sherlock-homes-any-id-finder/sherlock-home .claude/skills/sherlock-home

# Or Codex
cp -r sherlock-homes-any-id-finder/sherlock-home ~/.codex/skills/sherlock-home
```

On Windows PowerShell:

```powershell
git clone https://github.com/sayanchakraborty555yt-afk/sherlock-homes-any-id-finder.git
Copy-Item -Recurse sherlock-homes-any-id-finder\sherlock-home .agents\skills\sherlock-home
```

Then ask:
> *"Use the `sherlock-home` skill on this image and find all linked public profiles, closest matches, and generate the HTML dossier."*

### ChatGPT Web / Claude Web / Gemini Web / Perplexity / Open WebUI
No skill folder? Open [sherlock-home/prompts/universal-system-prompt.md](./sherlock-home/prompts/universal-system-prompt.md),
copy the prompt block, paste it into your chat/system instructions, and attach
your image or public clues.

---

## Optional Offline Helper Scripts (Python 3 Stdlib Only)

No `pip install` needed. Run from inside the `sherlock-home/` directory:

```bash
cd sherlock-home

# 0a. (Optional) Offline image forensics (GPS-redacted, AI/app hints) + safe crops if Pillow exists
python scripts/prep_image.py path/to/image.jpg --variants-dir ./prep-crops

# 0b. (Optional) Generate v2 query matrix across 39 public platforms + clickable offline HTML Search Launchpad
python scripts/generate_queries.py --handle "maya.art" -k "poster" --location "Bristol" --fuzzy --exclude-aggregators --html search-launchpad.html

# 1. Validate schema, safe URLs, confidence ranges, and PII/secret hygiene
python scripts/validate_findings.py examples/sample-case.json

# 2. Audit bidirectional links, bio echoes, contradictions & overconfidence caps
python scripts/score_candidates.py examples/sample-case.json

# 3. Build one self-contained offline HTML dossier (no external requests)
python scripts/build_report.py examples/sample-case.json -o examples/sample-dossier.html
```

AI tools without Python access can still populate
[sherlock-home/assets/report-template.html](./sherlock-home/assets/report-template.html) directly using the
instructions in [sherlock-home/references/report-schema.md](./sherlock-home/references/report-schema.md).

Preview the fictional demo report by opening
[sherlock-home/examples/sample-dossier.html](./sherlock-home/examples/sample-dossier.html) in any browser.
*(All URLs, names, and handles in `sherlock-home/examples/` are fictional RFC 2606 `.example`
placeholders.)*

---

## Repository Structure

```text
sherlock-homes-any-id-finder/
├── README.md                              # This guide
├── LICENSE                                # MIT License
├── CONTRIBUTING.md                        # Zero-API & ethics PR guidelines
├── SECURITY.md                            # Responsible use & private reporting
├── .gitignore
├── .github/workflows/ci.yml               # Automated zero-API, XSS & link checks
└── sherlock-home/                         # Self-contained Agent Skill folder
    ├── SKILL.md                           # Canonical Agent Skill instructions
    ├── prompts/
    │   └── universal-system-prompt.md     # Copy-paste prompt for any web-access AI
    ├── references/
    │   ├── low-info-playbook.md           # Sparse-input 5-round escalation & archive pivots
    │   ├── platform-fingerprints.md       # App/aspect-ratio fingerprints & 7 OSINT traps
    │   ├── search-playbook.md             # Reverse-image engines, dorks & pivot guide
    │   ├── confidence-and-ethics.md       # 0–100 rubric, entity resolution & privacy rules
    │   └── report-schema.md               # JSON schema & offline HTML assembly guide
    ├── assets/
    │   ├── report-template.html           # Standalone CSP-hardened HTML template
    │   ├── report.css                     # Light/dark archival dossier styles + print CSS
    │   └── report.js                      # Zero-API vanilla JS renderer, graph & exports
    ├── scripts/
    │   ├── prep_image.py                  # Offline GPS-redacted forensics & optional crops
    │   ├── generate_queries.py            # Zero-API v2 query engine + HTML Launchpad
    │   ├── score_candidates.py            # Entity-resolution & contradiction auditor
    │   ├── validate_findings.py           # Stdlib schema, URL safety & PII/secret validator
    │   └── build_report.py                # Stdlib single-file offline HTML compiler
    └── examples/
        ├── sample-case.json               # Fictional demo case (.example domains)
        └── sample-dossier.html            # Generated offline demo report
```

---

## Contributing & Security

- Contributions are welcome — see [CONTRIBUTING.md](./CONTRIBUTING.md) for the zero-API and ethics checklist.
- Report security or privacy concerns privately — see [SECURITY.md](./SECURITY.md).

## License

Released under the [MIT License](./LICENSE). Intended solely for lawful,
good-faith, public-source attribution and research.
