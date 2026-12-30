#!/usr/bin/env python3
"""Offline image forensics & safe reverse-image prep helper (Sherlock Home).

- Zero network/API calls.
- Works with pure Python 3 stdlib (Pillow is strictly OPTIONAL for image crops/dHash).
- Inspects dimensions, aspect ratio (source-app hints), safe software/date markers,
  AI-generation / editor text chunks, and SHA-256 / MD5 hashes.
- PRIVACY SAFE: explicitly detects & redacts GPS/location EXIF tags — never prints
  coordinates or private owner metadata.
- SAFE CROPS ONLY: generates un-mirrored, border-trimmed, and edge/corner watermark
  strips when Pillow is installed (never generates biometric face-tracking crops).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path
from typing import Any

AI_HINTS = (
    ("stable diffusion", "Stable Diffusion / WebUI"),
    ("automatic1111", "AUTOMATIC1111"),
    ("comfyui", "ComfyUI workflow metadata"),
    ("invokeai", "InvokeAI"),
    ("midjourney", "Midjourney"),
    ("dall-e", "DALL·E"),
    ("dall·e", "DALL·E"),
    ("firefly", "Adobe Firefly"),
    ("novelai", "NovelAI"),
    ("c2pa", "C2PA Content Credentials (inspect provenance)"),
    ("jumb", "JUMBF/C2PA manifest present"),
    ("flux", "Possible Flux AI metadata"),
)

EDITOR_HINTS = (
    ("photoshop", "Adobe Photoshop"),
    ("lightroom", "Adobe Lightroom"),
    ("canva", "Canva"),
    ("capcut", "CapCut"),
    ("snapseed", "Snapseed"),
    ("vsco", "VSCO"),
    ("picsart", "Picsart"),
    ("instagram", "Instagram re-export"),
    ("whatsapp", "WhatsApp recompression"),
    ("telegram", "Telegram recompression"),
    ("screenshot", "Screenshot tool"),
    ("ffmpeg", "FFmpeg frame export"),
    ("gimp", "GIMP"),
    ("figma", "Figma"),
)

ASPECT_PROFILES = [
    (9 / 16, "9:16 vertical — TikTok / Instagram Reel / Story / YouTube Short / Snapchat"),
    (4 / 5, "4:5 portrait — Instagram Feed / Threads portrait / Pinterest crop"),
    (2 / 3, "2:3 vertical — Pinterest pin / DSLR 3:2 portrait"),
    (1.0, "1:1 square — Profile avatar / Instagram square / album cover"),
    (4 / 3, "4:3 classic — Phone photo / older web / webcam capture"),
    (3 / 2, "3:2 landscape — DSLR / editorial / blog hero"),
    (16 / 9, "16:9 widescreen — YouTube thumbnail / video frame / X card"),
    (1.91, "1.91:1 social card — OpenGraph preview / LinkedIn / Facebook link card"),
    (3 / 1, "3:1 banner — X / Twitter header banner"),
]


def guess_aspect_hints(width: int | None, height: int | None) -> list[str]:
    if not width or not height or height <= 0:
        return []
    ratio = width / height
    matches: list[tuple[float, str]] = []
    for target, label in ASPECT_PROFILES:
        rel_err = abs(ratio - target) / target
        if rel_err <= 0.045:
            matches.append((rel_err, label))
    matches.sort(key=lambda x: x[0])
    return [label for _, label in matches[:2]]


def detect_format_and_size(raw: bytes) -> tuple[str, int | None, int | None]:
    # PNG
    if raw.startswith(b"\x89PNG\r\n\x1a\n") and len(raw) >= 24:
        w, h = struct.unpack(">II", raw[16:24])
        return "PNG", w, h
    # GIF
    if raw[:6] in (b"GIF87a", b"GIF89a") and len(raw) >= 10:
        w, h = struct.unpack("<HH", raw[6:10])
        return "GIF", w, h
    # WEBP
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and len(raw) >= 30:
        chunk = raw[12:16]
        if chunk == b"VP8X" and len(raw) >= 30:
            w = 1 + int.from_bytes(raw[24:27], "little")
            h = 1 + int.from_bytes(raw[27:30], "little")
            return "WEBP", w, h
        if chunk == b"VP8L" and len(raw) >= 25 and raw[20] == 0x2F:
            bits = int.from_bytes(raw[21:25], "little")
            return "WEBP", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8 " and len(raw) >= 30:
            w, h = struct.unpack("<HH", raw[26:30])
            return "WEBP", w & 0x3FFF, h & 0x3FFF
        return "WEBP", None, None
    # JPEG
    if raw.startswith(b"\xff\xd8"):
        pos = 2
        n = len(raw)
        while pos + 4 <= n:
            if raw[pos] != 0xFF:
                pos += 1
                continue
            while pos < n and raw[pos] == 0xFF:
                pos += 1
            if pos >= n:
                break
            marker = raw[pos]
            pos += 1
            if marker in (0xD8, 0xD9):
                break
            if pos + 2 > n:
                break
            seg_len = struct.unpack(">H", raw[pos : pos + 2])[0]
            if seg_len < 2 or pos + seg_len > n:
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if pos + 7 <= n:
                    h, w = struct.unpack(">HH", raw[pos + 3 : pos + 7])
                    return "JPEG", w, h
                break
            pos += seg_len
        return "JPEG", None, None
    # BMP
    if raw[:2] == b"BM" and len(raw) >= 26:
        w, h = struct.unpack("<ii", raw[18:26])
        return "BMP", abs(w), abs(h)
    return "UNKNOWN", None, None


def extract_png_text_chunks(raw: bytes) -> dict[str, str]:
    """Read safe PNG tEXt / zTXt / iTXt keys (never dumps giant blobs)."""
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return {}
    found: dict[str, str] = {}
    pos = 8
    n = len(raw)
    while pos + 8 <= n:
        length = struct.unpack(">I", raw[pos : pos + 4])[0]
        ctype = raw[pos + 4 : pos + 8]
        data_start = pos + 8
        data_end = data_start + length
        if data_end + 4 > n:
            break
        chunk = raw[data_start:data_end]
        if ctype == b"tEXt" and b"\x00" in chunk:
            k, v = chunk.split(b"\x00", 1)
            key = k.decode("latin-1", "replace").strip()
            val = v.decode("latin-1", "replace").strip()
            if key and key.lower() not in {"gps", "author", "artist", "owner"}:
                found[key[:40]] = val[:160]
        elif ctype == b"zTXt" and b"\x00" in chunk:
            k, rest = chunk.split(b"\x00", 1)
            if len(rest) >= 2 and rest[0] == 0:
                try:
                    val = zlib.decompress(rest[1:]).decode("utf-8", "replace").strip()
                    key = k.decode("latin-1", "replace").strip()
                    if key and key.lower() not in {"gps", "author", "artist", "owner"}:
                        found[key[:40]] = val[:160]
                except zlib.error:
                    pass
        elif ctype == b"iTXt" and b"\x00" in chunk:
            parts = chunk.split(b"\x00", 5)
            if len(parts) >= 6:
                key = parts[0].decode("latin-1", "replace").strip()
                val = parts[5].decode("utf-8", "replace").strip()
                if key and key.lower() not in {"gps", "author", "artist", "owner"}:
                    found[key[:40]] = val[:160]
        elif ctype == b"IEND":
            break
        pos = data_end + 4
        if len(found) >= 12:
            break
    return found


def scan_exif_privacy_safe(raw: bytes) -> dict[str, Any]:
    """Best-effort stdlib EXIF header check for JPEG APP1 (strictly strips GPS/owner)."""
    info: dict[str, Any] = {
        "has_exif": False,
        "gps_present_redacted": False,
        "safe_markers": [],
    }
    if not raw.startswith(b"\xff\xd8"):
        return info

    pos = 2
    n = len(raw)
    exif_bytes = b""
    while pos + 4 <= n:
        if raw[pos] != 0xFF:
            break
        marker = raw[pos + 1]
        pos += 2
        if marker in (0xDA, 0xD9):
            break
        seg_len = struct.unpack(">H", raw[pos : pos + 2])[0]
        seg = raw[pos + 2 : pos + seg_len]
        if marker == 0xE1 and seg.startswith(b"Exif\x00\x00"):
            info["has_exif"] = True
            exif_bytes = seg[6:]
            break
        pos += seg_len

    if not exif_bytes or len(exif_bytes) < 8:
        return info

    # Detect TIFF endianness and inspect IFD0 tags (only safe public-camera tags!)
    endian = "<" if exif_bytes[:2] == b"II" else (">" if exif_bytes[:2] == b"MM" else "")
    if not endian:
        return info
    try:
        ifd_off = struct.unpack(endian + "I", exif_bytes[4:8])[0]
        if ifd_off + 2 > len(exif_bytes):
            return info
        count = struct.unpack(endian + "H", exif_bytes[ifd_off : ifd_off + 2])[0]
        safe_tag_names = {
            0x010F: "camera_make",
            0x0110: "camera_model",
            0x0131: "software",
            0x0132: "datetime_header",
            0x0112: "orientation",
        }
        for idx in range(min(count, 64)):
            entry_pos = ifd_off + 2 + idx * 12
            if entry_pos + 12 > len(exif_bytes):
                break
            tag, ttype, tcount, val_or_off = struct.unpack(
                endian + "HHII", exif_bytes[entry_pos : entry_pos + 12]
            )
            if tag == 0x8825:
                info["gps_present_redacted"] = True
            elif tag in safe_tag_names:
                label = safe_tag_names[tag]
                if ttype == 2 and tcount <= 128:
                    raw_val = (
                        exif_bytes[entry_pos + 8 : entry_pos + 8 + tcount]
                        if tcount <= 4
                        else exif_bytes[val_or_off : val_or_off + tcount]
                    )
                    text = raw_val.split(b"\x00", 1)[0].decode("latin-1", "replace").strip()
                    if text:
                        info["safe_markers"].append(f"{label}: {text}")
                elif label == "orientation":
                    orient_val = struct.unpack(endian + "H", exif_bytes[entry_pos + 8 : entry_pos + 10])[0]
                    info["safe_markers"].append(f"orientation: {orient_val}")
    except struct.error:
        pass
    return info


def scan_signature_hints(raw: bytes, png_text: dict[str, str]) -> tuple[list[str], list[str]]:
    # Scan only header/metadata region + extracted PNG text (avoid false hits in random pixels)
    head = raw[: min(len(raw), 65536)].lower()
    tail = raw[max(0, len(raw) - 16384) :].lower()
    text_blob = (" ".join(f"{k} {v}" for k, v in png_text.items())).encode("utf-8", "ignore").lower()
    hay = head + b" " + tail + b" " + text_blob

    ai_found: list[str] = []
    for needle, label in AI_HINTS:
        if needle.encode("utf-8") in hay and label not in ai_found:
            ai_found.append(label)
    editor_found: list[str] = []
    for needle, label in EDITOR_HINTS:
        if needle.encode("utf-8") in hay and label not in editor_found:
            editor_found.append(label)
    return ai_found, editor_found


def maybe_generate_safe_variants(image_path: Path, out_dir: Path) -> dict[str, Any]:
    """Generate safe reverse-image crops ONLY if Pillow is already installed locally."""
    try:
        from PIL import Image, ImageChops, ImageOps  # type: ignore
    except ImportError:
        return {
            "pillow_available": False,
            "generated_files": [],
            "dhash": None,
            "note": "Pillow not installed (optional). Pure stdlib forensics ran cleanly; crop manually if needed.",
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", image_path.stem) or "image"
    saved: list[str] = []

    with Image.open(image_path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        w, h = img.size

        # 8x8 dHash for duplicate comparison against user-supplied files
        small = img.convert("L").resize((9, 8))
        pixels = list(small.getdata())
        bits = 0
        for row in range(8):
            row_start = row * 9
            for col in range(8):
                bits = (bits << 1) | (1 if pixels[row_start + col] > pixels[row_start + col + 1] else 0)
        dhash = f"{bits:016x}"

        # 1. Auto-trim uniform black/white screenshot borders
        bg_tl = Image.new("RGB", img.size, img.getpixel((0, 0)))
        diff = ImageChops.difference(img, bg_tl).convert("L").point(lambda p: 255 if p > 18 else 0)
        bbox = diff.getbbox()
        if bbox and (bbox[2] - bbox[0] < w * 0.96 or bbox[3] - bbox[1] < h * 0.96):
            trimmed = img.crop(bbox)
            p_trim = out_dir / f"{stem}_trimmed.png"
            trimmed.save(p_trim)
            saved.append(str(p_trim))

        # 2. Un-mirrored horizontal flip (catches mirrored selfies/reposts!)
        flipped = ImageOps.mirror(img)
        p_flip = out_dir / f"{stem}_unmirrored.png"
        flipped.save(p_flip)
        saved.append(str(p_flip))

        # 3. Bottom watermark/UI strip & top header strip (non-biometric context)
        strip_h = max(40, int(h * 0.22))
        p_top = out_dir / f"{stem}_top_strip.png"
        img.crop((0, 0, w, min(h, strip_h))).save(p_top)
        saved.append(str(p_top))

        p_bot = out_dir / f"{stem}_bottom_strip.png"
        img.crop((0, max(0, h - strip_h), w, h)).save(p_bot)
        saved.append(str(p_bot))

        # 4. Left/right background context panels
        side_w = max(40, int(w * 0.42))
        p_left = out_dir / f"{stem}_left_context.png"
        img.crop((0, 0, min(w, side_w), h)).save(p_left)
        saved.append(str(p_left))

        p_right = out_dir / f"{stem}_right_context.png"
        img.crop((max(0, w - side_w), 0, w, h)).save(p_right)
        saved.append(str(p_right))

    return {
        "pillow_available": True,
        "generated_files": saved,
        "dhash": dhash,
        "note": "Generated safe non-biometric orientation/border/context variants (no face-tracking crops).",
    }


def analyze_image(image_path: Path, variants_dir: Path | None = None) -> dict[str, Any]:
    raw = image_path.read_bytes()
    fmt, w, h = detect_format_and_size(raw)
    png_text = extract_png_text_chunks(raw) if fmt == "PNG" else {}
    exif_info = scan_exif_privacy_safe(raw)
    ai_hints, editor_hints = scan_signature_hints(raw, png_text)

    quality_flags: list[str] = []
    if w and h:
        min_dim = min(w, h)
        if min_dim < 320:
            quality_flags.append("Very low resolution — likely avatar thumbnail or heavily resized screenshot.")
        elif min_dim < 720:
            quality_flags.append("Medium/compressed resolution — may be a repost; hunt for a higher-res original.")
        if fmt == "JPEG" and len(raw) / max(1, w * h) < 0.08:
            quality_flags.append("Strong JPEG compression ratio — likely forwarded/re-uploaded multiple times.")

    result: dict[str, Any] = {
        "file": str(image_path),
        "bytes": len(raw),
        "format": fmt,
        "width": w,
        "height": h,
        "aspect_ratio": round(w / h, 3) if (w and h) else None,
        "possible_platform_formats": guess_aspect_hints(w, h),
        "hashes": {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "md5": hashlib.md5(raw).hexdigest(),
        },
        "exif_privacy_safe": exif_info,
        "png_safe_text_keys": list(png_text.keys()),
        "ai_provenance_hints": ai_hints,
        "editor_or_app_hints": editor_hints,
        "quality_flags": quality_flags,
        "reverse_search_engines": [
            "https://images.google.com/",
            "https://www.bing.com/visualsearch",
            "https://yandex.com/images/",
            "https://tineye.com/",
        ],
    }

    if variants_dir is not None:
        result["variants"] = maybe_generate_safe_variants(image_path, variants_dir)

    return result


def format_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Sherlock Home — Offline Image Forensics",
        "",
        f"- **File:** `{report['file']}` ({report['bytes']:,} bytes)",
        f"- **Format / Size:** `{report['format']}` · `{report['width']}×{report['height']}` (ratio `{report['aspect_ratio']}`)",
        f"- **SHA-256:** `{report['hashes']['sha256']}`",
        f"- **MD5:** `{report['hashes']['md5']}`",
    ]
    if report["possible_platform_formats"]:
        lines.append("- **Likely App / Format Hints:** " + "; ".join(report["possible_platform_formats"]))
    exif = report["exif_privacy_safe"]
    lines.append(f"- **EXIF Present:** `{exif['has_exif']}`")
    if exif["gps_present_redacted"]:
        lines.append("- **GPS Tag:** `DETECTED & REDACTED` (private location metadata intentionally stripped)")
    if exif["safe_markers"]:
        lines.append("- **Safe Header Markers:** " + " · ".join(f"`{m}`" for m in exif["safe_markers"]))
    if report["ai_provenance_hints"]:
        lines.append("- **AI / Provenance Hints:** " + ", ".join(report["ai_provenance_hints"]))
    if report["editor_or_app_hints"]:
        lines.append("- **Editor / Re-export Hints:** " + ", ".join(report["editor_or_app_hints"]))
    if report["png_safe_text_keys"]:
        lines.append("- **PNG Text Keys Present:** " + ", ".join(f"`{k}`" for k in report["png_safe_text_keys"]))
    if report["quality_flags"]:
        lines.append("")
        lines.append("## Compression & Lineage Notes")
        for f in report["quality_flags"]:
            lines.append(f"- {f}")
    if "variants" in report:
        v = report["variants"]
        lines.append("")
        lines.append("## Safe Reverse-Image Variants")
        lines.append(f"- {v['note']}")
        if v.get("dhash"):
            lines.append(f"- **8×8 dHash:** `{v['dhash']}`")
        for gf in v["generated_files"]:
            lines.append(f"- `{gf}`")
    lines.append("")
    lines.append("_Zero-API offline check. GPS/owner tags are never displayed._")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect image metadata (privacy-safe, GPS-redacted) & optionally prep safe reverse-image crops."
    )
    parser.add_argument("image_path", type=Path, help="Path to local image file")
    parser.add_argument(
        "--variants-dir",
        type=Path,
        default=None,
        help="Optional directory to write un-mirrored/trimmed/context crops (requires Pillow if already installed)",
    )
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    args = parser.parse_args()

    if not args.image_path.is_file():
        print(f"ERROR: Image file not found: {args.image_path}", file=sys.stderr)
        return 1

    report = analyze_image(args.image_path, variants_dir=args.variants_dir)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
