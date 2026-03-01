def format_int(x: float) -> str:
    try:
        return f"{int(round(x)):,}".replace(",", ".")
    except Exception:
        return "0"


def format_pct(x: float) -> str:
    try:
        return f"{x*100:.1f}%"
    except Exception:
        return "0.0%"
