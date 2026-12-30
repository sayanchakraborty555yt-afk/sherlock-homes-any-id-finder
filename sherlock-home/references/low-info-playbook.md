# Low-Info & Sparse-Clue Escalation Playbook

Real cases rarely come with a clean URL, full name, and sharp photo. Often you
only get **one blurry screenshot, a cropped avatar, a partial handle, or two
words of context** — for an everyday person, a small account, a creator, or a
brand. This playbook turns tiny inputs into systematic, **zero-API, public-only**
investigation passes.

> **Golden Rule:** When clues are scarce, **never quit after 1–2 queries** and
> **never force a guess**. Run all 5 escalation rounds, separate competing
> hypotheses cleanly, and tell the user the exact next public clue that would
> break the tie.

---

## 1. The 5-Round Sparse-Input Escalation Engine

Do not declare `no-match-found` until you have executed (or logged as blocked)
each applicable round:

1. **Round 1 — Multi-Engine Exact & Safe-Crop Pass**
   - Full image across Google Lens / Google Images, Bing Visual Search, Yandex
     Images, and TinEye.
   - Retry **transformed/context crops** (always avoiding biometric face-crop
     deanonymization engines):
     - Strip black bars, phone status bars, and app borders (16:9 / 9:16 padding).
     - Un-mirror flipped images (check backwards shirt text, clocks, UI icons).
     - Crop **object / logo / poster / background landmark** separately from the
       person.
     - Crop **watermark / sticker / corner overlay** separately.
2. **Round 2 — 12-Point Micro-Clue Forensic Audit**
   Zoom in mentally (or with vision) and record even 30% clues as *tentative*:
   - **1. Watermarks & tiny glyphs:** corner logos, TikTok/Reels/CapCut/VSCO/Snapchat marks, photographer signatures.
   - **2. Background & reflected text:** signs, jerseys, laptops, books, badges, wristbands, banners, cup sleeves.
   - **3. UI chrome & screenshot DNA:** iOS/Android clock style, font, rounded card corners, comment/like icon shapes, aspect ratio (identifies *which app* it came from!).
   - **4. Compression & crop lineage:** heavy JPEG blocking / double-border hints at a repost chain vs. sharp original upload.
   - **5. Venue & public architecture:** stage trussing, gallery lighting, auditorium seats, sports turf, street/transit style (*general city/country/venue level only — never private home addresses*).
   - **6. Climate, flora & infrastructure cues:** trees, plugs/outlets, road markings, left/right-hand traffic (*region narrowing only*).
   - **7. Brands, props & gear:** guitar headstock, camera strap, headphones, sneaker colorway, jacket patch, team kit, microphone model.
   - **8. General observable style & scene clues:** hair color/style, outfit palette, eyewear, accessories, studio vs. outdoor lighting (*strictly text search descriptors — never proof of identity*).
   - **9. Date / era hints:** clothing season, holiday decor, old app UI layouts, event year on posters/wristbands.
   - **10. Framing & photo purpose:** circular avatar crop (profile pic!), mirror selfie, webinar frame, stage press shot, team photo, candid event photo.
   - **11. Language & script hints:** visible letters, accents, local shop wording, keyboard layout, regional brands.
   - **12. Negative clues (what it is NOT):** no stock watermark, non-studio lighting, local amateur camera, or AI-artifact cues (malformed text, inconsistent reflections/hands).
3. **Round 3 — Hypothesis Split & Query Permutation**
   - Write **2–5 explicit competing hypotheses** (e.g., *H1: small regional creator reposted on Instagram*, *H2: local sports club/event photo*, *H3: old renamed handle*, *H4: stock/AI-generated image*).
   - Run `scripts/generate_queries.py` (when shell is available) to generate a
     prioritized matrix of handle mutations, `site:` dorks, bio-hub queries,
     rename phrases, and noise-excluding queries.
   - Test **multi-language / transliterated** spellings whenever Round 2 hints
     at a non-English region or script.
4. **Round 4 — Indirect / Secondary-Source Pivot (Find the Mention, Not Just the Profile)**
   When the profile itself doesn't rank in search (common for everyday or small
   accounts!), search **where other public pages talk about or credit them**:
   - **Event & community galleries:** marathon/tournament rosters, meetup
     albums, conference speaker/attendee pages, college fest/club public pages,
     photographer portfolio posts (`"event name" "photographer" OR "gallery" OR "album"`).
   - **Third-party mentions:** podcast show notes, blog guest posts, YouTube
     video descriptions/credits, Reddit comments, public GitHub READMEs/commits,
     design showcase credits, local news quotes.
   - **Renamed / deleted public accounts:**
     - `"@old_handle" ("new account" OR "formerly" OR "moved to" OR "aka")`
     - Wayback Machine URL check (`https://web.archive.org/web/*/<public-url>`)
       to inspect archived public portfolios, Linktrees, or bio pages (read
       public snapshots only; never hunt leaked/private content).
   - **Bio-link hubs:** `(site:linktr.ee OR site:beacons.ai OR site:carrd.co OR site:bento.me OR site:solo.to OR site:lnk.bio) "<clue>"`
5. **Round 5 — Cluster, Disambiguate & Request the Tie-Breaker Clue**
   - Group ambiguous hits into distinct entity clusters (`Candidate A`,
     `Candidate B`, `Ruled-Out Cluster C`). Never merge two different people!
   - Keep visual-only or single-signal hits capped at `visual-candidate` (≤ 65)
     or `unverified` (≤ 44).
   - Populate `case.next_best_clues` with **1–3 specific, low-effort clues** the
     user could share to crack the tie (see Section 5 below).

