#!/usr/bin/env python3
"""Generate a prioritized zero-API search-dork, handle-permutation & HTML launchpad (v2).

Pure Python 3 standard library. Makes ZERO network/API calls.
Designed for sparse-input Sherlock Home investigations (anyone's public web presence).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

PLATFORMS_TIERED = [
    ("Tier 1 · Core Social", [
        ("Instagram", "site:instagram.com"),
        ("X / Twitter", "(site:x.com OR site:twitter.com)"),
        ("Threads", "site:threads.net"),
        ("TikTok", "site:tiktok.com"),
        ("YouTube", "site:youtube.com"),
        ("LinkedIn (Public)", "site:linkedin.com/in"),
        ("Facebook (Public)", "site:facebook.com"),
        ("Reddit", "site:reddit.com"),
        ("Telegram (Public Web)", "site:t.me/s"),
    ]),
    ("Tier 2 · Creator & Portfolio Hubs", [
        ("Behance", "site:behance.net"),
        ("Dribbble", "site:dribbble.com"),
        ("ArtStation", "site:artstation.com"),
        ("DeviantArt", "site:deviantart.com"),
        ("Pinterest", "site:pinterest.com"),
        ("Flickr", "site:flickr.com"),
        ("500px", "site:500px.com"),
        ("Unsplash", "site:unsplash.com"),
        ("Pexels", "site:pexels.com"),
        ("Gumroad", "site:gumroad.com"),
        ("Ko-fi", "site:ko-fi.com"),
        ("Patreon", "site:patreon.com"),
    ]),
    ("Tier 3 · Code, Writing, Audio & Streaming", [
        ("GitHub", "site:github.com"),
        ("GitLab", "site:gitlab.com"),
        ("Devpost", "site:devpost.com"),
        ("Kaggle", "site:kaggle.com"),
        ("Medium", "site:medium.com"),
        ("Substack", "site:substack.com"),
        ("Dev.to", "site:dev.to"),
        ("Twitch", "site:twitch.tv"),
        ("SoundCloud", "site:soundcloud.com"),
        ("Bandcamp", "site:bandcamp.com"),
        ("Spotify", "site:open.spotify.com"),
    ]),
    ("Tier 4 · Public Reference & Communities", [
        ("Wikipedia", "site:wikipedia.org"),
        ("IMDb", "site:imdb.com"),
        ("Eventbrite", "site:eventbrite.com"),
        ("Meetup", "site:meetup.com"),
        ("Letterboxd", "site:letterboxd.com"),
        ("Goodreads", "site:goodreads.com"),
        ("Steam (Public)", "site:steamcommunity.com"),
    ]),
]

BIO_HUBS = (
    "(site:linktr.ee OR site:beacons.ai OR site:carrd.co OR site:bento.me "
    "OR site:solo.to OR site:lnk.bio OR site:bio.link OR site:allmylinks.com)"
)

PUBLIC_PREFIXES = ("its", "iam", "real", "the")
PUBLIC_SUFFIXES = ("official", "studio", "hq", "art", "dev", "ig", "yt", "tv", "live")
NOISE_EXCLUSIONS = "-pinterest -wallpaper -freepik -vecteezy -shutterstock"

MAX_VARIANTS = 36


def sanitize_token(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().replace('"', ""))


def dedupe_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        key = item.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(item.strip())
    return out


def generate_fuzzy_swaps(base: str) -> list[str]:
    swaps: list[str] = []
    rules = [
        ("ph", "f"),
        ("f", "ph"),
        ("ck", "k"),
        ("z", "s"),
        ("s", "z"),
        ("w", "v"),
        ("v", "w"),
        ("ee", "i"),
        ("oo", "u"),
        ("aa", "a"),
        ("0", "o"),
        ("1", "i"),
        ("3", "e"),
    ]
    for src, dst in rules:
        if src in base:
            swaps.append(base.replace(src, dst))
    # Collapse repeated letters (e.g., "sharmaa" -> "sharma")
    collapsed = re.sub(r"([a-z])\1+", r"\1", base)
    if collapsed != base:
        swaps.append(collapsed)
    return swaps


def generate_handle_variants(
    handle: str | None, name: str | None, keywords: list[str], fuzzy: bool = False
) -> list[str]:
    raw_candidates: list[str] = []

    if handle:
        clean = re.sub(r"[^a-z0-9._-]+", "", handle.strip().lstrip("@").lower())
        if clean:
            raw_candidates.append(clean)
            parts = [p for p in re.split(r"[._-]+", clean) if p]
            if len(parts) >= 2:
                raw_candidates.extend(
                    ["".join(parts), ".".join(parts), "_".join(parts), "-".join(parts)]
                )
            base = "".join(parts) if parts else clean
            if base:
                if fuzzy:
                    raw_candidates.extend(generate_fuzzy_swaps(base))
                    for p_idx, p in enumerate(parts):
                        for sw in generate_fuzzy_swaps(p)[:2]:
                            alt = parts[:p_idx] + [sw] + parts[p_idx + 1 :]
                            raw_candidates.append("_".join(alt))
                            raw_candidates.append("".join(alt))
                for pfx in PUBLIC_PREFIXES:
                    if not base.startswith(pfx):
                        raw_candidates.append(f"{pfx}{base}")
                        raw_candidates.append(f"{pfx}_{base}")
                for sfx in PUBLIC_SUFFIXES:
                    if not base.endswith(sfx):
                        raw_candidates.append(f"{base}{sfx}")
                        raw_candidates.append(f"{base}_{sfx}")
                        raw_candidates.append(f"{base}.{sfx}")
                if not fuzzy:
                    for src, dst in (("ph", "f"), ("ck", "k"), ("z", "s")):
                        if src in base:
                            raw_candidates.append(base.replace(src, dst))

    if name:
        n_parts = [re.sub(r"[^a-z0-9]+", "", p.lower()) for p in name.split()]
        n_parts = [p for p in n_parts if p]
        if len(n_parts) >= 2:
            first, last = n_parts[0], n_parts[-1]
            raw_candidates.extend(
                [
                    f"{first}{last}",
                    f"{first}.{last}",
                    f"{first}_{last}",
                    f"{first}-{last}",
                    f"{first[0]}{last}",
                    f"{first[0]}.{last}",
                    f"{first}{last[0]}",
                    f"{last}{first}",
                ]
            )
            if fuzzy:
                for sw in generate_fuzzy_swaps(first)[:2]:
                    raw_candidates.append(f"{sw}{last}")
                    raw_candidates.append(f"{sw}_{last}")
                for sw in generate_fuzzy_swaps(last)[:2]:
                    raw_candidates.append(f"{first}{sw}")
                    raw_candidates.append(f"{first}_{sw}")
            for kw in keywords[:2]:
                kw_slug = re.sub(r"[^a-z0-9]+", "", kw.lower())
                if kw_slug:
                    raw_candidates.append(f"{first}_{kw_slug}")
                    raw_candidates.append(f"{first}{last}_{kw_slug}")
        elif len(n_parts) == 1:
            base = n_parts[0]
            raw_candidates.append(base)
            if fuzzy:
                raw_candidates.extend(generate_fuzzy_swaps(base))
            for kw in keywords[:3]:
                kw_slug = re.sub(r"[^a-z0-9]+", "", kw.lower())
                if kw_slug:
                    raw_candidates.append(f"{base}_{kw_slug}")
                    raw_candidates.append(f"{base}.{kw_slug}")

    return dedupe_keep_order(raw_candidates)[:MAX_VARIANTS]


def build_sliding_windows(phrase: str, window_size: int = 4) -> list[str]:
    words = [w for w in phrase.split() if w]
    if len(words) <= window_size:
        return []
    windows: list[str] = []
    step = 2 if len(words) > 8 else 1
    for i in range(0, len(words) - window_size + 1, step):
        windows.append(" ".join(words[i : i + window_size]))
    # Ensure final tail window is always included
    tail = " ".join(words[-window_size:])
    if tail not in windows:
        windows.append(tail)
    return windows[:6]


def build_query_plan(
    *,
    name: str | None = None,
    handle: str | None = None,
    keywords: list[str] | None = None,
    location: str | None = None,
    phrase: str | None = None,
    url: str | None = None,
    years: list[str] | None = None,
    after: str | None = None,
    before: str | None = None,
    exclude_terms: list[str] | None = None,
    exclude_aggregators: bool = False,
    fuzzy: bool = False,
) -> dict[str, Any]:
    kws = [sanitize_token(k) for k in (keywords or []) if sanitize_token(k)]
    yrs = [sanitize_token(y) for y in (years or []) if re.fullmatch(r"(19|20)\d{2}", y.strip())]
    excl = [sanitize_token(e).lstrip("-") for e in (exclude_terms or []) if sanitize_token(e)]
    excl_str = " ".join(f'-"{e}"' if " " in e else f"-{e}" for e in excl)

    date_parts: list[str] = []
    if after and re.fullmatch(r"\d{4}(-\d{2}-\d{2})?", after.strip()):
        date_parts.append(f"after:{after.strip()}")
    if before and re.fullmatch(r"\d{4}(-\d{2}-\d{2})?", before.strip()):
        date_parts.append(f"before:{before.strip()}")
    date_str = " ".join(date_parts)

    clean_name = sanitize_token(name) if name else None
    clean_handle = sanitize_token(handle).lstrip("@") if handle else None
    clean_loc = sanitize_token(location) if location else None
    clean_phrase = sanitize_token(phrase) if phrase else None
    clean_url = url.strip() if url else None

    anchor_parts: list[str] = []
    if clean_loc:
        anchor_parts.append(f'"{clean_loc}"')
    anchor_parts.extend(f'"{k}"' for k in kws[:3])
    anchor_str = " ".join(anchor_parts)

    variants = generate_handle_variants(clean_handle, clean_name, kws, fuzzy=fuzzy)
    primary_id = clean_handle or (variants[0] if variants else None)

    def finish(q: str, *, allow_pinterest: bool = False, include_dates: bool = True) -> str:
        mods = excl_str
        if include_dates and date_str:
            mods = " ".join(s for s in (mods, date_str) if s).strip()
        if exclude_aggregators:
            agg = NOISE_EXCLUSIONS.replace("-pinterest ", "") if allow_pinterest else NOISE_EXCLUSIONS
            mods = " ".join(s for s in (mods, agg) if s).strip()
        return f"{q} {mods}".strip() if mods else q.strip()

    groups: list[dict[str, Any]] = []

    # 1. Bio-Link Hubs & Broad Discovery
    broad_queries: list[dict[str, str]] = []
    if clean_handle:
        broad_queries.append({"label": "Bio Hubs (Handle)", "query": finish(f'{BIO_HUBS} "{clean_handle}"')})
        broad_queries.append({"label": "Cross-Platform Broad", "query": finish(f'"{clean_handle}" (instagram OR tiktok OR youtube OR x OR twitter OR linkedin OR github OR reddit)')})
        if anchor_str:
            broad_queries.append({"label": "Handle + Anchors", "query": finish(f'"{clean_handle}" {anchor_str}')})
    if clean_name:
        if anchor_str:
            broad_queries.append({"label": "Bio Hubs (Name + Anchors)", "query": finish(f'{BIO_HUBS} "{clean_name}" {anchor_str}')})
            broad_queries.append({"label": "Name + Anchors", "query": finish(f'"{clean_name}" {anchor_str}')})
        else:
            broad_queries.append({"label": "Bio Hubs (Name)", "query": finish(f'{BIO_HUBS} "{clean_name}"')})
            broad_queries.append({"label": "Name + Profile Keywords", "query": finish(f'"{clean_name}" (profile OR portfolio OR bio OR linktree OR instagram)')})
    if clean_phrase:
        broad_queries.append({"label": "Exact Phrase", "query": finish(f'"{clean_phrase}"')})
        if anchor_str:
            broad_queries.append({"label": "Phrase + Anchors", "query": finish(f'"{clean_phrase}" {anchor_str}')})
        for idx, win in enumerate(build_sliding_windows(clean_phrase), start=1):
            broad_queries.append({"label": f"Sliding Window #{idx}", "query": finish(f'"{win}"')})
    if yrs and (clean_name or clean_handle or clean_phrase):
        yr_or = " OR ".join(yrs[:4])
        core = f'"{clean_handle or clean_name or clean_phrase}"'
        broad_queries.append({"label": "Year-Targeted", "query": finish(f"{core} ({yr_or}) {anchor_str}".strip())})
    if broad_queries:
        groups.append({"group": "Priority 0 · Bio Hubs, Broad & Sliding-Window Phrase", "items": broad_queries})

    # 2. Tiered Platform-by-Platform Pivot
    subject_or_terms: list[str] = []
    if clean_handle:
        subject_or_terms.append(f'"{clean_handle}"')
    if clean_name:
        subject_or_terms.append(f'"{clean_name}"')
    if clean_phrase and not subject_or_terms:
        subject_or_terms.append(f'"{clean_phrase}"')

    if subject_or_terms:
        subj = f"({' OR '.join(subject_or_terms)})" if len(subject_or_terms) > 1 else subject_or_terms[0]
        for tier_title, tier_platforms in PLATFORMS_TIERED:
            items: list[dict[str, str]] = []
            for label, site_op in tier_platforms:
                q_parts = [site_op, subj]
                if clean_loc and label in {"LinkedIn (Public)", "Facebook (Public)", "Instagram", "Meetup", "Eventbrite"}:
                    q_parts.append(f'"{clean_loc}"')
                elif kws and not clean_handle and clean_name:
                    q_parts.append(f'"{kws[0]}"')
                items.append({
                    "label": label,
                    "query": finish(" ".join(q_parts), allow_pinterest=(label == "Pinterest")),
                })
            groups.append({"group": tier_title, "items": items})

    # 3. Indirect Mentions & Event Galleries
    indirect_items: list[dict[str, str]] = []
    core_term = f'"{clean_handle}"' if clean_handle else (f'"{clean_name}"' if clean_name else None)
    if core_term:
        indirect_items.append({"label": "Press / Podcasts / Credits", "query": finish(f'{core_term} (interview OR podcast OR "guest post" OR credits OR portfolio OR speaker)')})
        indirect_items.append({"label": "Event Galleries & Rosters", "query": finish(f'{core_term} (gallery OR album OR photo OR photographer OR results OR roster OR meetup) {anchor_str}'.strip())})
        indirect_items.append({"label": "URL Slug Match", "query": finish(f'inurl:"{clean_handle or variants[0]}"' if (clean_handle or variants) else core_term)})
    if clean_phrase:
        indirect_items.append({"label": "Repost Attribution Trail", "query": finish(f'"{clean_phrase}" (repost OR credit OR source OR original OR by OR via)')})
    if indirect_items:
        groups.append({"group": "Indirect Mentions, Event Galleries & Credits", "items": indirect_items})

    # 4. Renamed / Moved / Archived Public Trail
    rename_items: list[dict[str, str]] = []
    if primary_id:
        rename_items.append({"label": "Account Rename Phrases", "query": finish(f'"{primary_id}" ("new account" OR "moved to" OR "formerly" OR "previously" OR "renamed" OR "aka")')})
        rename_items.append({"label": "External @Handle Citations", "query": finish(f'"@{primary_id}" -site:instagram.com -site:x.com')})
    if clean_url:
        rename_items.append({"label": "Dead URL Mentions", "query": f'"{clean_url}"'})
        rename_items.append({"label": "Wayback Machine Archive", "query": clean_url, "direct_url": f"https://web.archive.org/web/*/{clean_url}"})
    elif clean_handle:
        handle_slug = re.sub(r"[^a-z0-9]+", "", clean_handle.lower())
        if handle_slug:
            rename_items.append({
                "label": "Wayback Domain Check (if exists)",
                "query": f"https://{handle_slug}.com",
                "direct_url": f"https://web.archive.org/web/*/https://{quote_plus(handle_slug)}.com",
            })
    if rename_items:
        groups.append({"group": "Renamed / Deleted / Archived Public Trail", "items": rename_items})

    # 5. Handle Permutation Batch Search
    if variants:
        batch_items: list[dict[str, str]] = []
        for idx in range(0, min(len(variants), 24), 6):
            chunk = variants[idx : idx + 6]
            batch_items.append({
                "label": f"Handle Batch {idx // 6 + 1}",
                "query": finish("(" + " OR ".join(f'"{v}"' for v in chunk) + f") {anchor_str}".strip()),
            })
        groups.append({"group": "Handle Permutation Batch Search", "items": batch_items})

    # Backwards-compatible flat list under each group too
    compat_groups = []
    for g in groups:
        compat_groups.append({
            "group": g["group"],
            "items": g["items"],
            "queries": [
                it["direct_url"] if "direct_url" in it else f"[{it['label']}] {it['query']}"
                for it in g["items"]
            ],
        })

    return {
        "inputs": {
            "name": clean_name,
            "handle": clean_handle,
            "keywords": kws,
            "location": clean_loc,
            "phrase": clean_phrase,
            "url": clean_url,
            "years": yrs,
            "after": after,
            "before": before,
            "exclude": excl,
            "exclude_aggregators": exclude_aggregators,
            "fuzzy": fuzzy,
        },
        "handle_variants": variants,
        "reverse_image_engines": [
            {"name": "Google Lens / Images", "url": "https://images.google.com/"},
            {"name": "Bing Visual Search", "url": "https://www.bing.com/visualsearch"},
            {"name": "Yandex Images", "url": "https://yandex.com/images/"},
            {"name": "TinEye (Oldest First)", "url": "https://tineye.com/"},
        ],
        "query_groups": compat_groups,
        "note": "Zero-API local output only. No web requests were sent. Keep all searches strictly public.",
    }


def format_markdown(plan: dict[str, Any]) -> str:
    lines = ["# Sherlock Home — Generated Zero-API Query Plan (v2)", ""]
    if plan["handle_variants"]:
        lines.append("## Handle Variants to Check")
        lines.append("`" + "`, `".join(plan["handle_variants"]) + "`")
        lines.append("")
    lines.append("## Reverse-Image Search Entry Points")
    for eng in plan["reverse_image_engines"]:
        lines.append(f"- **{eng['name']}:** {eng['url']}")
    lines.append("")
    for grp in plan["query_groups"]:
        lines.append(f"## {grp['group']}")
        for it in grp["items"]:
            if "direct_url" in it:
                lines.append(f"- [{it['label']}] {it['direct_url']}")
            else:
                lines.append(f"- [{it['label']}] `{it['query']}`")
        lines.append("")
    lines.append(f"_{plan['note']}_")
    return "\n".join(lines)


def serialize_json_for_script(data: dict[str, Any]) -> str:
    raw = json.dumps(data, ensure_ascii=False, indent=2)
    raw = re.sub(r"</script", r"<\/script", raw, flags=re.IGNORECASE)
    raw = raw.replace("<!--", r"<\!--")
    raw = raw.replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    return raw


def build_launchpad_html(plan: dict[str, Any]) -> str:
    title_hint = html.escape(
        str(plan["inputs"]["handle"] or plan["inputs"]["name"] or plan["inputs"]["phrase"] or "Sparse Clue Case"),
        quote=True,
    )
    payload = serialize_json_for_script(plan)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none';">
  <meta name="referrer" content="no-referrer">
  <title>Search Launchpad — {title_hint} | Sherlock Home</title>
  <style>
    :root {{ --bg:#f6f2ea; --card:#fffdf8; --alt:#efe9dc; --ink:#1e1b18; --muted:#61574b; --border:#ddd2c0; --accent:#8f5b20; --ok:#1d6b47; --ok-bg:#e2f2ea; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; font-family:"Segoe UI",system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--ink); line-height:1.5; }}
    .wrap {{ max-width:1120px; margin:0 auto; padding:20px; }}
    header {{ background:var(--card); border-bottom:1px solid var(--border); padding:18px 0; }}
    h1 {{ margin:0; font-family:Georgia,serif; font-size:1.55rem; }}
    .sub {{ margin:4px 0 0; color:var(--muted); font-size:13px; }}
    .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:16px 0; padding:12px; background:var(--card); border:1px solid var(--border); border-radius:12px; }}
    input[type="search"] {{ flex:1 1 240px; height:36px; padding:0 10px; border:1px solid var(--border); border-radius:8px; background:var(--bg); color:var(--ink); }}
    .badge {{ padding:4px 10px; border-radius:999px; background:var(--ok-bg); color:var(--ok); font-size:12px; font-weight:700; }}
    .panel {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; margin-bottom:16px; }}
    .panel h2 {{ margin:0 0 10px; font-family:Georgia,serif; font-size:1.1rem; }}
    .engines {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .variants {{ display:flex; flex-wrap:wrap; gap:6px; }}
    .chip {{ font-family:Consolas,monospace; font-size:12px; padding:3px 8px; border-radius:6px; background:var(--alt); border:1px solid var(--border); cursor:pointer; }}
    .q-row {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; padding:9px 10px; border-top:1px solid var(--border); }}
    .q-row:first-of-type {{ border-top:none; }}
    .q-row.done {{ opacity:0.55; }}
    .q-meta {{ min-width:165px; font-size:12px; font-weight:700; color:var(--accent); }}
    .q-code {{ flex:1 1 320px; font-family:Consolas,monospace; font-size:12px; background:var(--alt); padding:5px 8px; border-radius:6px; word-break:break-word; }}
    .actions {{ display:flex; flex-wrap:wrap; gap:6px; }}
    .btn {{ display:inline-block; text-decoration:none; border:1px solid var(--border); background:var(--card); color:var(--ink); font-size:11.5px; font-weight:600; padding:4px 8px; border-radius:6px; cursor:pointer; }}
    .btn:hover {{ border-color:var(--accent); color:var(--accent); }}
    footer {{ text-align:center; padding:16px; color:var(--muted); font-size:12px; }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <h1>Sherlock Home · Offline Search Launchpad</h1>
      <p class="sub">Zero-API clickable public search matrix — no automatic requests are sent until you click a link.</p>
    </div>
  </header>
  <main class="wrap">
    <div class="bar">
      <input id="filter" type="search" placeholder="Filter platforms or queries…">
      <span id="progress" class="badge">0 / 0 checked</span>
      <button id="clear-checks" type="button" class="btn">Clear Checks</button>
    </div>
    <section class="panel">
      <h2>1. Reverse-Image Engines (Always First)</h2>
      <div id="engines" class="engines"></div>
    </section>
    <section id="variants-panel" class="panel" hidden>
      <h2>2. Handle Variants (click any chip to copy)</h2>
      <div id="variants" class="variants"></div>
    </section>
    <div id="groups"></div>
  </main>
  <footer>Public open-web sources only · Zero APIs · Respect CAPTCHAs &amp; login walls.</footer>
  <script id="plan-data" type="application/json">{payload}</script>
  <script>
  (function () {{
    "use strict";
    const DATA = JSON.parse(document.getElementById("plan-data").textContent || "{{}}");
    const storeKey = "sh-launchpad-" + JSON.stringify(DATA.inputs || {{}}).slice(0, 80);
    let checked = {{}};
    try {{ checked = JSON.parse(localStorage.getItem(storeKey) || "{{}}") || {{}}; }} catch (_e) {{ checked = {{}}; }}

    function save() {{ try {{ localStorage.setItem(storeKey, JSON.stringify(checked)); }} catch (_e) {{}} }}
    function el(tag, attrs, kids) {{
      const n = document.createElement(tag);
      Object.keys(attrs || {{}}).forEach((k) => {{
        const v = attrs[k];
        if (v === undefined || v === null || v === false) return;
        if (k === "className") n.className = v;
        else if (k === "textContent") n.textContent = String(v);
        else if (k.startsWith("on")) n.addEventListener(k.slice(2).toLowerCase(), v);
        else n.setAttribute(k, String(v));
      }});
      (kids || []).forEach((c) => {{ if (c) n.appendChild(c instanceof Node ? c : document.createTextNode(String(c))); }});
      return n;
    }}
    function copy(t) {{
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).catch(() => {{}});
    }}

    const engWrap = document.getElementById("engines");
    (DATA.reverse_image_engines || []).forEach((e) => {{
      engWrap.appendChild(el("a", {{ href: e.url, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: e.name + " ↗" }}));
    }});

    const vars = DATA.handle_variants || [];
    if (vars.length) {{
      document.getElementById("variants-panel").hidden = false;
      const vWrap = document.getElementById("variants");
      vars.forEach((v) => vWrap.appendChild(el("button", {{ type: "button", className: "chip", textContent: v, onclick: () => copy(v) }})));
    }}

    const groupsWrap = document.getElementById("groups");
    function render() {{
      const q = document.getElementById("filter").value.trim().toLowerCase();
      groupsWrap.textContent = "";
      let total = 0, done = 0;
      (DATA.query_groups || []).forEach((g, gi) => {{
        const rows = (g.items || []).filter((it) => !q || (g.group + " " + it.label + " " + it.query).toLowerCase().includes(q));
        if (!rows.length) return;
        const sec = el("section", {{ className: "panel" }}, [el("h2", {{ textContent: g.group }})]);
        rows.forEach((it, ii) => {{
          const key = gi + ":" + it.label + ":" + ii;
          total += 1;
          const isDone = Boolean(checked[key]);
          if (isDone) done += 1;
          const cb = el("input", {{ type: "checkbox" }});
          cb.checked = isDone;
          cb.addEventListener("change", () => {{ checked[key] = cb.checked; save(); render(); }});
          const enc = encodeURIComponent(it.query);
          const actions = it.direct_url
            ? [el("a", {{ href: it.direct_url, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: "Open Archive ↗" }})]
            : [
                el("button", {{ type: "button", className: "btn", textContent: "Copy", onclick: () => copy(it.query) }}),
                el("a", {{ href: "https://www.google.com/search?q=" + enc, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: "Google" }}),
                el("a", {{ href: "https://duckduckgo.com/?q=" + enc, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: "DDG" }}),
                el("a", {{ href: "https://www.bing.com/search?q=" + enc, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: "Bing" }}),
                el("a", {{ href: "https://yandex.com/search/?text=" + enc, target: "_blank", rel: "noopener noreferrer", className: "btn", textContent: "Yandex" }}),
              ];
          sec.appendChild(el("div", {{ className: "q-row" + (isDone ? " done" : "") }}, [
            cb,
            el("span", {{ className: "q-meta", textContent: it.label }}),
            el("code", {{ className: "q-code", textContent: it.direct_url || it.query }}),
            el("div", {{ className: "actions" }}, actions),
          ]));
        }});
        groupsWrap.appendChild(sec);
      }});
      document.getElementById("progress").textContent = done + " / " + total + " checked";
    }}

    document.getElementById("filter").addEventListener("input", render);
    document.getElementById("clear-checks").addEventListener("click", () => {{ checked = {{}}; save(); render(); }});
    render();
  }})();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate zero-API public search dorks, handle variants & optional offline HTML launchpad (v2)."
    )
    parser.add_argument("--name", default=None, help="Full or partial public display name")
    parser.add_argument("--handle", default=None, help="Known or partial username/handle (without needing @)")
    parser.add_argument("--keyword", "-k", action="append", default=[], help="Public niche/object/clue keyword (repeatable)")
    parser.add_argument("--location", default=None, help="Public city/region/country clue (never private home address)")
    parser.add_argument("--phrase", default=None, help="Exact or half-remembered caption/OCR/bio phrase (builds sliding windows!)")
    parser.add_argument("--url", default=None, help="Known or dead public URL to check mentions / Wayback index")
    parser.add_argument("--year", action="append", default=[], help="Event or post year clue (repeatable, e.g. 2024)")
    parser.add_argument("--after", default=None, help="Date filter YYYY or YYYY-MM-DD (after:)")
    parser.add_argument("--before", default=None, help="Date filter YYYY or YYYY-MM-DD (before:)")
    parser.add_argument("--exclude", "-x", action="append", default=[], help="Term to exclude to cut namesake noise (repeatable)")
    parser.add_argument("--fuzzy", action="store_true", help="Enable transliteration / phonetic / leetspeak handle variants")
    parser.add_argument("--exclude-aggregators", action="store_true", help="Exclude wallpaper/stock/pin noise where appropriate")
    parser.add_argument("--html", type=Path, default=None, help="Optional path to write clickable offline HTML Search Launchpad")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Stdout format")
    args = parser.parse_args()

    if not any([args.name, args.handle, args.keyword, args.phrase, args.url]):
        print("ERROR: Provide at least one clue (--name, --handle, --keyword, --phrase, or --url).", file=sys.stderr)
        return 1

    plan = build_query_plan(
        name=args.name,
        handle=args.handle,
        keywords=args.keyword,
        location=args.location,
        phrase=args.phrase,
        url=args.url,
        years=args.year,
        after=args.after,
        before=args.before,
        exclude_terms=args.exclude,
        exclude_aggregators=args.exclude_aggregators,
        fuzzy=args.fuzzy,
    )

    if args.html is not None:
        html_doc = build_launchpad_html(plan)
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(html_doc, encoding="utf-8")
        print(f"Wrote offline Search Launchpad: {args.html} ({len(html_doc):,} bytes)", file=sys.stderr)

    if args.format == "json":
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
