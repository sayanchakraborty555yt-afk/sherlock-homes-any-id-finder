#!/usr/bin/env python3
"""Compile a Sherlock Home case JSON into one self-contained offline HTML dossier.

Zero external dependencies (Python 3 standard library only). Zero API calls.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_ASSETS = REPO_ROOT / "assets"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_findings import validate_data  # noqa: E402


def serialize_json_for_script(data: dict) -> str:
    """Safely serialize JSON for embedding inside a <script type='application/json'> tag."""
    raw = json.dumps(data, ensure_ascii=False, indent=2)
    raw = re.sub(r"</script", r"<\/script", raw, flags=re.IGNORECASE)
    raw = raw.replace("<!--", r"<\!--")
    raw = raw.replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    return raw


def build_html(data: dict, assets_dir: Path) -> str:
    template_path = assets_dir / "report-template.html"
    css_path = assets_dir / "report.css"
    js_path = assets_dir / "report.js"

    for p in (template_path, css_path, js_path):
        if not p.is_file():
            raise FileNotFoundError(f"Missing template asset: {p}")

    template = template_path.read_text(encoding="utf-8")
    css = css_path.read_text(encoding="utf-8")
    js = js_path.read_text(encoding="utf-8")

    case_title = str((data.get("case") or {}).get("title") or "Untitled Investigation")
    safe_title = html.escape(case_title, quote=True)
    safe_json = serialize_json_for_script(data)

    # Guard against accidental literal </script> inside JS asset
    safe_js = re.sub(r"</script", r"<\/script", js, flags=re.IGNORECASE)

    rendered = template.replace("{{CASE_TITLE}}", safe_title)
    rendered = rendered.replace("{{INLINE_CSS}}", css)
    rendered = rendered.replace("{{INLINE_JS}}", safe_js)
    rendered = rendered.replace("{{DATA_JSON}}", safe_json)
    return rendered


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a single-file offline Sherlock Home HTML dossier (zero APIs)."
    )
    parser.add_argument("input_json", type=Path, help="Path to validated case JSON file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output HTML file path (default: sherlock-dossier-<case-id>.html)",
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=DEFAULT_ASSETS,
        help="Directory containing report-template.html, report.css, and report.js",
    )
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip schema/hygiene checks (not recommended)",
    )
    args = parser.parse_args()

    if not args.input_json.is_file():
        print(f"ERROR: Input JSON not found: {args.input_json}", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON in {args.input_json}: {exc}", file=sys.stderr)
        return 1

    if not args.skip_validation:
        errors, warnings = validate_data(data)
        for w in warnings:
            print(f"WARNING: {w}")
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            print("Build aborted due to validation errors.", file=sys.stderr)
            return 1

    case_id = str((data.get("case") or {}).get("id") or "case")
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", case_id).strip("-") or "case"
    output_path = args.output or Path(f"sherlock-dossier-{slug}.html")

    html_content = build_html(data, args.assets_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_content, encoding="utf-8")

    print(f"Built offline dossier: {output_path} ({len(html_content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
