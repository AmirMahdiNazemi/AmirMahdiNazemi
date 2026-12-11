"""Colour themes. Add your own by extending THEMES or via "theme_overrides" in profile.json."""

THEMES = {
    # Cold neon: deep navy, cyan -> violet
    "nebula": dict(
        bg="#060913", panel="#0a0f1f", panel2="#0d1530", line="#1d2c52", grid="#121c38",
        text="#e8eefc", dim="#7f8db0", primary="#22d3ee", secondary="#a78bfa", accent="#f472b6",
        hi="#d9fbff", heading_font="orbitron",
        ramp=["#0f1830", "#12425f", "#1796b5", "#2ee6ff", "#d3fcff"],
        palette=["#22d3ee", "#a78bfa", "#f472b6", "#facc15", "#4ade80", "#fb923c"],
    ),
    # Warm gold: black, amber -> ember (Aion = time / eternity)
    "aion": dict(
        bg="#080604", panel="#0e0a05", panel2="#150f07", line="#40300f", grid="#21180a",
        text="#f6ecd8", dim="#9d8a67", primary="#f5b942", secondary="#ff7a3d", accent="#ffe08a",
        hi="#fff4c7", heading_font="cinzel",
        ramp=["#1a1308", "#4e3711", "#9c6b14", "#f5b942", "#fff3bf"],
        palette=["#f5b942", "#ff7a3d", "#ffe08a", "#d4d4d8", "#c084fc", "#4ade80"],
    ),
}


def get_theme(cfg: dict) -> dict:
    name = cfg.get("theme", "nebula")
    if name not in THEMES:
        raise SystemExit(f"Unknown theme {name!r}. Available: {', '.join(THEMES)}")
    theme = dict(THEMES[name])
    theme.update(cfg.get("theme_overrides", {}))
    theme["name"] = name
    return theme
