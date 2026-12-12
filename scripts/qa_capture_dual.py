#!/usr/bin/env python3
"""Dual-viewport (Desktop 1440x900 + Mobile 390x844) headless Chromium visual QA script.

Verifies:
- Zero console errors and zero uncaught page errors
- Zero horizontal overflow (scrollWidth <= innerWidth)
- Automatic responsive aspect switching (desktop 16:9 vs mobile 9:16 WebP selection)
- Captures scroll progress 0%, 50%, 100% screenshots + combined 2x3 contact sheet
"""

import argparse
import base64
import functools
import http.server
import json
import re
import shutil
import socketserver
import threading
from pathlib import Path

from PIL import Image, ImageDraw


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def inline_relative_webps(html: str, base_dir: Path) -> str:
    """Inline relative assets/*.webp references into data URIs for sandboxed set_content fallback."""
    resolved_base = base_dir.resolve()

    def _repl(match: re.Match) -> str:
        rel_path = match.group(1)
        asset_file = (resolved_base / rel_path).resolve()
        if (
            asset_file.is_relative_to(resolved_base)
            and asset_file.exists()
            and asset_file.suffix.lower() == ".webp"
        ):
            b64 = base64.b64encode(asset_file.read_bytes()).decode("ascii")
            return f'"data:image/webp;base64,{b64}"'
        return match.group(0)

    return re.sub(r'"(assets/[^"]+\.webp)"', _repl, html)


def load_page(page, url: str, target_path: Path) -> str:
    """Load via local HTTP server; fallback to set_content if enterprise policy blocks localhost."""
    try:
        page.goto(url, wait_until="networkidle")
        return "http"
    except Exception:
        raw_html = target_path.read_text(encoding="utf-8")
        inlined_html = inline_relative_webps(raw_html, target_path.parent)
        page.set_content(inlined_html, wait_until="load")
        return "set_content"


def capture_viewport(browser, url: str, target_path: Path, label: str, viewport: dict, is_mobile: bool, out_dir: Path) -> dict:
    ctx = browser.new_context(
        viewport=viewport,
        device_scale_factor=1,
        is_mobile=is_mobile,
        has_touch=is_mobile,
    )
    page = ctx.new_page()
    console_errors: list[str] = []
    page_errors: list[str] = []

    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))

    load_mode = load_page(page, url, target_path)
    try:
        page.wait_for_function(
            """() => {
                const img = document.querySelector('img[data-hero-asset="bgDay"], img[data-asset="bgDay"]');
                return img && img.complete && img.naturalWidth > 0;
            }""",
            timeout=5000,
        )
    except Exception:
        pass
    page.wait_for_timeout(300)

    metrics = page.evaluate(
        """() => {
            const bgDay = document.querySelector('img[data-hero-asset="bgDay"], img[data-asset="bgDay"]');
            const heroStage = document.querySelector('.hero-stage, .hero-track, #heroTrack');
            const heroHeight = heroStage ? heroStage.scrollHeight : document.documentElement.scrollHeight;
            const maxScroll = Math.max(0, heroHeight - window.innerHeight);
            return {
                innerWidth: window.innerWidth,
                innerHeight: window.innerHeight,
                scrollWidth: document.documentElement.scrollWidth,
                overflowX: document.documentElement.scrollWidth > window.innerWidth,
                bgDayNaturalWidth: bgDay ? bgDay.naturalWidth : 0,
                bgDayNaturalHeight: bgDay ? bgDay.naturalHeight : 0,
                maxScroll: maxScroll
            };
        }"""
    )

    shots: list[str] = []
    for pct in (0, 50, 100):
        target_y = int(metrics["maxScroll"] * (pct / 100.0))
        page.evaluate(f"window.scrollTo(0, {target_y})")
        page.wait_for_timeout(350)
        shot_path = out_dir / f"{label}_{pct:03d}.png"
        page.screenshot(path=str(shot_path), full_page=False)
        shots.append(str(shot_path))

    ctx.close()
    return {
        "label": label,
        "load_mode": load_mode,
        "viewport": f"{metrics['innerWidth']}x{metrics['innerHeight']}",
        "overflow_x": metrics["overflowX"],
        "scroll_width": metrics["scrollWidth"],
        "bg_day_natural": f"{metrics['bgDayNaturalWidth']}x{metrics['bgDayNaturalHeight']}",
        "console_errors": console_errors,
        "page_errors": page_errors,
        "shots": shots,
    }


