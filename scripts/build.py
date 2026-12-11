#!/usr/bin/env python3
"""Build every static asset and the profile README from profile.json.

    python scripts/build.py                 # reads ./profile.json, writes ./assets and the README
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit.static_svg import card_svg, chip_svg, footer_svg, header_svg, section_svg, stack_svg  # noqa: E402
from kit.theme import get_theme  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="profile.json")
    ap.add_argument("--root", default=".", help="repository root (assets/ and README go here)")
    args = ap.parse_args()

    root = Path(args.root)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    th = get_theme(cfg)
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for old in assets.glob("*.svg"):
        old.unlink()  # keep the folder in sync with profile.json

    branch = cfg.get("branch", "main")
    base = f"https://raw.githubusercontent.com/{cfg['repo']}"
    url = lambda rel, br=branch: f"{base}/{br}/{rel}"  # noqa: E731

    def put(name: str, svg: str) -> str:
        (assets / name).write_text(svg, encoding="utf-8")
        return url(f"assets/{name}")

    header = put("header.svg", header_svg(cfg, th))
    footer = put("footer.svg", footer_svg(cfg, th))
    stack = put("stack.svg", stack_svg(cfg, th)) if cfg.get("stack") else None

    chips = []
    for c in cfg.get("chips", []):
        chips.append((put(f"chip-{c['key']}.svg", chip_svg(th, c["label"], c["value"])), c))

    projects = []
    for i, proj in enumerate(cfg.get("projects", []), 1):
        projects.append((put(f"card-{i:02d}.svg", card_svg(cfg, th, i, proj)), proj))

    # ---------------------------------------------------------------- README
    md = []
    md.append(f'<p align="center"><img src="{header}" alt="{cfg["display_name"]}" width="100%"></p>\n')
    if chips:
        row = []
        for src, c in chips:
            img = f'<img src="{src}" alt="{c["label"]} {c["value"]}" height="30">'
            row.append(f'<a href="{c["url"]}">{img}</a>' if c.get("url") else img)
        md.append('<p align="center">' + " ".join(row) + "</p>\n")

    for sec in cfg["sections"]:
        sec_src = put(f"sec-{sec['n']}-{sec['id']}.svg", section_svg(th, sec["n"], sec["title"], sec["tag"]))
        md.append(f'<img src="{sec_src}" alt="{sec["n"]} {sec["title"]}" width="100%">\n')
        kind = sec["type"]
        if kind == "identity":
            width = max(len(k) for k, _ in cfg["profile"])
            block = "\n".join(f"{k.ljust(width)}  ::  {v}" for k, v in cfg["profile"])
            md.append(f"```text\n{block}\n```\n")
            for para in cfg.get("bio", []):
                md.append(para + "\n")
        elif kind == "projects" and projects:
            cols = int(cfg.get("project_columns", 3))
            pct = 100 // cols
            rows = [projects[i : i + cols] for i in range(0, len(projects), cols)]
            html = ["<table>"]
            for r in rows:
                html.append("<tr>")
                for src, proj in r:
                    img = f'<img src="{src}" alt="{proj["name"]}" width="100%">'
                    cell = f'<a href="{proj["url"]}">{img}</a>' if proj.get("url") else img
                    html.append(f'<td width="{pct}%" valign="top">{cell}</td>')
                html.append("</tr>")
            html.append("</table>\n")
            md.append("\n".join(html))
            if cfg.get("projects_note"):
                md.append(cfg["projects_note"] + "\n")
        elif kind == "stack" and stack:
            md.append(f'<img src="{stack}" alt="Technology stack" width="100%">\n')
        elif kind == "principles":
            md.append("\n".join(f"- **{t}.** {d}" for t, d in cfg.get("principles", [])) + "\n")
        elif kind == "radar":
            radar = url("radar.svg", "output")
            md.append(f'<p align="center"><img src="{radar}" alt="Contribution radar" width="100%"></p>\n')
            if cfg.get("radar", {}).get("caption"):
                md.append(f'<p align="center"><sub>{cfg["radar"]["caption"]}</sub></p>\n')
        elif kind == "contact":
            md.append(cfg["contact"].get("text", "") + "\n")
            links = cfg["contact"].get("links", [])
            if links:
                md.append("\n".join(f"- [{l['label']}]({l['url']})" for l in links) + "\n")

    md.append(f'<p align="center"><img src="{footer}" alt="End of transmission" width="100%"></p>\n')

    readme = root / ("profile/README.md" if cfg.get("kind") == "org" else "README.md")
    readme.parent.mkdir(parents=True, exist_ok=True)
    readme.write_text("\n".join(md), encoding="utf-8")
    if cfg["repo"].startswith("ORG_LOGIN"):
        print("WARNING: set \"login\" and \"repo\" in profile.json to the real organisation name, then rebuild.")
    print(f"built {len(list(assets.glob('*.svg')))} assets + {readme}")


if __name__ == "__main__":
    main()
