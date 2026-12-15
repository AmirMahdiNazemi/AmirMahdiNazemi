#!/usr/bin/env python3
"""Fetch GitHub data and render the existing radar plus paired pixel cards.

    python scripts/radar.py --config profile.json --out dist
    python scripts/radar.py --config profile.json --out dist --demo
"""
import argparse
import json
import os
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit.data import demo_report, fetch_org, fetch_user  # noqa: E402
from kit.radar_svg import render_radar  # noqa: E402
from kit.pixel_svg import render_pixel_pack  # noqa: E402
from kit.theme import get_theme  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="profile.json")
    ap.add_argument("--pixel-config", default="scripts/pixel-profile.json")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--demo", action="store_true", help="use synthetic data (offline preview)")
    ap.add_argument("--today", help="YYYY-MM-DD, demo mode only")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    pixel_cfg_path = Path(args.pixel_config)
    pixel_cfg = json.loads(pixel_cfg_path.read_text(encoding="utf-8")) if pixel_cfg_path.exists() else cfg
    th = get_theme(cfg)
    login = cfg["login"]

    if args.demo:
        today = date.fromisoformat(args.today) if args.today else datetime.now(timezone.utc).date()
        rep = demo_report(cfg, today)
    else:
        if login.endswith("_LOGIN"):
            raise SystemExit(f'Set "login" in {args.config} to the real GitHub account name first.')
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("No token: set GH_TOKEN (or GITHUB_TOKEN).")
        fetch = fetch_org if cfg.get("kind") == "org" else fetch_user
        rep = fetch(login, token, cfg)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "radar.svg").write_text(render_radar(rep, cfg, th), encoding="utf-8")
    (out / "radar.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    render_pixel_pack(rep, pixel_cfg, out)
    print(f"radar.svg + pixel cards written to {out}/  ({rep['center']['value']:,} {rep['center']['label'].lower()})")


if __name__ == "__main__":
    main()
