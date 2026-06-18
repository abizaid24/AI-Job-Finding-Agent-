def score_color(score: int) -> str:
    """Return a hex color for the match score."""
    if score >= 75:
        return "#16a34a"   # green
    elif score >= 50:
        return "#d97706"   # amber
    return "#dc2626"       # red


def score_label(score: int) -> str:
    if score >= 75:
        return "Strong Match"
    elif score >= 50:
        return "Good Match"
    elif score >= 30:
        return "Partial Match"
    return "Low Match"


def skill_chips_html(skills: list, highlight: list = None, size: str = "small") -> str:
    """
    Render a list of skills as colored HTML chips.
    Skills in 'highlight' get a green tint (matched skills).
    """
    highlight_set = {s.lower() for s in (highlight or [])}
    font_size = "0.75rem" if size == "small" else "0.85rem"

    chips = []
    for skill in skills:
        if skill.lower() in highlight_set:
            style = f"background:#dcfce7;color:#16a34a;border:1px solid #bbf7d0;"
        else:
            style = f"background:#f1f5f9;color:#475569;border:1px solid #e2e8f0;"

        chips.append(
            f'<span style="{style}padding:3px 10px;border-radius:999px;'
            f'font-size:{font_size};margin:2px;display:inline-block;">{skill}</span>'
        )

    return " ".join(chips)
