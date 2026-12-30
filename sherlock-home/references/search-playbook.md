# Search Playbook — Zero-API Reverse Image & Cross-Platform Pivot

This playbook guides any AI tool with built-in web search or browser UI access.
**No APIs, no API keys, no scrapers, no login/CAPTCHA bypasses.**

---

## 1. Phase 1 — Multi-Engine Reverse Image Search

Run these standard public web UIs in order. If your AI environment cannot upload
an image directly to a browser form, record that engine as `manual-needed` in
the Search Log, provide the user the exact engine URL to run once, and pivot
straight into Phase 2 text/context searches.

| Order | Engine | Public Entry URL | Best For | What to Check |
| ---: | --- | --- | --- | --- |
| 1 | **Google Lens / Google Images** | `https://images.google.com/` | Broadest web, social, creator, news, product, and landmark matches | **Exact matches**, **Visual matches**, **Find image source**, **About this image** (earliest sighting & context) |
| 2 | **Bing Visual Search** | `https://www.bing.com/visualsearch` | Editorial, Pinterest, media embeds, products, and mirrored web copies | **Pages including this image**, **Looks like**, source domain dates |
| 3 | **Yandex Images** | `https://yandex.com/images/` | Strong visual-layout, international, cropped, and re-uploaded web copies | **Sites** list, higher-resolution originals, similar thumbnails |
| 4 | **TinEye** | `https://tineye.com/` | Exact pixel/edited duplicates and chronological provenance | Sort by **Oldest** to separate original publisher from reposters |

### Context-Safe Crop & Variant Strategy
If the full image produces zero exact matches:
1. **Watermark / `@handle` / UI header crop** — isolates repost stamps, TikTok/Reels overlays, or photographer signatures.
2. **Logo / Graphic / Jersey / Clothing print crop** — locates brands, merch drops, sports clubs, bands, or university/event teams.
3. **Poster / Banner / Screen / Artwork crop** — finds exhibitions, conferences, concerts, album covers, or wallpapers.
4. **Public landmark / venue / backdrop crop** — narrows city, studio, stage, or event (never private residences or home exteriors).
5. **Orientation & aspect check** — remember social screenshots often crop to 9:16 or 4:5, add letterbox bars, or mirror-flip selfies; mentally un-flip visible text/logos before searching.

> **Important Boundary:** Do **not** upload a private person's face crop to
> dedicated facial-recognition deanonymization engines (e.g., PimEyes-style
> biometric trackers). Standard full-image and context-crop reverse-image
> searches work for both everyday/non-famous public accounts and public figures.

### Handling CAPTCHAs, Bot Gates & Login Walls
- If an engine shows a CAPTCHA, "verify you are human", proof-of-work gate, or
  mandatory login wall: **stop immediately on that engine**.
- Log it with `"status": "blocked"` and a short plain-language reason (e.g.,
  `"CAPTCHA gate encountered"` or `"Login required to view posts"`).
- Continue on the remaining unblocked public engines, or ask the user to inspect
  that single engine themselves if necessary.

---

## 2. Phase 2 — Deep Contextual & Visual Clue Search Matrix

> **Sparse / Minimal Inputs?** Combine this matrix with the 5-Round Escalation
> Engine, handle permutations, indirect event/archive pivots, and bio-echo
> tactics in [low-info-playbook.md](./low-info-playbook.md), or run
> `python scripts/generate_queries.py` to build a prioritized query list locally.

When Phase 1 returns no exact source or only unattributed reposts, systematically
document every **non-biometric, publicly visible clue**:

| Clue Category | What to Extract | Example Search Terms |
| --- | --- | --- |
| **OCR / Text in Image** | Handles, captions, subtitles, slogans, book/album titles, watermarks, credits | `"exact quote from caption"`, `"@partial_handle"`, `"watermark text"` |
| **Platform UI Chrome** | Aspect ratio, overlay font, Reels/Shorts/TikTok icons, screenshot timestamp, comment count | `"exact tweet text" site:x.com`, `"video title" site:youtube.com` |
| **Clothing / Gear / Brand** | Logo, jersey number/team, designer piece, camera strap, headphones, stage instrument | `"brand" "event" "collection"`, `"team" "#12" jersey photo` |
| **Setting / Venue / Event** | Stage lighting, press wall logos, festival backdrop, recognizable monument, café/gallery signage (public venues only) | `"conference name" 2025 speaker photo`, `"venue name" press shot` |
| **Media Format / Provenance** | Stock watermark, editorial credit, film still, game/anime frame, magazine scan, AI-generation artifacts | `"editorial credit" photo`, `"magazine name" issue cover` |
| **General Observable Style & Scene Clues** *(everyday public posts, creators, brands, editorial, or public figures — text queries only)* | Hair color/style, outfit palette, eyewear, accessories, setting/lighting, props | `"marathon" "green windbreaker" photo`, `"conference speaker" "blue bob" photo`, `"coffee shop" "vintage film" portrait` |

> **Never** use private-person identifiers such as license plates, house
> numbers, street addresses of residences, badge barcodes, ID cards, or personal
> mail labels.

### High-Signal Web Search Dorks (Zero-API Standard Search Operators)
Replace placeholders in brackets with **verified clues extracted from the image
or public hits** (never guess private details):

