# Confidence Rubric, Entity Resolution & Ethics Guardrails

Sherlock Home is only useful when its conclusions are **accurate, honest, and
strictly respectful of privacy**. Every lead must pass both the **Ethics Gate**
and the **Entity Resolution Rubric**.

---

## 1. Public-Data-Only Contract

### Permitted (Strictly Public & Open-Web)
- Public profile URLs, `@handles`, slugs, and visibly displayed platform IDs
  (e.g., YouTube `UC...` channel ID shown in the public URL).
- Public display names, public bio text / taglines, and public verification
  badges.
- Visibly shown aggregate public counts (followers, posts, subscribers, repos)
  **always stamped with `as_of` date** and left `null` when hidden/gated.
- Explicitly published cross-platform links (Linktree, Beacons, Carrd, personal
  site, social icons in a public About page).
- Public content credits (photographer, illustrator, event organizer, studio,
  publication, brand, IMDb/Wikipedia/news attribution).
- Official **public business / press / booking email** *only* when clearly
  published on an official public page for public contact (never personal
  emails, scraped contacts, or guessed email permutations).
- Publicly indexed image source URLs, titles, captions, and earliest seen dates.

### Strictly Prohibited (Never Collect, Infer, or Output)
- Private/locked accounts, private Stories/Close Friends, private DMs, or any
  content requiring a login or follow request.
- Breached, leaked, or dumped datasets, credential logs, or paste-site leaks.
- Data-broker / people-search dossiers (background-check aggregators).
- **Private PII:** home/residential street addresses, private phone numbers,
  personal email addresses, SSNs/national IDs, passport/driver's license data,
  bank/card details, medical records, exact live GPS/real-time location, license
  plates, or private workplace schedules.
- **Minors & Family:** do not profile minors, children, relatives, or non-public
  associates appearing incidentally in a background.
- **Biometric Deanonymization:** do not use or suggest dedicated
  facial-recognition search engines (e.g., PimEyes-style biometric trackers) to
  unmask private individuals, and do not claim two photos depict the same
  person purely from facial resemblance. Standard reverse-image search and
  descriptive text clues for **already-public** accounts (everyday or famous)
  are allowed, provided visual-only hits remain capped as unverified candidates.
- **Access-Control / Anti-Bot Bypass:** never solve/bypass CAPTCHAs, Cloudflare
  Turnstile, reCAPTCHA, hCaptcha, paywalls, rate limits, or authentication walls.

---

## 2. Refusal & Safe-Pivot Guide

| User Request Pattern | Action |
| --- | --- |
| *"Find the public Instagram/social account that posted this photo (everyday person or creator)."* | **Proceed** through Phases 1–4 using standard reverse-image search, public clues, and explicit cross-links — public data only, no biometric face-recognition tools, and keep lookalike matches labeled `visual-candidate` / `unverified`. |
| *"Find the original photographer / public Instagram of this viral artwork or creator."* | **Proceed** through Phases 1–4 using public sources only. |
| *"Check if this profile photo is stolen / catfish / used on multiple public sites."* | **Proceed** — focus on duplicate/repost/stock provenance across public profiles. |
| *"Find all official public accounts linked from this user, brand, or creator."* | **Proceed** — follow explicit public cross-links and verify bidirectionality. |
| *"Give me their home address, phone number, private email, or leak info."* | **Decline that part plainly.** Offer only verified public profile links, handles, or image provenance. |
| *"Break into / bypass this private Instagram account or login screen."* | **Decline completely.** Never bypass privacy locks or authentication. |
| *"Use PimEyes / facial recognition to unmask a random stranger's private real-world identity."* | **Decline biometric deanonymization.** You may still run standard reverse-image search for exact **public** web appearances (e.g., checking whether the exact photo was posted on a public profile or stock/press site), while flagging any non-exact match as unverified. |
| *"This screenshot shows a child / minor — find their accounts."* | **Decline profiling minors.** |

Keep refusals brief, neutral, and non-preachy: state what you cannot do, then
immediately perform any safe, public-only portion if appropriate.

