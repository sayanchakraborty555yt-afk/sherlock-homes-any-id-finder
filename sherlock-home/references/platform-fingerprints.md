# Platform Fingerprints, 3-Clue Triangulation & Anti-Trap Guide

When information is razor-thin, knowing **which app** a screenshot came from and
**how to intersect weak clues** saves 80% of wasted searches.

---

## 1. Visual App & Aspect-Ratio Fingerprint Guide

| Aspect Ratio / Visual Cue | Most Likely Public Source | High-Signal Follow-Up |
| --- | --- | --- |
| **9:16 vertical** + spinning disc / bottom-right handle / stacked right-side icons | **TikTok**, **Instagram Reels**, or **YouTube Shorts** | Read bottom watermark & caption font; check `site:tiktok.com`, `site:instagram.com/reel/`, `site:youtube.com/shorts/` |
| **4:5 portrait** + clean edge + minimal border | **Instagram Feed** or **Threads** | Check exact bio/post quotes; reverse-search uncropped frame |
| **2:3 vertical** + saved board text / rounded corners | **Pinterest** (often an uncredited repost!) | Never stop at Pinterest — reverse-search the pin itself to locate the original creator/portfolio |
| **1:1 square** (especially **< 320px** or circular mask) | **Profile Avatar** (Instagram / X / GitHub / LinkedIn / YouTube / WhatsApp) | Reverse-search the avatar across engines; many everyday users reuse the exact same avatar across apps! |
| **16:9 widescreen** + bold text / face-reaction / high contrast | **YouTube Thumbnail** or video frame | Search thumbnail title keywords on YouTube; check the channel's **About → Links** tab |
| **3:1 wide strip** | **X / Twitter Header Banner** | Often cropped from an uncredited artwork/photo — reverse-search the central strip |
| **1.91:1 card** with clean headline overlay | **LinkedIn / OpenGraph / Medium / Substack / News** | Search the exact headline words in quotes |
| **Heavy JPEG softening / double-black bars / green check vibe** | **Messaging screenshot or repost chain** (WhatsApp / Telegram / Story repost) | Run `python scripts/prep_image.py <file>` to flag compression lineage & trim borders |
| **Tiny diagonal grid / glossy stock lighting / "2024 stock" feel** | **Stock photo / wire agency** | Stop hunting a private person's profile — search Shutterstock/Getty/Unsplash/Pexels attribution |
| **Garbled small background text / impossible fingers / overly waxy skin / C2PA tag** | **AI-generated image** | Check `prep_image.py` provenance hints before assuming a real person/account exists |

---

## 2. The 3-Clue Triangulation Law (Turn Weak Clues Into Strong Leads)

A single weak clue finds 10,000 strangers. **Three independent weak clues**
often narrow down to **1–3 real public candidates**:

```text
Weak Clue #1 (partial name / handle fragment)
   ∩  Weak Clue #2 (public craft / object / hobby / app / event)
   ∩  Weak Clue #3 (city/region OR language OR year window OR bio phrase)
   ────────────────────────────────────────────────────────────────────
   → High-precision public shortlist (test each independently!)
```

Examples:
- `"arjun"` (too broad) → `"arjun" "sketch" "Pune" 2024` (actionable!)
- blurry cafe photo (too broad) → `"[shop sign text]" "[city]" instagram` (finds location tag / public event posts!)
- partial username `"kiran_"` + `"drum cover"` → run `generate_queries.py --handle kiran --keyword "drum cover" --year 2025`
- single comment screenshot (no username) → `"exact 5-word window"` across `site:reddit.com`, `site:x.com`, `site:youtube.com`, `site:threads.net`

---

## 3. Global & Multi-Language Search Tactics

If clues point outside English-speaking regions:
1. **Search both scripts:** Romanized/Latin spelling **and** native script (e.g., Devanagari, Bengali, Arabic, Cyrillic, Hangul, Kanji/Kana, Hanzi, Thai).
2. **Swap spelling conventions:** `ph`↔`f`, `w`↔`v`, `ee`↔`i`, `oo`↔`u`, `aa`↔`a`, `k`↔`c`, doubled consonants (`sharma`/`sharmaa`, `mohamed`/`muhammad`).
3. **Include regional public platforms when relevant** (strictly public pages, no logins):
   - **Japan:** X/Twitter, Pixiv, Note.com, Hatena
   - **South Asia:** Instagram, YouTube, LinkedIn, GitHub, Reddit (`r/india` etc.), ShareChat/Josh public web pages
   - **Europe / CIS:** VK public pages, Habr, Behance, Telegram public channels (`site:t.me/s/` only public web previews)
   - **Developer / Design / Academic:** GitHub, GitLab, Devpost, Kaggle, Google Scholar, ORCID, ResearchGate, Medium, Substack, ArtStation, DeviantArt, Flickr, 500px, Unsplash

---

## 4. The 7 Classic OSINT Traps (Check Before Reporting!)

1. **The Repost Trap:** Pinterest, Tumblr, wallpaper sites, and fan reels often rank **above** the original creator — always hunt the oldest timestamp and full-resolution version.
2. **The Namesake Trap:** Two totally different people can share `@alex_art` or `"Priya Nair"`. Check **≥ 2 independent signals** (or a bidirectional link) before merging.
3. **The Mirror-Flip Trap:** Front-camera selfies and TikTok reposts are often horizontally flipped, breaking reverse-image matching — test the `_unmirrored.png` copy from `prep_image.py`.
4. **The Stolen-Photo / Catfish Trap:** An exact match on a random public profile does NOT automatically prove that account owns the photo — compare join dates, other posts' consistency, bio links, and earliest-indexed source!
5. **The Parody / Fan / Tribute Trap:** Always read the bio for *"fan"*, *"updates"*, *"archive"*, *"parody"*, *"unofficial"*, *"daily"* before labeling an account `official`.
6. **The AI / Stock Trap:** Don't waste 20 queries chasing a real Instagram ID for an AI portrait or Unsplash stock model.
7. **The Confirmation-Bias Trap:** When evidence is thin, **refuse to pretend certainty**. Report competing hypotheses (`Candidate A`, `Candidate B`) and ask for the 1–2 missing tie-breaker clues.