```text
# Exact caption / bio / watermark lookup
"[exact caption or bio phrase]"
"[watermark text]" OR "[photographer credit]"

# Exclude noisy repost aggregators when hunting the original source
"[subject or event]" -pinterest -wallpaper -freepik -tiktok

# Handle permutations across public platforms
"[handle]" (instagram OR tiktok OR youtube OR x OR twitter OR linkedin OR github)
site:instagram.com "[handle]"
site:x.com "[handle]" OR site:twitter.com "[handle]"
site:threads.net "[handle]"
site:tiktok.com "@[handle]"
site:youtube.com "[handle]" OR "[display name]"
site:linkedin.com/in "[display name]" "[public city or role]"
site:github.com "[handle]"
site:reddit.com "[handle]" OR "[exact phrase]"
site:facebook.com "[display name]" "[public page keyword]"
site:behance.net "[handle]" OR "[display name]"
site:dribbble.com "[handle]" OR "[display name]"
site:pinterest.com "[handle]" OR "[exact title]"
site:medium.com "[handle]" OR "[display name]"
site:substack.com "[handle]" OR "[display name]"
site:twitch.tv "[handle]"
site:soundcloud.com "[handle]"

# Bio link aggregators (highest-signal cross-platform hubs!)
(site:linktr.ee OR site:beacons.ai OR site:carrd.co OR site:bento.me OR site:solo.to OR site:lnk.bio) "[handle]"
(site:linktr.ee OR site:beacons.ai OR site:carrd.co OR site:bento.me) "[display name]" "[public niche]"

# Public-figure / press / stock provenance
"[event or brand]" "[year]" (press OR interview OR photoshoot OR portfolio)
"[display name]" (site:imdb.com OR site:wikipedia.org OR site:wikidata.org)
```

---

## 3. Phase 3 — Cross-Platform Pivot Protocol ("Follow the Thread")

When you find a credible public match (`visual-candidate` or stronger), pivot
systematically instead of stopping at one platform:

1. **Hop 0 → Seed Input:** The uploaded image / user-supplied public clues.
2. **Hop 1 → Primary Matches:** Direct reverse-image hits or top search matches.
   - Check *who posted it*: is this the original creator, photographer, brand,
     news outlet, official social profile, or a reposter/fan account?
   - Read the **public page metadata**: canonical URL, `@handle`, any visibly
     displayed user/channel ID, display name, bio text, pinned links, credits,
     verification badge, and visible public counts (record date as `as_of`).
3. **Hop 2 → Explicit Cross-Links:** Follow every public URL listed in the Hop 1
   bio, link-in-bio page (`linktr.ee`, `beacons.ai`, `carrd.co`, personal
   domain), YouTube "Links" tab, GitHub profile README, or Instagram/X/Threads
   cross-reference.
   - **Check bidirectionality!** If Platform A links to Platform B *and*
     Platform B links back to Platform A, upgrade both to `exact` (90–100) for
     cross-identity linkage.
4. **Hop 3 → Handle & Signature-Phrase Expansion:** For the highest-confidence
   handle(s), run the platform `site:` dorks above to locate any unlinked public
   accounts (e.g., an official Behance, Reddit, Threads, or Substack).
   - Compare **public bio wording**, **avatar/banner image**, **linked domain**,
     and **public content niche** before assigning confidence.
   - **Separate namesakes!** If `@example_handle` on GitHub belongs to a totally
     different person than `@example_handle` on Instagram, keep it in the
     dossier with tier `ruled-out` (and explain why) instead of merging them.
5. **Respect Platform Boundaries:**
   - **Instagram / Facebook / LinkedIn / TikTok / X** frequently restrict full
     profile browsing behind login walls. Inspect **only** the publicly visible
     search snippet, public preview header, or publicly accessible page. Never
     log in, use stolen cookies, or suggest private-viewer exploits.
   - Record restricted platforms clearly in the Search Log (`status: "partial"`
     or `"blocked"`).

---

## 4. Platform Public Identifier Checklist

What to capture *only when publicly visible on the open page*:

| Platform | Public URL Pattern | Public Handle / ID | Public Metadata Allowed |
| --- | --- | --- | --- |
| **Instagram** | `https://www.instagram.com/<handle>/` | `@<handle>` | Display name, public bio, verified badge, public link-in-bio, visible follower/post counts (dated) |
| **X / Twitter** | `https://x.com/<handle>` | `@<handle>` | Display name, public bio, location text (city/country only if self-listed publicly), website link, verified badge |
| **Threads** | `https://www.threads.net/@<handle>` | `@<handle>` | Display name, public bio, linked Instagram indicator |
| **TikTok** | `https://www.tiktok.com/@<handle>` | `@<handle>` | Display name, public bio, visible link-in-bio, public follower/like counts (dated) |
| **YouTube** | `https://www.youtube.com/@<handle>` or `/channel/UC...` | `@<handle>` & `UC...` channel ID (if public in URL) | Channel name, public About text, public linked sites, visible subscriber/video count |
| **LinkedIn** | `https://www.linkedin.com/in/<slug>/` | `<slug>` | Public headline, public role/org, public city/country, public creator links (do **not** scrape gated data) |
| **GitHub** | `https://github.com/<username>` | `@<username>` | Display name, public bio, public repos count, public blog/social links, orgs |
| **Reddit** | `https://www.reddit.com/user/<username>/` | `u/<username>` | Public display name, public bio, public links, public karma (dated) |
| **Facebook (Public)** | `https://www.facebook.com/<page>/` | `<page>` slug | Public Page name, category, public bio, public website link |
| **Behance / Dribbble** | `behance.net/<user>` / `dribbble.com/<user>` | `<user>` | Name, creative discipline, public portfolio link |
| **Personal Website / Portfolio** | `https://<domain>/` | domain name | Site title, public About/Press bio, outbound social links, published press/business email if explicitly listed for inquiries |
| **Link-in-Bio Hub** | `linktr.ee/<user>`, `beacons.ai/<user>`, `carrd.co` | `<user>` | All explicitly linked public profile URLs |