---

## 2. Scenario Playbook by Input Type

### Scenario A — One Image Only (Zero Text)
1. Run Round 1 (full image + un-mirrored + stripped border + 2–3 context crops).
2. Complete the 12-point micro-clue table (even 2–3 tiny details cut noise dramatically).
3. Identify the **app/source format** first (square avatar? 9:16 Reel? portrait editorial? web thumbnail?).
4. Search the **background/event/object alone** before searching the person — public event pages often list names/tags or link to the original photographer.
5. Check **AI-generated / stock clues** so you don't waste hours hunting a real person who doesn't exist!

### Scenario B — Tiny Partial Handle or Username (e.g., `"maya"`, `"alex_9"`, `"something like rishav.fx"`)
1. Generate realistic handle variants using `scripts/generate_queries.py`:
   - Delimiter swaps: `firstlast`, `first.last`, `first_last`, `first-last`
   - Common public creator/social affixes: `its`, `iam`, `real`, `the`, `official`, `_art`, `_fx`, `_dev`, `_studio`, `_ig`, `_yt`
   - Phonetic / spelling swaps: doubled letters, `ph`↔`f`, `k`↔`c`, `z`↔`s`, vowel drops
2. Pair every short/common handle with **at least one public anchor token** (city/region, craft/niche, language, app, hashtag, caption word, event year).
3. Search **bio-link aggregators first** — one Linktree hit often unlocks 5+ accounts simultaneously!
4. Run **cross-platform exact-bio echoes**: once you read one bio sentence, search `"that exact phrase"` (in quotes) to find mirror profiles using the same bio under a *completely different handle*.

### Scenario C — Name Only (High-Ambiguity Common Name)
1. Never assume the #1 search result is the right person!
2. Inspect the top 5–10 public results and tally distinct **public occupations / cities / languages**.
3. Run iterative subtraction (`"Name" -famous_person_topic -unrelated_city`) to uncover smaller/everyday accounts buried under celebrities or news articles.
4. Present distinct clusters as separate candidates (`tier: "unverified"`, explaining what discriminator is missing).

### Scenario D — One Short Caption / Comment Fragment
1. Search exact quote in quotes (`"fragment"`), then **wildcard / 3–5 word sliding windows** if punctuation or typos might differ.
2. Check platform-specific syntax: `site:reddit.com`, `site:x.com`, `site:instagram.com/p/`, `site:tiktok.com`, `site:youtube.com`, `site:threads.net`.
3. Look for **replies / quote-posts / reposts** citing the original author's `@handle`.

### Scenario E — Dead Link / Renamed / Deactivated Public Account
1. Search the exact old URL or `@handle` in quotes across the general web to find third-party citations, screenshots, or repost credits mentioning a new handle.
2. Query `("old_handle" OR "old_url") ("moved" OR "new" OR "formerly" OR "previously" OR "renamed")`.
3. Check the public Wayback Machine index URL (`https://web.archive.org/web/*/<public-url>`) for previously public bio links or portfolio domains.
4. Respect privacy: if a public account was intentionally deleted and no public repost remains, simply record `no-match-found` / `partial`.

---

## 3. Indirect Pivot & "Bio Echo" Tactics (High Power for Everyday Accounts)

Everyday users frequently reuse small public fingerprints across platforms even
when their usernames change:

- **Unique bio line / motto / joke:** Quote a distinctive 4–8 word phrase from a
  public bio or pinned caption across search engines.
- **Unique emoji sequence:** Some search engines match literal emoji strings
  paired with a first name or niche.
- **Avatar / banner reuse:** Run a reverse-image search on the matched public
  account's *public profile picture or banner* to discover unlinked accounts
  reusing the same image (never send private face crops to biometric trackers).
- **Custom link or referral code:** Search the exact public domain, Etsy/Gumroad/Ko-fi
  slug, Behance/GitHub username, or Discord invite vanity text shown in a public bio.
- **Consistent project / hashtag / team name:** Everyday people often show up
  in public hackathon rosters, local sports brackets, music credits, university
  clubs, charity runs, or community forum threads.

---

## 4. Handling Low-Quality / Ambiguous Results Honestly

When total clues remain thin, **resist confirmation bias**:
- **Never** merge two profiles with only a shared common name, similar hair, or
  common handle (`@sam99`).
- Use explicit **contradiction checks**: stated city/country, language, account
  era, craft/hobby, bio tone, verified disclaimers (*"fan page"*, *"not the
  real..."*).
- If two candidates tie, report **both** with clear pros/cons and `tier: "visual-candidate"` or `"unverified"`.

---

## 5. High-Value "Next Best Clues" to Ask the User

When a case ends with `possible-leads-only`, `partial`, or `no-match-found`,
always include 1–3 concrete, non-private tie-breaker questions in both your
reply and `case.next_best_clues`:

- *"Which app or website did you originally see this image/post on?"*
- *"Roughly what year or event/season was it posted?"*
- *"Do you remember any single word from the caption, bio, watermark, or username (even partial spelling)?"*
- *"Can you share an uncropped version (only if public — keep private chats/PII cropped out)?"*
- *"What country, language, or niche/hobby (e.g., photography, gaming, college fest, music) relates to the post?"*
- *"Are either of Candidate A or Candidate B visibly the wrong person/topic so we can rule them out?"*
