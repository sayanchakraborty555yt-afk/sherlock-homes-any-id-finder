#!/usr/bin/env python3
"""Deterministic entity-resolution & contradiction auditor for Sherlock Home cases.

Pure Python 3 standard library. Zero network/API calls.
Cross-checks every profile pair inside a case JSON to surface:
1. Bidirectional verified cross-links (strongest public identity signal).
2. Unidirectional cross-links, shared domains, exact handle matches, and bio-echo overlaps.
3. Overconfidence / hard evidence-cap violations (e.g., visual-only scored >= 70).
4. Contradictions (parody/fan disclaimers marked 'official', conflicting listed locations).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DISCLAIMER_TERMS = (
    "fan account",
    "fan page",
    "parody",
    "unofficial",
    "not affiliated",
    "tribute",
    "updates account",
    "daily posts",
)

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "about", "into",
    "are", "was", "have", "has", "been", "all", "our", "out", "you", "not",
}

AGGREGATOR_HOSTS = {
    "instagram.com", "www.instagram.com", "x.com", "twitter.com", "www.twitter.com",
    "tiktok.com", "www.tiktok.com", "youtube.com", "www.youtube.com",
    "facebook.com", "www.facebook.com", "linkedin.com", "www.linkedin.com",
    "github.com", "reddit.com", "www.reddit.com", "pinterest.com", "www.pinterest.com",
    "behance.net", "www.behance.net", "dribbble.com", "threads.net", "www.threads.net",
    "linktr.ee", "beacons.ai", "carrd.co", "bento.me", "solo.to",
}


def norm_url(url: Any) -> str:
    if not isinstance(url, str) or not url.strip():
        return ""
    parsed = urlparse(url.strip().lower())
    host = parsed.netloc.removeprefix("www.")
    path = parsed.path.rstrip("/")
    return f"{host}{path}" if host else ""


def norm_host(url: Any) -> str:
    if not isinstance(url, str) or not url.strip():
        return ""
    return urlparse(url.strip().lower()).netloc.removeprefix("www.")


def norm_handle(handle: Any) -> str:
    if not isinstance(handle, str):
        return ""
    return re.sub(r"[^a-z0-9._-]+", "", handle.strip().lstrip("@").lower())


def bio_ngrams(bio: Any, n: int = 4) -> set[str]:
    if not isinstance(bio, str) or not bio.strip():
        return set()
    words = [w for w in re.findall(r"[a-z0-9]+", bio.lower()) if w not in STOP_WORDS and len(w) >= 2]
    if len(words) < n:
        return set()
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


def links_to(src: dict[str, Any], dst: dict[str, Any]) -> bool:
    dst_url = norm_url(dst.get("url"))
    dst_host = norm_host(dst.get("url"))
    if not dst_url:
        return False
    for lnk in src.get("public_links") or []:
        if not isinstance(lnk, dict):
            continue
        l_url = norm_url(lnk.get("url"))
        if not l_url:
            continue
        if l_url == dst_url or l_url.startswith(dst_url + "/") or dst_url.startswith(l_url + "/"):
            return True
        if dst_host and dst_host not in AGGREGATOR_HOSTS and norm_host(lnk.get("url")) == dst_host:
            return True
    # Also check explicit mentions inside bio_excerpt
    bio = str(src.get("bio_excerpt") or "").lower()
    if dst_host and dst_host not in AGGREGATOR_HOSTS and dst_host in bio:
        return True
    return False


def analyze_case(data: dict[str, Any]) -> dict[str, Any]:
    profiles = [p for p in (data.get("profiles") or []) if isinstance(p, dict)]
    pair_signals: list[dict[str, Any]] = []
    findings_flags: list[dict[str, str]] = []

    # Pairwise cross-reference matrix
    for i in range(len(profiles)):
        a = profiles[i]
        for j in range(i + 1, len(profiles)):
            b = profiles[j]
            signals: list[str] = []
            a_to_b = links_to(a, b)
            b_to_a = links_to(b, a)

            if a_to_b and b_to_a:
                signals.append("bidirectional_link")
            elif a_to_b:
                signals.append(f"unidirectional_link:{a.get('id')}->{b.get('id')}")
            elif b_to_a:
                signals.append(f"unidirectional_link:{b.get('id')}->{a.get('id')}")

            ha, hb = norm_handle(a.get("handle")), norm_handle(b.get("handle"))
            if ha and hb and ha == hb:
                signals.append("exact_handle_match")
            elif ha and hb and re.sub(r"[._-]+", "", ha) == re.sub(r"[._-]+", "", hb):
                signals.append("normalized_handle_match")

            host_a, host_b = norm_host(a.get("url")), norm_host(b.get("url"))
            if host_a and host_a == host_b and host_a not in AGGREGATOR_HOSTS:
                signals.append("shared_personal_domain")

            bio_overlap = bio_ngrams(a.get("bio_excerpt")) & bio_ngrams(b.get("bio_excerpt"))
            if bio_overlap:
                signals.append(f"bio_echo:{next(iter(sorted(bio_overlap)))}")

            # Check conflicting self-listed locations (coarse token check)
            loc_a = str(a.get("public_location") or "").strip().lower()
            loc_b = str(b.get("public_location") or "").strip().lower()
            if loc_a and loc_b and a.get("tier") != "ruled-out" and b.get("tier") != "ruled-out":
                toks_a = set(re.findall(r"[a-z]{3,}", loc_a))
                toks_b = set(re.findall(r"[a-z]{3,}", loc_b))
                if toks_a and toks_b and not (toks_a & toks_b):
                    findings_flags.append({
                        "severity": "warn",
                        "target": f"{a.get('id')} ↔ {b.get('id')}",
                        "message": f"Conflicting self-listed public locations ('{a.get('public_location')}' vs '{b.get('public_location')}') — verify not unrelated namesakes.",
                    })

            if signals:
                pair_signals.append({
                    "a": a.get("id"),
                    "b": b.get("id"),
                    "a_label": f"{a.get('platform')}:{a.get('handle')}",
                    "b_label": f"{b.get('platform')}:{b.get('handle')}",
                    "strength_score": (
                        100 if "bidirectional_link" in signals
                        else 80 if any(s.startswith("unidirectional_link") for s in signals) or "shared_personal_domain" in signals
                        else 55 if (len(signals) >= 2 or any(s.startswith("bio_echo") for s in signals))
                        else 35
                    ),
                    "signals": signals,
                })

    # Per-profile evidence-cap & contradiction checks
    for p in profiles:
        pid = str(p.get("id"))
        bio_low = str(p.get("bio_excerpt") or "").lower()
        role = str(p.get("role") or "")
        tier = str(p.get("tier") or "")
        conf = p.get("confidence") if isinstance(p.get("confidence"), (int, float)) else 0
        ev_text = " ".join(str(x).lower() for x in (p.get("evidence") or []))
        has_link_sig = any(
            (ps["a"] == pid or ps["b"] == pid)
            and any(s.startswith(("bidirectional_link", "unidirectional_link", "shared_personal_domain")) for s in ps["signals"])
            for ps in pair_signals
        )

        # Parody / fan contradiction
        if role in {"official", "original-source"}:
            for term in DISCLAIMER_TERMS:
                if term in bio_low:
                    findings_flags.append({
                        "severity": "error",
                        "target": pid,
                        "message": f"Bio contains '{term}' disclaimer but role is '{role}' — reclassify as fan-archive or verify.",
                    })
                    break

        # Visual-only overconfidence cap
        img_type = str(p.get("image_match_type") or "").lower()
        if conf >= 70 and not has_link_sig and img_type in {"none", "visual", "similar", "header-crop", ""}:
            if "exact" not in ev_text and "link" not in ev_text and "domain" not in ev_text:
                findings_flags.append({
                    "severity": "warn",
                    "target": pid,
                    "message": f"Confidence {conf} ('{tier}') lacks bidirectional/unidirectional link or exact image evidence — consider capping at 65 (visual-candidate).",
                })

        # Unopened snippet cap
        caveats_low = " ".join(str(x).lower() for x in (p.get("caveats") or []))
        if "snippet only" in caveats_low and conf > 44:
            findings_flags.append({
                "severity": "warn",
                "target": pid,
                "message": f"Marked 'snippet only' but confidence is {conf} — cap at 44 (unverified).",
            })

    pair_signals.sort(key=lambda x: x["strength_score"], reverse=True)
    return {
        "case_id": (data.get("case") or {}).get("id"),
        "profile_count": len(profiles),
        "pairwise_signals": pair_signals,
        "audit_flags": findings_flags,
        "note": "Zero-API deterministic analysis over local case JSON only.",
    }


def format_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Sherlock Home — Entity-Resolution Audit (`{report['case_id'] or 'case'}`)",
        "",
        f"- **Profiles Analyzed:** {report['profile_count']}",
        f"- **Cross-Profile Signal Pairs:** {len(report['pairwise_signals'])}",
        f"- **Contradiction / Cap Flags:** {len(report['audit_flags'])}",
        "",
    ]
    if report["pairwise_signals"]:
        lines.append("## Detected Cross-Platform Signals")
        lines.append("")
        lines.append("| Pair | Score | Signals |")
        lines.append("| --- | ---: | --- |")
        for ps in report["pairwise_signals"]:
            lines.append(f"| `{ps['a_label']}` ↔ `{ps['b_label']}` | {ps['strength_score']} | {', '.join(ps['signals'])} |")
        lines.append("")
    if report["audit_flags"]:
        lines.append("## Contradictions & Evidence-Cap Checks")
        for fl in report["audit_flags"]:
            lines.append(f"- **[{fl['severity'].upper()}] `{fl['target']}`:** {fl['message']}")
        lines.append("")
    else:
        lines.append("## Contradictions & Evidence-Cap Checks")
        lines.append("- None flagged — all scores and roles look consistent.")
        lines.append("")
    lines.append(f"_{report['note']}_")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit entity-resolution signals and contradictions in a case JSON.")
    parser.add_argument("input_json", type=Path, help="Path to case JSON file")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    args = parser.parse_args()

    if not args.input_json.is_file():
        print(f"ERROR: File not found: {args.input_json}", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON: {exc}", file=sys.stderr)
        return 1

    report = analyze_case(data)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
