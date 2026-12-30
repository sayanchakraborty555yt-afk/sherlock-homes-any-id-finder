# Report JSON Schema & Offline HTML Assembly

Sherlock Home turns every investigation into a **single, portable, offline
HTML + CSS + JavaScript dossier** containing zero API calls and zero external
CDN dependencies.

---

## 1. Two Ways to Build the HTML Dossier

### Option A — Automated Build (Python 3 stdlib only, zero installs)
1. Save your findings as `<case-id>.json` matching the schema below.
2. Validate schema, URL safety, confidence caps, and PII/API hygiene:
   ```bash
   python scripts/validate_findings.py <case-id>.json
   ```
3. Compile into one self-contained HTML file:
   ```bash
   python scripts/build_report.py <case-id>.json -o sherlock-dossier-<case-id>.html
   ```
4. Open `sherlock-dossier-<case-id>.html` in any browser (works offline via
   `file://` with zero network requests).

### Option B — Manual Assembly (AI tools without shell/Python access)
1. Read `assets/report-template.html`, `assets/report.css`, and `assets/report.js`.
2. Inline `report.css` in place of `{{INLINE_CSS}}`.
3. Inline `report.js` in place of `{{INLINE_JS}}`.
4. HTML-escape the case title in place of `{{CASE_TITLE}}`.
5. Serialize the validated JSON object in place of `{{DATA_JSON}}`, replacing:
   - `</script` (case-insensitive) → `<\/script`
   - `<!--` → `<\!--`
   - `\u2028` / `\u2029` → escaped `\\u2028` / `\\u2029`
6. Save or output the single `.html` file.

---

## 2. Top-Level JSON Schema

```json
{
  "schema_version": "1.0.0",
  "case": {
    "id": "SH-2026-001",
    "title": "Descriptive Investigation Title",
    "created_at": "2026-12-31T00:00:00Z",
    "scope": "Public open-web sources only (zero APIs, zero private data)",
    "status": "completed",
    "verdict": "exact-match-found",
    "summary": "Concise 2–4 sentence evidence-backed executive summary.",
    "seed_inputs": [
      {
        "type": "image",
        "label": "Uploaded studio portrait screenshot",
        "notes": "Cropped 4:5 portrait, no EXIF provided, watermark visible at bottom-right.",
        "thumbnail": "data:image/svg+xml;utf8,..."
      }
    ],
    "extracted_clues": [
      { "category": "watermark", "value": "Example text / logo clue", "source": "Visible bottom-right corner" }
    ],
    "limitations": [
      "Instagram follower grid required login and was not accessed.",
      "Yandex Images presented a CAPTCHA gate and was skipped."
    ],
    "next_best_clues": [
      "Optional: 1–3 non-private tie-breaker clues to ask the user when leads are weak or ambiguous."
    ]
  },
  "profiles": [
    {
      "id": "p-1",
      "platform": "Instagram",
      "handle": "@example_handle",
      "platform_user_id": null,
      "display_name": "Example Display Name",
      "url": "https://example.com/@example_handle",
      "role": "official",
      "tier": "exact",
      "confidence": 96,
      "verified_badge": true,
      "hop": 1,
      "bio_excerpt": "Short verbatim excerpt from the publicly visible bio.",
      "public_location": "City, Country (only if self-listed publicly)",
      "public_counts": {
        "followers": 12400,
        "following": null,
        "posts": 84,
        "as_of": "2026-12-31"
      },
      "public_business_contact": null,
      "public_links": [
        { "label": "Portfolio", "url": "https://portfolio.example" }
      ],
      "evidence": [
        "Exact image match on official public post",
        "Bidirectionally links to portfolio.example"
      ],
      "caveats": [],
      "discovered_via": "Google Lens exact match (Hop 1)",
      "image_match_type": "exact",
      "thumbnail": null
    }
  ],
  "closest_matches": [
    {
      "id": "m-1",
      "title": "Possible repost / visual match title",
      "platform": "Pinterest",
      "url": "https://pinterest.example/pin/12345",
      "match_type": "cropped-repost",
      "tier": "visual-candidate",
      "confidence": 62,
      "matched_clues": ["Same framing", "Matching jacket pattern"],
      "differences": ["Lower resolution", "No original credit in pin description"],
      "assessment": "Likely uncredited repost; requires human verification.",
      "thumbnail": null
    }
  ],
  "connections": [
    {
      "from": "seed",
      "to": "p-1",
      "label": "exact image match",
      "strength": "strong"
    },
    {
      "from": "p-1",
      "to": "p-2",
      "label": "bidirectional bio link",
      "strength": "strong"
    }
  ],
  "search_log": [
    {
      "phase": 1,
      "engine": "Google Lens",
      "query": "[uploaded image — full frame]",
      "status": "hits",
      "results_summary": "Found 2 exact public matches and 4 visual reposts.",
      "timestamp": "2026-12-31T00:01:00Z"
    }
  ]
}
```

---

## 3. Enumerated Field Values

| Field | Allowed Values |
| --- | --- |
| `case.status` | `completed`, `partial`, `needs-human-review`, `stopped-scope` |
| `case.next_best_clues` | Optional list of strings — specific non-private clues that would confirm or rule out top weak leads |
| `case.verdict` | `exact-match-found`, `cross-linked-found`, `possible-leads-only`, `no-match-found`, `scope-restricted` |
| `profiles[].role` | `original-source`, `official`, `cross-linked`, `reposter`, `fan-archive`, `stock-press`, `possible-match`, `ruled-out` |
| `profiles[].tier` | `exact`, `cross-linked`, `visual-candidate`, `unverified`, `ruled-out` |
| `profiles[].hop` | Integer `1`, `2`, or `3` (or `0` for a seed URL provided by the user) |
| `connections[].from` | `"seed"` or any valid `profiles[].id` / `closest_matches[].id` |
| `connections[].to` | Any valid `profiles[].id` / `closest_matches[].id` |
| `connections[].strength` | `strong`, `medium`, `weak`, `excluded` |
| `search_log[].phase` | `1`, `2`, `3` |
| `search_log[].status` | `hits`, `no-match`, `partial`, `blocked`, `manual-needed` |

---

## 4. Safety & URL Rules Enforced by Renderer + Validator

- **URL allowlist:** every `url` must start with `https://` or `http://`. Any
  `javascript:`, `vbscript:`, `file:`, or non-web scheme is rejected by
  `validate_findings.py` and rendered as inert plain text by `report.js`.
- **Thumbnails (optional):** keep `null` or use a safe `data:image/svg+xml;...`,
  `data:image/png;base64,...`, `data:image/jpeg;base64,...`,
  `data:image/webp;base64,...` data URI so the report works 100% offline. Avoid
  hotlinking random third-party URLs unless the user specifically wants online
  previews — remember offline reports stay zero-network by default!
- **No secrets or private PII:** `validate_findings.py` flags forbidden key
  names (`api_key`, `token`, `secret`, `password`, `ssn`, `home_address`,
  `private_phone`, `private_email`, `credit_card`, `license_plate`) and checks
  text values for common secret/SSN/card-like patterns.
- **Zero-API rendering:** `assets/report.js` performs zero `fetch()`,
  `XMLHttpRequest`, or WebSocket calls. All filtering, searching, sorting,
  connection graph drawing, clipboard copy, and JSON/Markdown exports run 100%
  locally in the browser.
- **CSP protection:** `assets/report-template.html` sets a strict
  `Content-Security-Policy` meta tag (`default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none';`)
  so the finished dossier cannot accidentally beacon data over the network!