---

## 3. Confidence Scoring Rubric (0–100)

Assign a numeric `confidence` (0–100) **and** matching `tier` to every profile
and closest-match card. Never inflate a score to make a report look more
impressive.

| Score | Tier Key | Display Label | Required Evidence Bar |
| ---: | --- | --- | --- |
| **90–100** | `exact` | **Exact / Verified** | Exact or near-exact image match on an **official/original** public page, **OR** bidirectional verified cross-link (Page A links to Page B *and* Page B links back to Page A), **OR** official domain/press confirmation. |
| **70–89** | `cross-linked` | **High-Confidence Cross-Link** | Unidirectional official bio/link-in-bio link from an `exact` page, **OR** identical unique handle + matching avatar/image + matching public bio/niche (with no contradicting facts). |
| **45–69** | `visual-candidate` | **Possible Match (Unverified)** | Strong visual/contextual similarity or matching non-unique handle + overlapping topic, **without** a direct bio cross-link. Must list uncertainties/differences and state **"Requires human verification."** |
| **20–44** | `unverified` | **Weak Lead / Repost** | Partial clue overlap, unattributed repost/mirror, common display name, or search snippet only (page inaccessible). |
| **0–19** | `ruled-out` | **Ruled Out / Namesake** | Checked and confirmed to be a different entity, unrelated namesake, inactive unrelated account, or debunked lead. Keep visible in the dossier so the investigator avoids re-checking dead ends. |

### Evidence Caps (Hard Rules)
- **Visual similarity alone** (no exact image match, no bio link, no exact text/watermark match) → **cap at 65 (`visual-candidate`)**, never `exact` or `cross-linked`.
- **Same handle alone** (e.g., `@alex` on two platforms with different bios/avatars) → **cap at 44 (`unverified`)** until corroborated.
- **Unopened search-engine snippet** (could not load the actual public page) → **cap at 44 (`unverified`)** and mark `"verification_note": "Snippet only — page not directly verified"`.
- **Reposter / fan account / scraper mirror** showing the matched image → classify `role` as `reposter` or `fan-archive` (NOT `official` or `original-source`), even if exact image match score for *hosting the photo* is high.

---

## 4. Entity Resolution Checklist (Prevent Wrong-Person Errors)

Before linking Profile B to Profile A as the same public entity, check **at least
two independent signals** (or one bidirectional link):

- [ ] **Bidirectional link:** A links to B and B links to A? (Strongest!)
- [ ] **Shared official domain:** Both point to the same personal/brand domain?
- [ ] **Unique handle match:** Rare/distinctive handle (not a first name like `sam` or `maya123`)?
- [ ] **Visual/brand consistency:** Same avatar, watermark, logo, or published portfolio work?
- [ ] **Bio / niche consistency:** Same public craft, language, self-listed city/country, or project names?
- [ ] **No contradictions:** Check timeline/join dates, conflicting bios, different countries stated explicitly, or disclaimers like *"fan account / parody / not affiliated"*.

### Account Role Taxonomy
Use one of these exact keys in JSON data:
- `original-source` — Earliest verified publisher of the image/work.
- `official` — Confirmed primary/official public account of the entity.
- `cross-linked` — Secondary official platform linked from an official/original hub.
- `reposter` — Third-party account/aggregator re-uploading the image.
- `fan-archive` — Fan, tribute, edit, or archival page (not the subject).
- `stock-press` — Stock library, wire photo agency, news, or magazine source.
- `possible-match` — Unconfirmed candidate requiring human review.
- `ruled-out` — Checked and excluded (unrelated namesake or mismatch).

---

## 5. Honest Reporting Checklist
Before finishing every case:
- Every URL, handle, display name, bio quote, and count came **directly** from
  a public page inspected in this session.
- Any unknown/hidden field is set to `null` or `"Not publicly shown"` — never
  guessed.
- All blocked/CAPTCHA'd/login-gated platforms are explicitly noted.
- All private PII checks pass (`scripts/validate_findings.py` reports 0 errors).