def build_contact_sheet(desktop_shots: list[str], mobile_shots: list[str], out_path: Path) -> None:
    d_w, d_h = 480, 300
    m_w, m_h = 195, 422
    pad = 16
    header = 34
    canvas_w = pad * 4 + d_w * 3
    canvas_h = pad * 3 + header * 2 + d_h + m_h
    sheet = Image.new("RGB", (canvas_w, canvas_h), (16, 20, 24))
    draw = ImageDraw.Draw(sheet)

    draw.text((pad, 10), "DESKTOP 1440x900 (16:9) — Scroll 0% / 50% / 100%", fill=(232, 192, 104))
    for i, path in enumerate(desktop_shots):
        with Image.open(path) as im:
            thumb = im.resize((d_w, d_h), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (pad + i * (d_w + pad), header))

    m_top = header + d_h + pad
    draw.text((pad, m_top + 6), "MOBILE 390x844 (9:16) — Scroll 0% / 50% / 100%", fill=(232, 192, 104))
    for i, path in enumerate(mobile_shots):
        with Image.open(path) as im:
            thumb = im.resize((m_w, m_h), Image.Resampling.LANCZOS)
            x = pad + i * (d_w + pad) + (d_w - m_w) // 2
            sheet.paste(thumb, (x, m_top + header))

    sheet.save(out_path, format="JPEG", quality=88)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dual-viewport headless Chromium QA capture for Parallax Banana 3.")
    parser.add_argument("target", help="Path to index.html or standalone .html file")
    parser.add_argument("-o", "--output-dir", default="qa_out", help="Directory for screenshots and report")
    parser.add_argument(
        "--allow-single-aspect",
        action="store_true",
        help="Allow legacy 5-layer single-aspect builds where desktop and mobile share the same backdrop.",
    )
    args = parser.parse_args()

    target_path = Path(args.target).resolve()
    if not target_path.exists() or not target_path.is_file():
        raise SystemExit(f"Target HTML file not found: {target_path}")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Playwright is required for headless QA capture. Install with: pip install playwright && playwright install chromium"
        ) from exc

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    httpd, port = start_static_server(target_path.parent)
    url = f"http://127.0.0.1:{port}/{target_path.name}"

    try:
        with sync_playwright() as p:
            chrome_bin = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
            browser = p.chromium.launch(headless=True, executable_path=chrome_bin) if chrome_bin else p.chromium.launch(headless=True)

            desktop_report = capture_viewport(
                browser, url, target_path, "desktop_1440x900", {"width": 1440, "height": 900}, False, out_dir
            )
            mobile_report = capture_viewport(
                browser, url, target_path, "mobile_390x844", {"width": 390, "height": 844}, True, out_dir
            )
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    sheet_path = out_dir / "dual_viewport_contact_sheet.jpg"
    build_contact_sheet(desktop_report["shots"], mobile_report["shots"], sheet_path)

    aspect_ok = args.allow_single_aspect or (
        desktop_report["bg_day_natural"] != mobile_report["bg_day_natural"]
    )
    report = {
        "target": str(target_path),
        "desktop": desktop_report,
        "mobile": mobile_report,
        "contact_sheet": str(sheet_path),
        "all_passed": (
            not desktop_report["overflow_x"]
            and not mobile_report["overflow_x"]
            and len(desktop_report["console_errors"]) == 0
            and len(desktop_report["page_errors"]) == 0
            and len(mobile_report["console_errors"]) == 0
            and len(mobile_report["page_errors"]) == 0
            and aspect_ok
            and desktop_report["bg_day_natural"] != "0x0"
            and mobile_report["bg_day_natural"] != "0x0"
        ),
    }
    report_path = out_dir / "qa_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
