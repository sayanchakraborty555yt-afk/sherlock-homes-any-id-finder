#!/usr/bin/env python3
"""Validate a Sherlock Home findings JSON file (zero dependencies, stdlib only).

Checks:
1. Required structure and enumerated values.
2. Safe HTTP/HTTPS URLs and safe offline image data URIs.
3. Consistent confidence ranges and tier alignment.
4. Valid connection-graph node references.
5. Basic hygiene guardrails against accidental API secrets or private PII.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ALLOWED_CASE_STATUS = {"completed", "partial", "needs-human-review", "stopped-scope"}
ALLOWED_CASE_VERDICT = {
    "exact-match-found",
    "cross-linked-found",
    "possible-leads-only",
    "no-match-found",
    "scope-restricted",
}
ALLOWED_ROLES = {
    "original-source",
    "official",
    "cross-linked",
    "reposter",
    "fan-archive",
    "stock-press",
    "possible-match",
    "ruled-out",
}
TIER_RANGES = {
    "exact": (90, 100),
    "cross-linked": (70, 89),
    "visual-candidate": (45, 69),
    "unverified": (20, 44),
    "ruled-out": (0, 19),
}
ALLOWED_STRENGTH = {"strong", "medium", "weak", "excluded"}
ALLOWED_LOG_STATUS = {"hits", "no-match", "partial", "blocked", "manual-needed"}

FORBIDDEN_KEYS = {
    "api_key",
    "apikey",
    "access_token",
    "refresh_token",
    "bearer_token",
    "client_secret",
    "password",
    "ssn",
    "social_security",
    "home_address",
    "street_address",
    "private_phone",
    "phone_number",
    "private_email",
    "personal_email",
    "credit_card",
    "card_number",
    "license_plate",
    "passport_number",
    "dob",
    "date_of_birth",
}

SECRET_VALUE_PATTERNS = [
    ("possible OpenAI/API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("possible GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("possible Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("possible AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("possible Bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}\b", re.IGNORECASE)),
    ("possible SSN pattern", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
]

SAFE_IMAGE_DATA_RE = re.compile(r"^data:image/(svg\+xml|png|jpeg|jpg|webp|gif)[;,]", re.IGNORECASE)
UNSAFE_SVG_RE = re.compile(r"<script|on\w+\s*=|javascript:", re.IGNORECASE)


def check_web_url(url: Any, path: str, errors: list[str]) -> None:
    if url is None:
        return
    if not isinstance(url, str) or not url.strip():
        errors.append(f"{path}: URL must be a non-empty string or null.")
        return
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        errors.append(f"{path}: unsafe or invalid URL '{url}' (only http/https URLs allowed).")


def check_thumbnail(src: Any, path: str, errors: list[str]) -> None:
    if src is None:
        return
    if not isinstance(src, str):
        errors.append(f"{path}: thumbnail must be an inline data:image/... URI or null.")
        return
    trimmed = src.strip()
    if not SAFE_IMAGE_DATA_RE.match(trimmed):
        errors.append(f"{path}: thumbnail must use an offline data:image/... URI (no external hotlinks).")
        return
    if UNSAFE_SVG_RE.search(trimmed):
        errors.append(f"{path}: thumbnail contains unsafe SVG script/handler markup.")


def scan_hygiene(obj: Any, path: str, errors: list[str], warnings: list[str]) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            norm_key = str(key).strip().lower().replace("-", "_")
            child_path = f"{path}.{key}"
            if norm_key in FORBIDDEN_KEYS:
                errors.append(
                    f"{child_path}: forbidden key '{key}' (no API secrets or private PII allowed in dossier)."
                )
            scan_hygiene(value, child_path, errors, warnings)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            scan_hygiene(item, f"{path}[{idx}]", errors, warnings)
    elif isinstance(obj, str) and not path.endswith(".thumbnail"):
        for label, pattern in SECRET_VALUE_PATTERNS:
            if pattern.search(obj):
                errors.append(f"{path}: flagged {label}; remove secrets or private identifiers.")
        if "password=" in obj.lower() or "api_key=" in obj.lower():
            warnings.append(f"{path}: contains suspicious credential-like query text; double-check manually.")


def validate_data(data: Any) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return (["Top-level JSON must be an object."], warnings)

    scan_hygiene(data, "root", errors, warnings)

    case = data.get("case")
    if not isinstance(case, dict):
        errors.append("case: required object is missing.")
    else:
        for req in ("id", "title", "summary"):
            if not isinstance(case.get(req), str) or not case[req].strip():
                errors.append(f"case.{req}: required non-empty string.")
        status = case.get("status")
        if status is not None and status not in ALLOWED_CASE_STATUS:
            errors.append(f"case.status: '{status}' must be one of {sorted(ALLOWED_CASE_STATUS)}.")
        verdict = case.get("verdict")
        if verdict is not None and verdict not in ALLOWED_CASE_VERDICT:
            errors.append(f"case.verdict: '{verdict}' must be one of {sorted(ALLOWED_CASE_VERDICT)}.")
        seed_inputs = case.get("seed_inputs", [])
        if not isinstance(seed_inputs, list):
            errors.append("case.seed_inputs: must be a list.")
        else:
            for i, seed in enumerate(seed_inputs):
                if isinstance(seed, dict):
                    check_thumbnail(seed.get("thumbnail"), f"case.seed_inputs[{i}].thumbnail", errors)
        next_clues = case.get("next_best_clues")
        if next_clues is not None:
            if not isinstance(next_clues, list) or not all(isinstance(x, str) for x in next_clues):
                errors.append("case.next_best_clues: must be a list of strings when provided.")

    node_ids = {"seed"}
    profiles = data.get("profiles", [])
    if not isinstance(profiles, list):
        errors.append("profiles: must be a list.")
        profiles = []

    for i, prof in enumerate(profiles):
        p_path = f"profiles[{i}]"
        if not isinstance(prof, dict):
            errors.append(f"{p_path}: must be an object.")
            continue
        pid = prof.get("id")
        if not isinstance(pid, str) or not pid.strip():
            errors.append(f"{p_path}.id: required non-empty string.")
        elif pid in node_ids:
            errors.append(f"{p_path}.id: duplicate id '{pid}'.")
        else:
            node_ids.add(pid)

        for req in ("platform", "tier"):
            if not isinstance(prof.get(req), str) or not prof[req].strip():
                errors.append(f"{p_path}.{req}: required non-empty string.")

        check_web_url(prof.get("url"), f"{p_path}.url", errors)
        check_thumbnail(prof.get("thumbnail"), f"{p_path}.thumbnail", errors)

        role = prof.get("role")
        if role is not None and role not in ALLOWED_ROLES:
            errors.append(f"{p_path}.role: '{role}' must be one of {sorted(ALLOWED_ROLES)}.")

        tier = prof.get("tier")
        conf = prof.get("confidence")
        if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0 <= conf <= 100):
            errors.append(f"{p_path}.confidence: must be a number between 0 and 100.")
        elif tier not in TIER_RANGES:
            errors.append(f"{p_path}.tier: '{tier}' must be one of {sorted(TIER_RANGES)}.")
        else:
            lo, hi = TIER_RANGES[tier]
            if not (lo <= conf <= hi):
                warnings.append(
                    f"{p_path}: confidence {conf} is outside recommended range {lo}-{hi} for tier '{tier}'."
                )

        hop = prof.get("hop")
        if hop is not None and (not isinstance(hop, int) or isinstance(hop, bool) or not (0 <= hop <= 3)):
            errors.append(f"{p_path}.hop: must be an integer between 0 and 3.")

        links = prof.get("public_links", [])
        if links is not None:
            if not isinstance(links, list):
                errors.append(f"{p_path}.public_links: must be a list.")
            else:
                for j, lnk in enumerate(links):
                    if isinstance(lnk, dict):
                        check_web_url(lnk.get("url"), f"{p_path}.public_links[{j}].url", errors)

        evidence = prof.get("evidence")
        if tier in {"exact", "cross-linked"} and (not isinstance(evidence, list) or len(evidence) == 0):
            warnings.append(f"{p_path}: '{tier}' profile should include at least one public evidence bullet.")

        counts = prof.get("public_counts")
        if isinstance(counts, dict):
            has_num = any(
                isinstance(counts.get(k), (int, float)) and not isinstance(counts.get(k), bool)
                for k in ("followers", "following", "posts", "subscribers", "repos")
            )
            if has_num and not counts.get("as_of"):
                warnings.append(f"{p_path}.public_counts: add an 'as_of' date for public counts.")

    closest = data.get("closest_matches", [])
    if not isinstance(closest, list):
        errors.append("closest_matches: must be a list.")
        closest = []

    for i, match in enumerate(closest):
        m_path = f"closest_matches[{i}]"
        if not isinstance(match, dict):
            errors.append(f"{m_path}: must be an object.")
            continue
        mid = match.get("id")
        if not isinstance(mid, str) or not mid.strip():
            errors.append(f"{m_path}.id: required non-empty string.")
        elif mid in node_ids:
            errors.append(f"{m_path}.id: duplicate id '{mid}'.")
        else:
            node_ids.add(mid)
        check_web_url(match.get("url"), f"{m_path}.url", errors)
        check_thumbnail(match.get("thumbnail"), f"{m_path}.thumbnail", errors)
        tier = match.get("tier")
        conf = match.get("confidence")
        if tier not in TIER_RANGES:
            errors.append(f"{m_path}.tier: '{tier}' must be one of {sorted(TIER_RANGES)}.")
        if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0 <= conf <= 100):
            errors.append(f"{m_path}.confidence: must be a number between 0 and 100.")
        elif tier in TIER_RANGES:
            lo, hi = TIER_RANGES[tier]
            if not (lo <= conf <= hi):
                warnings.append(
                    f"{m_path}: confidence {conf} is outside recommended range {lo}-{hi} for tier '{tier}'."
                )

    connections = data.get("connections", [])
    if not isinstance(connections, list):
        errors.append("connections: must be a list.")
    else:
        for i, conn in enumerate(connections):
            c_path = f"connections[{i}]"
            if not isinstance(conn, dict):
                errors.append(f"{c_path}: must be an object.")
                continue
            src = conn.get("from")
            dst = conn.get("to")
            if src not in node_ids:
                errors.append(f"{c_path}.from: unknown node id '{src}'.")
            if dst not in node_ids:
                errors.append(f"{c_path}.to: unknown node id '{dst}'.")
            strength = conn.get("strength")
            if strength is not None and strength not in ALLOWED_STRENGTH:
                errors.append(f"{c_path}.strength: '{strength}' must be one of {sorted(ALLOWED_STRENGTH)}.")

    search_log = data.get("search_log", [])
    if not isinstance(search_log, list):
        errors.append("search_log: must be a list.")
    else:
        for i, entry in enumerate(search_log):
            s_path = f"search_log[{i}]"
            if not isinstance(entry, dict):
                errors.append(f"{s_path}: must be an object.")
                continue
            phase = entry.get("phase")
            if phase not in {1, 2, 3}:
                errors.append(f"{s_path}.phase: must be 1, 2, or 3.")
            status = entry.get("status")
            if status not in ALLOWED_LOG_STATUS:
                errors.append(f"{s_path}.status: '{status}' must be one of {sorted(ALLOWED_LOG_STATUS)}.")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Sherlock Home case JSON file (zero dependencies).")
    parser.add_argument("input_json", type=Path, help="Path to case JSON file")
    args = parser.parse_args()

    if not args.input_json.is_file():
        print(f"ERROR: File not found: {args.input_json}", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON in {args.input_json}: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_data(data)

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s) and {len(warnings)} warning(s).", file=sys.stderr)
        return 1

    print(f"Validation PASSED ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
