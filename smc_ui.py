"""Look & feel of the SMC GR Finder: icons, theme colours and the redesigned page templates.

© 2026 Asterisk Technologies. All rights reserved.

The app (smc_gr_finder.py) loads TEMPLATES from here. Light ("Aurora") and dark ("Midnight")
themes share one set of colour tokens; each person can switch on their own device.
"""
import colorsys

from markupsafe import Markup

# ---------------------------------------------------------------- line icons (24x24, stroke = currentColor)
ICONS = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9v11.5h13V9"/><path d="M10 20.5v-6h4v6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20.5 20.5-4.2-4.2"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "fileup": '<path d="M14 3H6.5A2.5 2.5 0 0 0 4 5.5v13A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V9z"/><path d="M14 3v6h6"/><path d="M12 18v-6"/><path d="m9 14.5 3-3 3 3"/>',
    "pulse": '<path d="M3 12h4l2.5-6 5 12 2.5-6h4"/>',
    "sparkles": '<path d="M10 3.5 11.6 8 16 9.6l-4.4 1.6L10 15.7l-1.6-4.5L4 9.6 8.4 8z"/><path d="m18 14 .9 2.1L21 17l-2.1.9L18 20l-.9-2.1L15 17l2.1-.9z"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12 18.4 5.6"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01" stroke-width="2.8"/>',
    "bell": '<path d="M6 8.5a6 6 0 0 1 12 0c0 6.5 2.5 8.5 2.5 8.5h-17S6 15 6 8.5"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8"/><path d="M18.5 14.2A6.5 6.5 0 0 1 21.5 20"/>',
    "power": '<path d="M12 3v9"/><path d="M18.4 6.6a9 9 0 1 1-12.8 0"/>',
    "sliders": '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "logout": '<path d="M9 21H5.5A2.5 2.5 0 0 1 3 18.5v-13A2.5 2.5 0 0 1 5.5 3H9"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/>',
    "shield": '<path d="M12 21.5s7.5-3.5 7.5-9.5V5.5L12 2.5l-7.5 3V12c0 6 7.5 9.5 7.5 9.5z"/><path d="m9 12 2 2 4-4"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="8" ry="2.8"/><path d="M4 5.5v13c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8v-13"/><path d="M4 12c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8"/>',
    "undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "history": '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1L3.5 8.5"/><path d="M3.5 3.5v5h5"/><path d="M12 7.5V12l3 2"/>',
    "mail": '<rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="m3 7 9 6 9-6"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="9" cy="9" r="2"/><path d="m21 15-4.5-4.5L6 21"/>',
    "wifi": '<path d="M5 12.6a10 10 0 0 1 14 0"/><path d="M2 9a14.5 14.5 0 0 1 20 0"/><path d="M8.5 16a5 5 0 0 1 7 0"/><path d="M12 19.5h.01" stroke-width="2.8"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "refresh": '<path d="M20.5 12a8.5 8.5 0 0 1-15 5.4L3.5 15"/><path d="M3.5 12a8.5 8.5 0 0 1 15-5.4L20.5 9"/><path d="M20.5 4v5h-5"/><path d="M3.5 20v-5h5"/>',
    "download": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4.5 20.5h15"/>',
    "upload": '<path d="M12 15V3"/><path d="m7 8 5-5 5 5"/><path d="M4.5 20.5h15"/>',
    "terminal": '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="m7 9 3 3-3 3"/><path d="M12.5 15h4.5"/>',
    "key": '<circle cx="8" cy="15" r="4.5"/><path d="m11.3 11.7 8.7-8.7"/><path d="m16.5 6.5 2.5 2.5"/><path d="m14.5 8.5 2 2"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10.5" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "printer": '<path d="M6.5 9V3h11v6"/><rect x="6.5" y="14" width="11" height="7" rx="1"/><path d="M6.5 18h-2a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h15a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>',
    "palette": '<path d="M12 2.5a9.5 9.5 0 0 0 0 19c1.1 0 1.8-.8 1.8-1.8 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-1 .8-1.8 1.8-1.8h2.1a4.8 4.8 0 0 0 4.8-4.8c0-4.6-4.3-8.2-9.5-8.2z"/><circle cx="7.5" cy="11" r="1.2" fill="currentColor"/><circle cx="10" cy="7" r="1.2" fill="currentColor"/><circle cx="14.5" cy="7" r="1.2" fill="currentColor"/>',
    "layout": '<rect x="3" y="3" width="7.5" height="9" rx="1.5"/><rect x="13.5" y="3" width="7.5" height="5" rx="1.5"/><rect x="13.5" y="11" width="7.5" height="10" rx="1.5"/><rect x="3" y="15" width="7.5" height="6" rx="1.5"/>',
    "map": '<path d="M12 21s-6.5-5.8-6.5-11a6.5 6.5 0 0 1 13 0c0 5.2-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    "megaphone": '<path d="M3.5 10.5v3a1 1 0 0 0 1 1H7l5 4.5v-14L7 9.5H4.5a1 1 0 0 0-1 1z"/><path d="M16 8.5a5 5 0 0 1 0 7"/><path d="M18.8 5.8a9 9 0 0 1 0 12.4"/>',
    "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "zap": '<path d="M13 2.5 4.5 13.5h6.5l-1 8 8.5-11h-6.5z"/>',
    "monitor": '<rect x="2.5" y="4" width="19" height="12.5" rx="2.5"/><path d="M8 20.5h8M12 16.5v4"/>',
    "coffee": '<path d="M4 9h12.5v4.5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16.5 10h1.3a2.5 2.5 0 0 1 0 5h-1.6"/><path d="M8 2.5v3M12 2.5v3"/>',
    "play": '<path d="M7 4.5v15l12-7.5z"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 2.5v3M15 2.5v3M9 18.5v3M15 18.5v3M2.5 9h3M2.5 15h3M18.5 9h3M18.5 15h3"/>',
    "alert": '<path d="M12 3 2.5 19.5h19z"/><path d="M12 10v4"/><path d="M12 17h.01" stroke-width="2.8"/>',
    "quote": '<path d="M10 11H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v5c0 3-1.5 5-4.5 6"/><path d="M19 11h-4a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v5c0 3-1.5 5-4.5 6"/>',
    "camera": '<path d="M3 8.5A2.5 2.5 0 0 1 5.5 6H7l1.5-2.5h7L17 6h1.5A2.5 2.5 0 0 1 21 8.5v9a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 17.5z"/><circle cx="12" cy="13" r="3.5"/>',
    "trash": '<path d="M4 6.5h16"/><path d="M9.5 6.5V4h5v2.5"/><path d="M6 6.5 7 20.5h10l1-14"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18z"/>',
    "save": '<path d="M5 3.5h11l3.5 3.5v11.5a2 2 0 0 1-2 2h-12.5a2 2 0 0 1-2-2v-13a2 2 0 0 1 2-2z"/><path d="M7.5 3.5v5h8v-5"/><rect x="7.5" y="13" width="9" height="7.5" rx="1"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>',
    "keyboard": '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/><path d="M6.5 10h.01M10 10h.01M14 10h.01M17.5 10h.01" stroke-width="2.6"/><path d="M8 14.2h8"/>',
    "usb": '<rect x="7" y="2.5" width="10" height="7" rx="1.2"/><path d="M10 5.5h.01M14 5.5h.01" stroke-width="2.6"/><path d="M5.5 9.5h13v6a5 5 0 0 1-5 5h-3a5 5 0 0 1-5-5z"/>',
    "drive": '<rect x="2.5" y="13" width="19" height="7" rx="2.2"/><path d="M5 13 7.5 5.5h9L19 13"/><path d="M17 16.5h.01M14 16.5h.01" stroke-width="2.6"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5"/><path d="M12 7.6h.01" stroke-width="2.8"/>',
    "code": '<path d="m8.5 7-5 5 5 5M15.5 7l5 5-5 5"/>',
    "scale": '<path d="M12 3.5v17M7.5 20.5h9M6 7h12"/><path d="M3.5 14.5 6 7.5l2.5 7a2.6 2.6 0 0 1-5 0zM15.5 14.5 18 7.5l2.5 7a2.6 2.6 0 0 1-5 0z"/>',
    "file": '<path d="M14 3H6.5A2.5 2.5 0 0 0 4 5.5v13A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V9z"/><path d="M14 3v6h6"/><path d="M8 13h8M8 17h5.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
}


def ic(name, size=18, cls=""):
    """An inline SVG line icon, e.g. {{ ic('search') }}."""
    return Markup(f'<svg class="i {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
                  f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
                  f'aria-hidden="true">{ICONS.get(name, "")}</svg>')


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def _hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h % 1, max(0, min(1, l)), max(0, min(1, s)))
    return _hex(r * 255, g * 255, b * 255)


def _mix(c1, c2, amount):
    """amount 0 → c1, 1 → c2"""
    a, b = _rgb(c1), _rgb(c2)
    return _hex(*(x + (y - x) * amount for x, y in zip(a, b)))


def _lum(hex_color):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _button_shade(h, l, s):
    """As bright as possible while white text on it stays readable (contrast about 4:1 or better)."""
    l = min(max(l, 0.50), 0.58)
    s = max(s, 0.60)
    c = _hls(h, l, s)
    while _lum(c) > 0.21 and l > 0.2:
        l -= 0.02
        c = _hls(h, l, s)
    return c


def theme_colors(color):
    """All accent shades used by both themes, made from the one colour the Master picked."""
    r, g, b = (v / 255 for v in _rgb(color))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    p3 = _hls(h + 0.11, l, min(1, s * 1.05 + 0.05))         # partner colour for gradients (hue +40°)
    pt = _hls(h, max(l, 0.70), max(s, 0.62))                # bright accent for the dark theme
    p3t = _hls(h + 0.11, max(l, 0.74), max(s, 0.62))
    R, G, B = _rgb(color)
    tr, tg, tb = _rgb(pt)
    return dict(
        p2=_mix(color, "#ffffff", 0.18), p3=p3, pt=pt, p3t=p3t,
        ring=f"rgba({R},{G},{B},.14)", glow=f"rgba({R},{G},{B},.55)", g1=f"rgba({R},{G},{B},.20)",
        ringd=f"rgba({tr},{tg},{tb},.16)", glowd=f"rgba({tr},{tg},{tb},.45)", g1d=f"rgba({R},{G},{B},.38)",
        af1=_mix(color, "#ffffff", 0.94), af2=_mix(color, "#ffffff", 0.84), af3=_mix(p3, "#ffffff", 0.80),
        pb=_button_shade(h, l, s), p3b=_button_shade(h + 0.11, l, s),
        af1d=_mix(color, "#0d1426", 0.86), af2d=_mix(color, "#0d1426", 0.70), af3d=_mix(p3, "#0d1426", 0.66),
    )


def avatar_style(name):
    """A stable colour pair for people without a photo."""
    hue = sum(ord(c) * (i + 1) for i, c in enumerate(name or "?")) % 360
    return f"background:linear-gradient(135deg,hsl({hue} 70% 56%),hsl({(hue + 40) % 360} 72% 44%))"


# ---------------------------------------------------------------- Material Design 3 (Google style)
from functools import lru_cache  # noqa: E402


def _lstar(hex_color):
    """Perceived lightness L* (0–100) — Material 3 calls it the colour's "tone"."""
    y = _lum(hex_color)
    return 116 * y ** (1 / 3) - 16 if y > 216 / 24389 else y * 24389 / 27


def _tone(h, s, tone):
    """The colour with this hue and saturation at the given Material tone (0 = black … 100 = white)."""
    if tone >= 100:
        return "#ffffff"
    if tone <= 0:
        return "#000000"
    lo, hi = 0.0, 1.0
    for _ in range(20):
        mid = (lo + hi) / 2
        if _lstar(_hls(h, mid, s)) < tone:
            lo = mid
        else:
            hi = mid
    return _hls(h, (lo + hi) / 2, s)


MD_VARIANTS = [("tonal", "Tonal", "Calm, balanced — Google's default"),
               ("vibrant", "Vibrant", "Bolder, more colourful"),
               ("expressive", "Expressive", "Playful mix of related colours"),
               ("neutral", "Neutral", "Mostly grey, colour only for highlights")]


@lru_cache(maxsize=64)
def md3_scheme(color, variant="tonal"):
    """Material 3 colour roles (light + dark) made from one seed colour, like Android's dynamic colour."""
    r, g, b = (v / 255 for v in _rgb(color))
    h, _l, s = colorsys.rgb_to_hls(r, g, b)
    ps = min(0.9, max(s, 0.42))
    cfg = {  # primary sat, secondary sat, secondary hue shift, tertiary sat, tertiary hue shift, neutral sat, neutral-variant sat
        "tonal": (ps, min(0.28, ps * 0.4), 0, 0.42, 1 / 6, 0.05, 0.10),
        "vibrant": (min(1.0, max(s, 0.78)), 0.5, 0.03, 0.6, 0.1, 0.08, 0.14),
        "expressive": (ps, 0.42, -0.12, 0.55, 0.33, 0.07, 0.12),
        "neutral": (min(ps, 0.16), 0.1, 0, 0.14, 1 / 6, 0.02, 0.04),
    }.get(variant) or (ps, min(0.28, ps * 0.4), 0, 0.42, 1 / 6, 0.05, 0.10)

    def P(t): return _tone(h, cfg[0], t)
    def S(t): return _tone(h + cfg[2], cfg[1], t)
    def T(t): return _tone(h + cfg[4], cfg[3], t)
    def N(t): return _tone(h, cfg[5], t)
    def NV(t): return _tone(h, cfg[6], t)

    light = dict(primary=P(40), on_primary="#ffffff", primary_container=P(90), on_primary_container=P(10),
                 secondary=S(40), secondary_container=S(90), on_secondary_container=S(10),
                 tertiary=T(40), tertiary_container=T(90), on_tertiary_container=T(10),
                 surface=N(98), sc_lowest="#ffffff", sc_low=N(96), sc=N(94), sc_high=N(92), sc_highest=N(90),
                 on_surface=N(10), on_surface_variant=NV(30), outline=NV(50), outline_variant=NV(80),
                 inverse_surface=N(20), inverse_on_surface=N(95), inverse_primary=P(80),
                 error="#b3261e", on_error="#ffffff", error_container="#f9dedc", on_error_container="#410e0b")
    dark = dict(primary=P(80), on_primary=P(20), primary_container=P(30), on_primary_container=P(90),
                secondary=S(80), secondary_container=S(30), on_secondary_container=S(90),
                tertiary=T(80), tertiary_container=T(30), on_tertiary_container=T(90),
                surface=N(6), sc_lowest=N(4), sc_low=N(10), sc=N(12), sc_high=N(17), sc_highest=N(22),
                on_surface=N(90), on_surface_variant=NV(80), outline=NV(60), outline_variant=NV(30),
                inverse_surface=N(90), inverse_on_surface=N(20), inverse_primary=P(40),
                error="#f2b8b5", on_error="#601410", error_container="#8c1d18", on_error_container="#f9dedc")
    return {"light": light, "dark": dark}


def _rgba(hex_color, a):
    R, G, B = _rgb(hex_color)
    return f"rgba({R},{G},{B},{a})"


@lru_cache(maxsize=64)
def md3_css(color, variant="tonal"):
    """CSS variables for the Material 3 style, light and dark."""
    out = []
    for mode, c in md3_scheme(color, variant).items():
        dark = mode == "dark"
        v = {f"--md-{k.replace('_', '-')}": val for k, val in c.items()}
        v.update({
            "--bg": c["surface"], "--card": c["sc_low"], "--solid": c["sc_lowest"], "--glassb": "transparent",
            "--topbg": c["surface"], "--bar": c["sc"], "--side": c["sc_low"],
            "--t": c["on_surface"], "--m": c["on_surface_variant"], "--line": c["outline_variant"], "--line2": c["outline"],
            "--chip": c["sc_highest"], "--hover": _rgba(c["on_surface"], .08), "--inp": "transparent",
            "--acc": c["primary"], "--gt1": c["primary"], "--gt2": c["primary"], "--bt1": c["primary"], "--bt2": c["primary"],
            "--ring": _rgba(c["primary"], .12), "--glow": "transparent",
            "--st-onp": _rgba(c["on_primary"], .10), "--st-on": _rgba(c["on_surface"], .10),
            "--dis-bg": _rgba(c["on_surface"], .12), "--dis-t": _rgba(c["on_surface"], .38),
            "--rail-on": c["secondary_container"], "--rail-on-t": c["on_secondary_container"],
            "--al": c["on_surface"], "--af1": c["sc"], "--af2": c["primary_container"], "--af3": c["tertiary_container"],
            "--e1": "0 1px 3px rgba(0,0,0,.5),0 1px 3px 1px rgba(0,0,0,.3)" if dark else "0 1px 2px rgba(0,0,0,.12),0 1px 3px 1px rgba(0,0,0,.07)",
            "--e2": "0 1px 3px rgba(0,0,0,.5),0 2px 6px 2px rgba(0,0,0,.3)" if dark else "0 1px 2px rgba(0,0,0,.16),0 2px 6px 2px rgba(0,0,0,.09)",
            "--e3": "0 2px 4px rgba(0,0,0,.5),0 6px 12px 4px rgba(0,0,0,.35)" if dark else "0 1px 3px rgba(0,0,0,.2),0 4px 8px 3px rgba(0,0,0,.12)",
        })
        v["--shadow"] = v["--e1"]
        out.append(f"html[data-style=md3][data-theme={mode}]{{" + ";".join(f"{k}:{val}" for k, val in v.items()) + "}")
    return Markup("\n".join(out))


def md3_swatches(color):
    """Three colours per Material scheme, for the previews in Settings."""
    out = {}
    for v, _l, _d in MD_VARIANTS:
        c = md3_scheme(color, v)["light"]
        out[v] = [c["primary"], c["secondary_container"], c["tertiary_container"], c["sc"]]
    return out


# ---------------------------------------------------------------- styles
CSS = r"""
:root{
 --p:{{ S.color }};--p2:{{ th.p2 }};--p3:{{ th.p3 }};--pt:{{ th.pt }};--p3t:{{ th.p3t }};
 --font:"SF Pro Text",-apple-system,BlinkMacSystemFont,"Segoe UI Variable Text","Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;
 --mono:ui-monospace,"SF Mono","JetBrains Mono",Menlo,Consolas,monospace;
 --r:22px;--rb:12px;--rn:13px;--rail-on:var(--ring);--rail-on-t:var(--acc);
 --bg:#eef1f8;--g1:{{ th.g1 }};--g2:rgba(34,211,238,.15);--g3:rgba(167,139,250,.16);--gridc:rgba(15,23,42,.035);
 --card:rgba(255,255,255,.74);--solid:#fff;--glassb:rgba(255,255,255,.8);--topbg:rgba(238,241,248,.72);--bar:rgba(255,255,255,.86);
 --t:#0b1220;--m:#64748b;--line:rgba(15,23,42,.08);--line2:rgba(15,23,42,.15);
 --chip:rgba(15,23,42,.05);--hover:rgba(15,23,42,.045);--inp:rgba(255,255,255,.94);
 --shadow:0 1px 2px rgba(15,23,42,.04),0 14px 36px -16px rgba(15,23,42,.16);
 --ring:{{ th.ring }};--glow:{{ th.glow }};--acc:var(--p);--gt1:var(--p);--gt2:var(--p3);--bt1:var(--p);--bt2:var(--p3);
 --ok:#15803d;--okbg:rgba(22,163,74,.10);--bad:#dc2626;--badbg:rgba(220,38,38,.08);--warn:#b45309;--warnbg:rgba(217,119,6,.11);
 --info:#2563eb;--infobg:rgba(37,99,235,.09);--side:rgba(255,255,255,.55);
 --al:#1f2a44;--af1:{{ th.af1 }};--af2:{{ th.af2 }};--af3:{{ th.af3 }};--win:#fcd34d;
 color-scheme:light}
[data-theme=dark]{
 --bg:#05070f;--g1:{{ th.g1d }};--g2:rgba(34,211,238,.10);--g3:rgba(167,139,250,.14);--gridc:rgba(148,163,184,.06);
 --card:rgba(15,22,42,.62);--solid:#0d1426;--glassb:rgba(148,163,255,.10);--topbg:rgba(5,7,15,.62);--bar:rgba(13,20,38,.88);
 --t:#e7ecfb;--m:#8d99b8;--line:rgba(148,163,184,.12);--line2:rgba(148,163,184,.24);
 --chip:rgba(148,163,184,.10);--hover:rgba(148,163,184,.08);--inp:rgba(6,10,22,.62);
 --shadow:0 0 0 1px rgba(255,255,255,.015),0 24px 48px -24px rgba(0,0,0,.75);
 --ring:{{ th.ringd }};--glow:{{ th.glowd }};--acc:var(--pt);--gt1:var(--pt);--gt2:var(--p3t);--bt1:{{ th.pb }};--bt2:{{ th.p3b }};
 --ok:#4ade80;--okbg:rgba(34,197,94,.13);--bad:#f87171;--badbg:rgba(248,113,113,.13);--warn:#fbbf24;--warnbg:rgba(251,191,36,.13);
 --info:#60a5fa;--infobg:rgba(96,165,250,.13);--side:rgba(10,15,30,.55);
 --al:#c7d2fe;--af1:{{ th.af1d }};--af2:{{ th.af2d }};--af3:{{ th.af3d }};--win:#fbbf24;
 color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:var(--font);background:var(--bg);color:var(--t);font-size:15px;line-height:1.45;-webkit-font-smoothing:antialiased;min-height:100vh}
body::before{content:"";position:fixed;inset:0;z-index:-2;pointer-events:none;background:radial-gradient(55% 45% at 0% 0%,var(--g1),transparent 70%),radial-gradient(45% 40% at 100% 0%,var(--g3),transparent 70%),radial-gradient(50% 45% at 85% 100%,var(--g2),transparent 70%)}
body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background-image:linear-gradient(var(--gridc) 1px,transparent 1px),linear-gradient(90deg,var(--gridc) 1px,transparent 1px);background-size:46px 46px;-webkit-mask-image:radial-gradient(ellipse 80% 60% at 50% 0%,#000 20%,transparent 80%);mask-image:radial-gradient(ellipse 80% 60% at 50% 0%,#000 20%,transparent 80%)}
a{color:var(--acc);text-underline-offset:3px}
.i{flex-shrink:0;vertical-align:-3px}
h1{font-size:32px;letter-spacing:-.025em;margin:4px 0 18px;font-weight:750;line-height:1.15}
h3{margin:0 0 12px;font-size:17px;letter-spacing:-.01em}
code{font-family:var(--mono);font-size:.92em;background:var(--chip);padding:1px 6px;border-radius:6px}
/* ---------- shell ---------- */
.app{display:flex;min-height:100vh}
.side{width:262px;flex-shrink:0;position:sticky;top:0;height:100vh;padding:18px 14px;display:flex;flex-direction:column;gap:2px;background:var(--side);backdrop-filter:blur(24px) saturate(160%);-webkit-backdrop-filter:blur(24px) saturate(160%);border-right:1px solid var(--line);overflow-y:auto}
.brand{display:flex;align-items:center;gap:12px;padding:4px 8px 10px;color:var(--t);text-decoration:none}
.brand>div>b{display:block;font-size:16.5px;letter-spacing:-.01em;line-height:1.2}.brand>div>span{display:block;color:var(--m);font-size:12.5px}
.logo{width:42px;height:42px;border-radius:13px;object-fit:contain;background:#fff;flex-shrink:0;box-shadow:var(--shadow)}
.logo.big{width:64px;height:64px;border-radius:18px}
.brandmark{width:42px;height:42px;border-radius:13px;display:inline-flex;align-items:center;justify-content:center;color:#fff;background:linear-gradient(135deg,var(--bt1),var(--bt2));box-shadow:0 10px 24px -10px var(--glow),inset 0 1px 0 rgba(255,255,255,.25);flex-shrink:0;font-weight:800;font-size:14px;letter-spacing:.03em;font-family:var(--mono)}
.brandmark.big{width:64px;height:64px;border-radius:18px;font-size:20px}
.nav-group{font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--m);opacity:.75;padding:16px 12px 6px}
a.nav{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:var(--rn);color:var(--m);font-weight:560;text-decoration:none;position:relative;transition:background .15s,color .15s}
a.nav:hover{background:var(--hover);color:var(--t)}
a.nav.on{background:var(--solid);color:var(--t);box-shadow:var(--shadow)}
a.nav.on .i{color:var(--acc)}
[data-theme=dark] a.nav.on{background:linear-gradient(90deg,var(--ring),rgba(0,0,0,0));box-shadow:inset 0 0 0 1px var(--line)}
[data-theme=dark] a.nav.on::before{content:"";position:absolute;left:-14px;top:9px;bottom:9px;width:3px;border-radius:3px;background:linear-gradient(var(--pt),var(--p3t));box-shadow:0 0 12px var(--glow)}
.nbadge{margin-left:auto;background:linear-gradient(135deg,#f43f5e,#e11d48);color:#fff;border-radius:99px;font-size:11px;font-weight:700;padding:1px 7px;line-height:1.5}
.grow{flex:1;min-height:14px}
.me{display:flex;align-items:center;gap:10px;padding:10px;border-radius:16px;background:var(--card);border:1px solid var(--line);text-decoration:none;color:var(--t);transition:background .15s}
.me:hover{background:var(--hover)}
.me .nm{min-width:0}.me .nm b{display:block;font-size:14px;overflow:hidden;text-overflow:ellipsis}.me .nm span{font-size:12px;color:var(--m)}
.av{width:38px;height:38px;border-radius:50%;object-fit:cover;flex-shrink:0;display:inline-grid;place-items:center;font-weight:700;color:#fff;font-size:14px;letter-spacing:.02em;box-shadow:0 0 0 2px var(--solid)}
.av.sm{width:28px;height:28px;font-size:11px}.av.xl{width:92px;height:92px;font-size:30px}
.side-tools{display:flex;gap:6px;margin-top:8px}.side-tools .tbtn{flex:1}
.tbtn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:38px;padding:0 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--t);cursor:pointer;font:inherit;font-size:13px;font-weight:560;text-decoration:none;transition:background .15s}
.tbtn:hover{background:var(--hover)}
.th-sun{display:none}[data-theme=dark] .th-sun{display:inline}[data-theme=dark] .th-moon{display:none}
.main{flex:1;min-width:0;display:flex;flex-direction:column}
.top{position:sticky;top:0;z-index:15;display:flex;align-items:center;gap:12px;padding:14px 32px;background:var(--topbg);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);border-bottom:1px solid var(--line)}
.when{color:var(--m);font-size:13.5px;display:flex;align-items:center;gap:9px;white-space:nowrap}
.live{width:8px;height:8px;border-radius:50%;background:#22c55e;flex-shrink:0;box-shadow:0 0 0 0 rgba(34,197,94,.6);animation:pulse 2s infinite}
.live.off{background:#ef4444;animation:none}
@keyframes pulse{70%{box-shadow:0 0 0 8px rgba(34,197,94,0)}100%{box-shadow:0 0 0 0 rgba(34,197,94,0)}}
.gsearch{margin-left:auto;display:flex;align-items:center;gap:10px;height:44px;padding:0 14px;width:min(440px,42vw);border-radius:14px;background:var(--card);border:1px solid var(--line);box-shadow:var(--shadow);color:var(--m);transition:border-color .15s,box-shadow .15s}
.gsearch:focus-within{border-color:var(--acc);box-shadow:0 0 0 4px var(--ring)}
.gsearch input{border:0;background:transparent;padding:0;flex:1;height:100%;box-shadow:none !important;outline:0}
kbd{font-family:var(--mono);font-size:11px;padding:2px 6px;border-radius:6px;border:1px solid var(--line2);color:var(--m)}
.ibtn{width:44px;height:44px;flex-shrink:0;border-radius:14px;display:inline-grid;place-items:center;background:var(--card);border:1px solid var(--line);color:var(--t);position:relative;box-shadow:var(--shadow);cursor:pointer;font:inherit;text-decoration:none}
.ibtn:hover{background:var(--hover)}
.ibtn .nbadge{position:absolute;top:-6px;right:-7px;margin:0;box-shadow:0 0 0 2px var(--bg)}
.content{padding:22px 32px 48px;width:100%;max-width:1520px}
.sub{color:var(--m);margin:-12px 0 22px}
/* ---------- building blocks ---------- */
.card{background:var(--card);border:1px solid var(--glassb);border-radius:var(--r);padding:22px;margin-bottom:18px;box-shadow:var(--shadow);backdrop-filter:blur(20px) saturate(160%);-webkit-backdrop-filter:blur(20px) saturate(160%)}
.grid{display:grid;gap:18px;margin-bottom:18px}.grid>.card,.grid>form.card{margin-bottom:0}
.g4{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}.g2{grid-template-columns:2fr 1fr}.g3{grid-template-columns:repeat(auto-fit,minmax(290px,1fr))}.g11{grid-template-columns:1fr 1fr}
.stat{position:relative;overflow:hidden}
.stat b{display:block;font-size:34px;font-weight:760;letter-spacing:-.03em;font-variant-numeric:tabular-nums;line-height:1.15;background:linear-gradient(135deg,var(--gt1),var(--gt2));-webkit-background-clip:text;background-clip:text;color:transparent}
.stat b.ok,.stat b.warn,.stat b.muted{background:none;-webkit-text-fill-color:currentColor}
.stat b.ok{color:var(--ok)}.stat b.warn{color:var(--warn)}.stat b.muted{color:var(--m)}
.stat span{color:var(--m);font-size:13.5px}
.stat .si{position:absolute;right:18px;top:18px;width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--ring);color:var(--acc)}
.ht{display:flex;align-items:flex-start;gap:14px;margin:0 0 16px}
.ht .ti,.ti{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--ring);color:var(--acc);flex-shrink:0}
.ht h3{margin:0;font-size:17.5px}.ht p{margin:3px 0 0;color:var(--m);font-size:13.5px;line-height:1.5}
.ht .end{margin-left:auto}
input,select,textarea{font:inherit;color:var(--t);padding:10px 13px;border:1px solid var(--line2);border-radius:12px;background:var(--inp);min-width:0;transition:border-color .15s,box-shadow .15s}
input:focus,select:focus,textarea:focus{outline:0;border-color:var(--acc);box-shadow:0 0 0 4px var(--ring)}
input::placeholder,textarea::placeholder{color:var(--m);opacity:.8}
input[readonly]{background:var(--chip);border-color:var(--line)}
input[type=color]{padding:3px;width:56px;height:42px;cursor:pointer}
input[type=checkbox],input[type=radio]{width:18px;height:18px;accent-color:var(--p);flex-shrink:0;padding:0}
input[type=file]{padding:7px}
input[type=file]::file-selector-button{font:inherit;font-weight:600;font-size:13px;border:0;border-radius:9px;padding:7px 12px;margin-right:10px;background:var(--chip);color:var(--t);cursor:pointer}
select{-webkit-appearance:none;appearance:none;padding-right:34px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='%238d99b8' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 12px center}
.btn{font:inherit;font-weight:650;font-size:14.5px;display:inline-flex;align-items:center;justify-content:center;gap:8px;border:0;border-radius:var(--rb);padding:10px 18px;cursor:pointer;color:#fff;text-decoration:none;background:linear-gradient(135deg,var(--bt1),var(--bt2));box-shadow:0 10px 22px -12px var(--glow),inset 0 1px 0 rgba(255,255,255,.2);transition:transform .12s,filter .15s,box-shadow .15s;white-space:nowrap}
.btn:hover{filter:brightness(1.08);transform:translateY(-1px);text-decoration:none}
.btn:active{transform:none;filter:brightness(.97)}
.btn.ghost{background:var(--chip);color:var(--t);box-shadow:inset 0 0 0 1px var(--line)}
.btn.red{background:linear-gradient(135deg,#f43f5e,#dc2626);box-shadow:0 10px 22px -12px rgba(220,38,38,.6)}
.btn.sm{padding:6px 12px;font-size:13px;border-radius:10px}
.btn[disabled]{opacity:.45;cursor:not-allowed;transform:none;filter:none}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
table{border-collapse:separate;border-spacing:0;width:100%;font-size:14px}
th,td{padding:11px 12px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}
th{position:sticky;top:0;z-index:1;background:var(--solid);font-size:11.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--m)}
tbody tr{transition:background .12s}tbody tr:hover{background:var(--hover)}
.scroll{overflow:auto;max-height:65vh;border-radius:14px}
.gr{font-family:var(--mono);font-weight:700;color:var(--acc);font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.mono{font-family:var(--mono);font-size:.93em}
.muted{color:var(--m)}.small{font-size:13px}
.flash{display:flex;align-items:center;gap:10px;padding:12px 16px;border-radius:14px;margin-bottom:16px;background:var(--okbg);color:var(--ok);font-weight:560;border:1px solid var(--line)}
.flash.error{background:var(--badbg);color:var(--bad)}
.notice{background:var(--warnbg);color:var(--warn)}
.flash a{color:inherit;font-weight:700}
.bar{height:8px;background:var(--chip);border-radius:99px;overflow:hidden;margin:5px 0 12px}
.bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--bt1),var(--bt2))}
.form{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.form label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--m);font-weight:560}
.check{display:flex !important;flex-direction:row !important;align-items:center;gap:10px;font-size:14.5px !important;color:var(--t) !important;font-weight:500 !important;cursor:pointer}
.lbl{margin:18px 0 8px;font-size:13px;color:var(--m);font-weight:600}
.entry td{padding:5px}.entry input,.entry select{width:100%;padding:8px}.entry th{font-size:11px}
.badge{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;border-radius:99px;font-size:12px;font-weight:650;background:var(--chip);color:var(--t);white-space:nowrap}
.badge.master{background:linear-gradient(135deg,var(--bt1),var(--bt2));color:#fff}
.badge.admin{background:var(--infobg);color:var(--info)}
.badge.off{background:var(--badbg);color:var(--bad)}
.badge.okb{background:var(--okbg);color:var(--ok)}.badge.warnb{background:var(--warnbg);color:var(--warn)}
.ucard{border:1px solid var(--line);border-radius:18px;padding:16px;margin-bottom:12px;background:var(--chip)}
.swatch{width:32px;height:32px;border-radius:10px;border:2px solid var(--solid);box-shadow:0 0 0 1px var(--line2);cursor:pointer;padding:0}
mark{background:rgba(250,204,21,.45);color:inherit;padding:0 1px;border-radius:3px}
input.err{border-color:var(--bad);background:var(--badbg)}.em{color:var(--bad);font-size:11.5px;white-space:normal;max-width:180px;margin-top:3px}
.fixt input{min-width:110px}details summary{cursor:pointer}
.chip{display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:99px;background:var(--chip);color:var(--t);text-decoration:none;font-size:13.5px;margin:3px;font-weight:560;border:1px solid transparent;cursor:pointer}
.chip:hover{text-decoration:none;border-color:var(--line2)}
.chip.on{background:var(--solid);box-shadow:var(--shadow);border-color:var(--line);color:var(--t)}
[data-theme=dark] .chip.on{background:var(--ring);border-color:var(--line2)}
.ok{color:var(--ok)}.warn{color:var(--warn)}
.sev-info{--sv:var(--info)}.sev-warning{--sv:var(--warn)}.sev-critical{--sv:var(--bad)}
.alert{position:relative;border:1px solid var(--line);border-radius:16px;padding:14px 16px 14px 20px;margin-bottom:10px;background:var(--card);overflow:hidden}
.alert::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--sv);box-shadow:0 0 14px var(--sv)}
.alert.unread{background:var(--solid)}
.alert .tt{font-weight:700}.alert .bd{margin:4px 0;line-height:1.5}
#toasts{position:fixed;right:18px;bottom:18px;z-index:50;display:flex;flex-direction:column;gap:10px;max-width:370px}
.toast{background:var(--solid);color:var(--t);border:1px solid var(--line);border-left:4px solid var(--sv);border-radius:14px;padding:12px 14px;box-shadow:0 22px 44px -14px rgba(0,0,0,.4);cursor:pointer;animation:tin .3s}
@keyframes tin{from{transform:translateY(20px);opacity:0}}
.aihint{background:var(--infobg);color:var(--info);border-radius:8px;padding:5px 8px;font-size:12px;margin-top:4px;white-space:normal;max-width:260px}
.aihint button{font:inherit;font-size:11px;border:0;background:var(--info);color:#fff;border-radius:5px;padding:2px 7px;margin-left:4px;cursor:pointer}
.hbar{display:flex;align-items:flex-end;gap:2px;height:36px}.hbar i{flex:1;background:linear-gradient(var(--gt1),var(--gt2));opacity:.85;min-height:1px;border-radius:3px 3px 0 0}
.kv{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--line)}.kv:last-child{border-bottom:0}
.led{width:10px;height:10px;border-radius:50%;background:#94a3b8;flex-shrink:0;display:inline-block}
.led.on{background:#22c55e;box-shadow:0 0 10px #22c55e}.led.warn{background:#f59e0b;box-shadow:0 0 10px #f59e0b}.led.bad{background:#ef4444;box-shadow:0 0 10px #ef4444}
.sw-btn{width:52px;height:30px;border-radius:99px;border:0;background:var(--line2);position:relative;cursor:pointer;flex-shrink:0;transition:background .2s;padding:0}
.sw-btn i{position:absolute;left:3px;top:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.25);transition:left .2s}
.sw-btn.on{background:linear-gradient(135deg,var(--bt1),var(--bt2));box-shadow:0 0 18px -3px var(--glow)}.sw-btn.on i{left:25px}
.tabs{display:inline-flex;gap:4px;padding:4px;border-radius:14px;background:var(--chip);border:1px solid var(--line)}
.tabs button,.tabs a{font:inherit;font-size:13px;font-weight:600;border:0;background:none;color:var(--m);padding:7px 13px;border-radius:10px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;text-decoration:none}
.tabs .on{background:var(--solid);color:var(--t);box-shadow:var(--shadow)}
.scard{display:block;padding:12px 2px;border-bottom:1px solid var(--line)}
.scard .t{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.scard .gr{font-size:18px}.scard .nm{font-weight:650;font-size:16px}
.scard .d{color:var(--m);font-size:13px;margin-top:3px;line-height:1.5}
.scard .acts{margin-top:8px;display:flex;gap:8px}
.ic{display:inline-block;width:1.5em}.sh,.mtop,.cards,.tabbar,.sheet{display:none}
/* terminal / console view (always dark, like a real terminal) */
.term{background:#070b16;color:#cbd5e1;font-family:var(--mono);font-size:12.5px;line-height:1.7;border-radius:16px;padding:0 0 12px;overflow:auto;max-height:560px;border:1px solid rgba(148,163,184,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.03),0 24px 48px -24px rgba(0,0,0,.7)}
.term .tbar{position:sticky;top:0;display:flex;align-items:center;gap:7px;padding:10px 14px;background:#0b1120;border-bottom:1px solid rgba(148,163,184,.12);color:#64748b;font-size:12px}
.term .tbar i{width:11px;height:11px;border-radius:50%;display:inline-block}.term .tbar span{margin-left:8px}
.term .body{padding:8px 16px 0}
.term .ln{white-space:pre-wrap;word-break:break-word}
.c-t{color:#64748b}.c-u{color:#22d3ee}.c-ip{color:#818cf8}.c-ok{color:#4ade80}.c-add{color:#60a5fa}.c-ed{color:#fbbf24}.c-bad{color:#f87171}.c-dim{color:#94a3b8}.c-pr{color:#a78bfa}.c-w{color:#e2e8f0}
.term .new{animation:tflash 2.5s}@keyframes tflash{from{background:rgba(34,211,238,.16)}}
.cursor{display:inline-block;width:8px;height:15px;background:#22d3ee;vertical-align:-3px;animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
.new{animation:rowflash 3s}@keyframes rowflash{from{background:var(--ring)}}
/* ---------- login ---------- */
.lg{min-height:100vh;display:grid;grid-template-columns:minmax(380px,1fr) 1.18fr;padding:18px;gap:18px}
.lg-left{grid-template-columns:1.18fr minmax(380px,1fr)}.lg-left .lg-art{order:-1}
.lg-side{display:flex;flex-direction:column;padding:22px 28px;min-height:calc(100vh - 36px)}
.lg-brand{display:flex;align-items:center;gap:12px}.lg-brand>div>b{display:block;font-size:17px;letter-spacing:-.01em}.lg-brand>div>span{display:block;font-size:12.5px;color:var(--m)}
.lg-box{width:100%;max-width:400px;margin:auto;padding:34px 0}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:12.5px;font-weight:650;color:var(--m);padding:6px 12px;border-radius:99px;background:var(--card);border:1px solid var(--line);margin-bottom:18px}
.lg h1{font-size:40px;margin:0 0 8px;letter-spacing:-.03em}
.lg-text{margin:0 0 26px;font-size:15.5px;line-height:1.55}
.fld{display:block;margin-bottom:16px}.fld>span{display:block;font-size:13px;font-weight:650;margin-bottom:7px}
.inp{display:flex;align-items:center;gap:10px;height:54px;padding:0 14px;border-radius:16px;background:var(--inp);border:1px solid var(--line2);color:var(--m);transition:border-color .15s,box-shadow .15s,color .15s}
.inp:focus-within{border-color:var(--acc);box-shadow:0 0 0 4px var(--ring);color:var(--acc)}
.inp input{flex:1;border:0;background:transparent;padding:0;height:100%;box-shadow:none !important;font-size:16px;color:var(--t)}
.eye{border:0;background:none;color:var(--m);cursor:pointer;padding:6px;border-radius:8px;display:grid}.eye.on{color:var(--acc)}
.caps{display:none;align-items:center;gap:6px;color:var(--warn);font-size:12.5px;margin:-8px 0 12px}
.lg-row{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:13px;margin:4px 0 22px}
.lg-row .check{font-size:13.5px !important}
.lg-btn{width:100%;height:54px;border-radius:16px;font-size:16px}
.lg-foot{display:flex;justify-content:space-between;align-items:center;gap:10px;color:var(--m);font-size:12.5px}
.lg-foot span{display:flex;align-items:center;gap:6px}
.lg-art{position:relative;border-radius:30px;overflow:hidden;background:linear-gradient(160deg,var(--af1),var(--af2));border:1px solid var(--glassb);box-shadow:var(--shadow);display:flex;flex-direction:column;justify-content:flex-end;padding:42px;min-height:calc(100vh - 36px);background-size:cover;background-position:center}
.lg-art::after{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(var(--gridc) 1px,transparent 1px),linear-gradient(90deg,var(--gridc) 1px,transparent 1px);background-size:38px 38px}
.lg-art.has-pic::after{background:linear-gradient(180deg,rgba(2,6,23,calc(var(--shade,.45) * .2)) 25%,rgba(2,6,23,calc(var(--shade,.45) * 1.6)));background-size:auto;z-index:0}
.lg-illu{position:absolute;left:5%;top:5%;width:90%;height:66%}
.lg-quote{position:relative;z-index:1;max-width:580px}
.lg-quote .q{color:var(--acc);display:block}
.lg-quote p{font-size:31px;line-height:1.25;font-weight:720;letter-spacing:-.02em;margin:10px 0 12px}
.lg-quote .cap{font-weight:600;opacity:.8}
.has-pic .lg-quote{color:#fff}.has-pic .lg-quote .q{color:#fff;opacity:.85}
.feats{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
.feats span{display:inline-flex;align-items:center;gap:6px;padding:8px 13px;border-radius:99px;font-size:13px;font-weight:600;background:var(--card);border:1px solid var(--glassb);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.has-pic .feats span{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.24);color:#fff}
.lg-full{display:block;padding:0}
.lg-full .lg-art{position:fixed;inset:0;border-radius:0;min-height:100vh;border:0}
.lg-full .lg-side{position:relative;z-index:2;max-width:470px;margin:5vh 6vw 5vh auto;min-height:auto;background:var(--card);backdrop-filter:blur(26px) saturate(160%);-webkit-backdrop-filter:blur(26px) saturate(160%);border-radius:30px;border:1px solid var(--glassb);box-shadow:0 30px 60px -20px rgba(0,0,0,.45)}
.lg-full .lg-box{padding:28px 0}
.lg-simple{grid-template-columns:1fr}.lg-simple .lg-art{display:none}
.lg-simple .lg-side{max-width:480px;width:100%;margin:auto;min-height:auto;background:var(--card);border-radius:30px;border:1px solid var(--glassb);box-shadow:var(--shadow);backdrop-filter:blur(24px);-webkit-backdrop-filter:blur(24px)}
.lg-illu .ln{stroke:var(--al);stroke-width:2.6}.lg-illu .ln2{stroke:var(--acc);stroke-width:2.8}
.lg-illu .f1{fill:var(--solid)}.lg-illu .f2{fill:var(--af2)}.lg-illu .f3{fill:var(--af3)}
.lg-illu .win{fill:var(--win);fill-opacity:.6}.lg-illu .hatch{fill:url(#hatch)}.lg-illu .hl{stroke:var(--al);stroke-width:1.4;opacity:.45}
.lg-illu .flag{fill:var(--p);stroke:var(--al);stroke-width:2.6}.lg-illu .tree{fill:var(--okbg)}
.lg-illu .orbit{stroke:var(--acc);stroke-width:1.5;stroke-dasharray:3 10;opacity:.65}
.lg-illu .dotp{fill:var(--acc)}.lg-illu .dotc{fill:#22d3ee}
.lg-illu .glass{fill:var(--solid);stroke:var(--line2);stroke-width:1.2}
.lg-illu .bar1{fill:var(--line2)}.lg-illu .bar2{fill:var(--line)}
.lg-illu .okt{fill:var(--okbg)}.lg-illu .okp{stroke:var(--ok);stroke-width:3}
.lg-illu .tx1{font:700 15px var(--mono);fill:var(--t)}.lg-illu .tx2{font:500 12px var(--font);fill:var(--m)}
.fl1{animation:floaty 6s ease-in-out infinite}.fl2{animation:floaty 7s ease-in-out -2.5s infinite}.fl3{animation:floaty 8s ease-in-out -4s infinite}
@keyframes floaty{50%{transform:translateY(-10px)}}
/* settings helpers */
.secnav{position:sticky;top:73px;z-index:5;display:flex;gap:6px;overflow-x:auto;padding:8px;margin:0 0 18px;border-radius:16px;background:var(--topbg);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border:1px solid var(--line);scrollbar-width:none}
.secnav a{flex-shrink:0;padding:7px 12px;border-radius:10px;font-size:13px;font-weight:600;color:var(--m);text-decoration:none;display:inline-flex;align-items:center;gap:6px}
.secnav a:hover{background:var(--hover);color:var(--t)}
.choices{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.choice{position:relative;display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:16px;border:1px solid var(--line2);background:var(--inp);cursor:pointer;font-size:13.5px;font-weight:600;transition:border-color .15s,box-shadow .15s}
.choice input{position:absolute;opacity:0;pointer-events:none}
.choice:has(input:checked){border-color:var(--acc);box-shadow:0 0 0 4px var(--ring)}
.choice small{font-weight:450;color:var(--m);font-size:12.5px}
.lp{height:58px;border-radius:10px;display:flex;gap:5px;padding:5px;background:var(--chip)}
.lp i{border-radius:6px;background:var(--line2)}.lp i.pic{background:linear-gradient(135deg,var(--p),var(--p3));opacity:.75}
.thp{height:58px;border-radius:10px;display:flex;align-items:flex-end;gap:5px;padding:7px;border:1px solid var(--line)}
.thp i{height:60%;flex:1;border-radius:5px}
.pic-prev{width:190px;height:120px;border-radius:16px;object-fit:cover;border:1px solid var(--line2);flex-shrink:0;background:linear-gradient(160deg,var(--af1),var(--af2));display:grid;place-items:center;color:var(--m);font-size:12.5px;text-align:center}
.opt{display:flex;gap:12px;align-items:flex-start;padding:14px;border-radius:16px;border:1px solid var(--line2);margin-bottom:10px;cursor:pointer;background:var(--inp)}
.opt:has(input:checked){border-color:var(--acc);box-shadow:0 0 0 4px var(--ring)}
.opt p{margin:4px 0 0;color:var(--m);font-size:13.5px}
.opt input{margin-top:2px}
.svc{display:flex;flex-direction:column;gap:10px}
.svc h3{margin:6px 0 0}.svc p{margin:0;color:var(--m);font-size:13.5px;line-height:1.5}
.svc .state{display:flex;align-items:center;gap:8px;font-weight:650;font-size:14px}
.svc .foot{margin-top:auto;display:flex;gap:8px;flex-wrap:wrap}
.orb{width:64px;height:64px;border-radius:20px;display:grid;place-items:center;color:#fff;background:linear-gradient(135deg,var(--bt1),var(--bt2));box-shadow:0 0 0 6px var(--ring),0 16px 36px -12px var(--glow);flex-shrink:0}
.orb.part{background:linear-gradient(135deg,#f59e0b,#ea580c);box-shadow:0 0 0 6px rgba(245,158,11,.15),0 16px 36px -12px rgba(245,158,11,.6)}
.qsearch{display:flex;align-items:center;gap:12px;padding:10px 10px 10px 20px;color:var(--m)}
.qsearch input{flex:1;border:0;background:transparent;font-size:17px;box-shadow:none !important;padding:10px 0}
.hero{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:8px}
.hero h1{margin-bottom:6px}.hero .sub{margin:0 0 18px}
/* ---------- phone ---------- */
@media(max-width:860px){
 body{font-size:16px}input,select,textarea{font-size:16px}
 .app{display:block}.side,.top{display:none}
 .mtop{display:flex;align-items:center;gap:8px;position:sticky;top:0;z-index:20;padding:10px 14px;padding-top:calc(10px + env(safe-area-inset-top));background:var(--topbg);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);border-bottom:1px solid var(--line)}
 .mtop .brand{flex:1;min-width:0;padding:0;gap:10px}.mtop .brand b{font-size:15.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.mtop .brand span{display:none}
 .mtop .logo,.mtop .brandmark{width:34px;height:34px;border-radius:11px;font-size:11px}
 .mtop .ibtn{width:40px;height:40px;border-radius:12px;box-shadow:none}
 .content{padding:14px 12px 110px}
 h1{font-size:25px;margin:4px 0 14px}.hero{margin-bottom:0}
 .card{padding:16px;border-radius:18px;margin-bottom:12px}
 .grid{gap:10px;margin-bottom:12px}.g4{grid-template-columns:1fr 1fr}.g2,.g3,.g11{grid-template-columns:1fr}
 .stat b{font-size:26px}.stat .si{display:none}
 .tabbar{display:flex;position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:30;padding:6px;gap:4px;border-radius:22px;background:var(--bar);backdrop-filter:blur(20px) saturate(180%);-webkit-backdrop-filter:blur(20px) saturate(180%);border:1px solid var(--line);box-shadow:0 18px 40px -12px rgba(0,0,0,.35)}
 .tabbar a,.tabbar button{flex:1;display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 2px 6px;border-radius:16px;color:var(--m);text-decoration:none;background:none;border:0;font:inherit;font-size:11px;font-weight:600;cursor:pointer;position:relative}
 .tabbar .on{color:var(--acc);background:var(--ring)}
 .tabbar .nbadge{position:absolute;top:2px;right:calc(50% - 22px);margin:0}
 .sheet{position:fixed;inset:0;z-index:40;background:rgba(2,6,23,.45);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px)}
 .sheet.open{display:flex;align-items:flex-end}
 .sheet-body{width:100%;background:var(--solid);border-radius:26px 26px 0 0;padding:18px 16px calc(22px + env(safe-area-inset-bottom));max-height:86vh;overflow:auto;animation:up .25s}
 @keyframes up{from{transform:translateY(40px);opacity:0}}
 .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
 .tiles a{display:flex;flex-direction:column;align-items:center;gap:7px;padding:15px 6px;border-radius:16px;background:var(--chip);color:var(--t);font-size:12.5px;font-weight:600;text-align:center;text-decoration:none}
 .tiles a.on{background:var(--ring);color:var(--acc)}
 .row>input[name=q],.row>b{flex:1 1 100% !important}.row>select{flex:1 1 40%}
 .row .btn{flex:1;text-align:center}
 .wide{display:none}.cards{display:block}
 .scroll{max-height:none}
 table.entry thead{display:none}
 table.entry,table.entry tbody{display:block;width:100%}
 table.entry tr{display:grid;grid-template-columns:1fr 1fr;gap:10px;border:1px solid var(--line);border-radius:16px;padding:12px;margin-bottom:12px;background:var(--chip)}
 table.entry td{display:block;border:0;padding:0;white-space:normal}
 table.entry td::before{content:attr(data-label);display:block;font-size:12px;color:var(--m);margin-bottom:3px}
 table.entry td.x{grid-column:span 2;text-align:right}table.entry td.x::before{display:none}
 table.entry input{width:100% !important;padding:10px}
 .hide-m{display:none}
 #toasts{left:12px;right:12px;bottom:96px;max-width:none}
 .secnav{top:62px}
 .lg,.lg-left{grid-template-columns:1fr;padding:0;gap:0}
 .lg-art{order:-1;min-height:36vh;border-radius:0 0 30px 30px;padding:24px 22px;border:0}
 .lg-left .lg-art{order:-1}
 .lg-quote p{font-size:21px}.feats{display:none}.lg-illu{left:6%;top:4%;width:88%;height:72%}
 .lg-art:not(.has-pic) .lg-quote{display:none}
 .lg-side{min-height:auto;padding:18px 20px 26px}
 .lg-box{padding:18px 0}
 .lg h1{font-size:30px}
 .lg-full .lg-side{margin:30vh 12px 20px;padding:20px}
 .lg-full .lg-art .lg-quote{display:none}
 .lg-simple .lg-side{margin:6vh 12px}
}
@media print{.side,.top,.mtop,.tabbar,#toasts{display:none !important}}
/* ================= options for everyone (both styles) ================= */
html[data-shape=sharp]{--r:10px;--rb:8px;--rn:8px}
html[data-shape=round]{--r:30px;--rb:22px;--rn:22px}
html[data-style=md3][data-shape=sharp]{--r:8px;--rb:8px;--rn:8px}
html[data-style=md3][data-shape=medium]{--r:16px;--rb:20px;--rn:28px}
html[data-style=md3][data-shape=round]{--r:28px;--rb:20px;--rn:28px}
html[data-font=roboto],html[data-font=auto][data-style=md3]{--font:"Roboto Flex",Roboto,"Segoe UI",-apple-system,BlinkMacSystemFont,Arial,sans-serif}
html[data-text=small] body{zoom:.92}html[data-text=large] body{zoom:1.1}html[data-text=xl] body{zoom:1.22}
html[data-motion=off] *,html[data-motion=off] *::before,html[data-motion=off] *::after{animation:none !important;transition:none !important}
html[data-density=compact] th,html[data-density=compact] td{padding:7px 10px}
html[data-density=compact] .card{padding:16px;margin-bottom:12px}
html[data-density=compact] .grid{gap:12px;margin-bottom:12px}
html[data-density=compact] .form{gap:12px}
html[data-density=compact] input,html[data-density=compact] select,html[data-density=compact] textarea{padding:7px 11px}
html[data-density=compact] .content{padding:14px 24px 40px}
html[data-density=compact] a.nav{padding:7px 12px}
html[data-density=compact] h1{font-size:27px;margin-bottom:12px}
.side-head{display:flex;align-items:center;gap:4px}
.menu-btn{width:40px;height:40px;border:0;background:transparent;box-shadow:none;border-radius:50%;flex-shrink:0}
.side-head .brand{flex:1;min-width:0}
/* navigation rail: icons only */
html:root:root[data-nav=rail] .side{width:96px;padding:12px 8px}
html:root:root[data-nav=rail] .side-head{flex-direction:column;gap:10px;margin-bottom:8px}
html:root:root[data-nav=rail] .brand{padding:0;justify-content:center;flex:none}
html:root:root[data-nav=rail] .brand>div,html:root:root[data-nav=rail] .nav-group,html:root:root[data-nav=rail] .me .nm,html:root:root[data-nav=rail] .tl{display:none !important}
html:root:root[data-nav=rail] a.nav{flex-direction:column;gap:4px;padding:4px 0 8px;height:auto;font-size:11.5px;font-weight:550;text-align:center;line-height:1.2;background:none !important;box-shadow:none !important;border-radius:0}
html:root:root[data-nav=rail] a.nav::before{display:none !important}
html:root:root[data-nav=rail] a.nav .i{width:56px;height:32px;padding:4px 16px;border-radius:16px;transition:background .15s}
html:root:root[data-nav=rail] a.nav:hover .i{background:var(--hover)}
html:root:root[data-nav=rail] a.nav.on .i{background:var(--rail-on);color:var(--rail-on-t)}
html:root:root[data-nav=rail] a.nav .nbadge{position:absolute;top:0;left:calc(50% + 6px);margin:0}
html:root:root[data-nav=rail] .me{justify-content:center;padding:8px}
html:root:root[data-nav=rail] .side-tools{flex-direction:column}
.fab,#snacks:empty{display:none}
.rip{position:absolute;border-radius:50%;background:currentColor;opacity:.18;transform:scale(0);animation:rip .55s ease-out forwards;pointer-events:none}
@keyframes rip{to{transform:scale(1);opacity:0}}
/* ================= Material Design 3 ================= */
html[data-style=md3] body::before,html[data-style=md3] body::after{display:none}
html[data-style=md3] h1{font-weight:400;letter-spacing:0;font-size:32px;line-height:40px}
html[data-style=md3] h3,html[data-style=md3] .ht h3{font-weight:400;font-size:22px;line-height:28px;letter-spacing:0}
html[data-style=md3] .sub{color:var(--m)}
html[data-style=md3] .card{background:var(--card);border:0;box-shadow:var(--e1);backdrop-filter:none;-webkit-backdrop-filter:none}
html[data-style=md3] .ucard{background:var(--md-sc);border:0}
html[data-style=md3] .side{width:288px;background:var(--md-sc-low);border-right:0;backdrop-filter:none;-webkit-backdrop-filter:none;padding:12px}
html[data-style=md3] .nav-group{text-transform:none;letter-spacing:.1px;font-size:14px;font-weight:500;opacity:1;padding:18px 16px 8px;color:var(--m)}
html[data-style=md3] a.nav{height:56px;padding:0 16px;color:var(--m);font-weight:500;font-size:14px;letter-spacing:.1px;overflow:hidden}
html[data-style=md3] a.nav:hover{background:var(--hover);color:var(--t)}
html[data-style=md3] a.nav.on{background:var(--md-secondary-container);color:var(--md-on-secondary-container);box-shadow:none;font-weight:700}
html[data-style=md3] a.nav.on .i{color:inherit}
html[data-style=md3] a.nav.on::before{display:none}
html[data-style=md3] .nbadge{background:var(--md-error);color:var(--md-on-error);box-shadow:none}
html[data-style=md3][data-density=compact] a.nav{height:44px}
html[data-style=md3] .me{background:transparent;border:0;border-radius:var(--rn)}
html[data-style=md3] .me:hover{background:var(--hover)}
html[data-style=md3] .tbtn{background:transparent;border:1px solid var(--md-outline-variant);border-radius:20px;font-weight:500}
html[data-style=md3] .tbtn:hover{background:var(--hover)}
html[data-style=md3] .brandmark{background:var(--md-primary);color:var(--md-on-primary);box-shadow:none;border-radius:14px;font-family:var(--font)}
html[data-style=md3] .top{background:var(--md-surface);border-bottom:0;backdrop-filter:none;-webkit-backdrop-filter:none;padding:12px 32px}
html[data-style=md3] .gsearch{height:56px;border-radius:28px;background:var(--md-sc-high);border:0;box-shadow:none;padding:0 20px;color:var(--m)}
html[data-style=md3] .gsearch:focus-within{background:var(--md-sc-highest);box-shadow:none}
html[data-style=md3] .ibtn{border:0;background:transparent;box-shadow:none;border-radius:50%;width:48px;height:48px}
html[data-style=md3] .ibtn:hover{background:var(--hover)}
html[data-style=md3] input,html[data-style=md3] select,html[data-style=md3] textarea{border-radius:4px;background:transparent;border:1px solid var(--md-outline);padding:12px 14px}
html[data-style=md3] input:focus,html[data-style=md3] select:focus,html[data-style=md3] textarea:focus{border-color:var(--md-primary);box-shadow:inset 0 0 0 1px var(--md-primary)}
html[data-style=md3] input[readonly]{background:var(--md-sc);border-color:var(--md-outline-variant)}
html[data-style=md3] .gsearch input,html[data-style=md3] .inp input,html[data-style=md3] .qsearch input{border:0;background:transparent;box-shadow:none !important;padding:0}
html[data-style=md3] input[type=checkbox],html[data-style=md3] input[type=radio]{accent-color:var(--md-primary)}
html[data-style=md3] .btn{height:40px;padding:0 24px;border-radius:var(--rb);background:var(--md-primary);color:var(--md-on-primary);box-shadow:none;font-weight:500;font-size:14px;letter-spacing:.1px;position:relative;overflow:hidden}
html[data-style=md3] .btn:hover{filter:none;transform:none;box-shadow:var(--e1);background-image:linear-gradient(var(--st-onp),var(--st-onp))}
html[data-style=md3] .btn.ghost{background:var(--md-secondary-container);color:var(--md-on-secondary-container);box-shadow:none}
html[data-style=md3] .btn.ghost:hover{background-image:linear-gradient(var(--st-on),var(--st-on))}
html[data-style=md3] .btn.red{background:var(--md-error);color:var(--md-on-error);box-shadow:none}
html[data-style=md3] .btn.sm{height:32px;padding:0 16px;font-size:13px}
html[data-style=md3] .btn[disabled]{background:var(--dis-bg);color:var(--dis-t);opacity:1}
html[data-style=md3] th{text-transform:none;letter-spacing:.1px;font-size:14px;font-weight:500;color:var(--m);background:var(--card)}
html[data-style=md3] .stat b{background:none;-webkit-text-fill-color:currentColor;color:var(--md-primary);font-weight:400;font-size:36px;line-height:44px}
html[data-style=md3] .stat b.ok{color:var(--ok)}html[data-style=md3] .stat b.warn{color:var(--warn)}html[data-style=md3] .stat b.muted{color:var(--m)}
html[data-style=md3] .stat .si,html[data-style=md3] .ti,html[data-style=md3] .ht .ti{background:var(--md-secondary-container);color:var(--md-on-secondary-container);border-radius:12px}
html[data-style=md3] .chip{height:32px;padding:0 16px;border-radius:8px;border:1px solid var(--md-outline-variant);background:transparent;color:var(--m);font-weight:500;font-size:14px;position:relative;overflow:hidden}
html[data-style=md3] .chip:hover{background:var(--hover);border-color:var(--md-outline-variant)}
html[data-style=md3] .chip.on{background:var(--md-secondary-container);color:var(--md-on-secondary-container);border-color:transparent;box-shadow:none;padding-left:8px}
html[data-style=md3] .chip.on::before,html[data-style=md3] .tabs .on::before{content:"";width:18px;height:18px;flex-shrink:0;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z'/%3E%3C/svg%3E") center/contain no-repeat}
html[data-style=md3] .tabs{padding:0;gap:0;border-radius:20px;border:1px solid var(--md-outline);background:transparent;overflow:hidden}
html[data-style=md3] .tabs button,html[data-style=md3] .tabs a{border-radius:0;height:40px;padding:0 16px;color:var(--t);font-weight:500;border-right:1px solid var(--md-outline);position:relative;overflow:hidden}
html[data-style=md3] .tabs>:last-child{border-right:0}
html[data-style=md3] .tabs .on{background:var(--md-secondary-container);color:var(--md-on-secondary-container);box-shadow:none}
html[data-style=md3] .tabs .on .i{display:none}
html[data-style=md3] .badge{border-radius:8px;font-weight:500;background:var(--md-sc-highest);color:var(--m)}
html[data-style=md3] .badge.master{background:var(--md-primary);color:var(--md-on-primary)}
html[data-style=md3] .badge.admin{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
html[data-style=md3] .badge.off{background:var(--md-error-container);color:var(--md-on-error-container)}
html[data-style=md3] .flash{border-radius:12px;border:0;font-weight:500}
html[data-style=md3] .flash.error{background:var(--md-error-container);color:var(--md-on-error-container)}
html[data-style=md3] .notice{background:var(--md-tertiary-container);color:var(--md-on-tertiary-container)}
html[data-style=md3] .alert{border:1px solid var(--md-outline-variant);background:var(--md-sc-lowest);border-radius:12px}
html[data-style=md3] .alert.unread{background:var(--md-sc)}
html[data-style=md3] .alert::before{box-shadow:none}
html[data-style=md3] .toast{background:var(--md-inverse-surface);color:var(--md-inverse-on-surface);border:0;border-radius:4px;box-shadow:var(--e3)}
html[data-style=md3] .toast div{color:var(--md-inverse-on-surface) !important;opacity:.8}
html[data-style=md3] .sw-btn{width:52px;height:32px;border-radius:16px;background:var(--md-sc-highest);border:2px solid var(--md-outline);box-shadow:none}
html[data-style=md3] .sw-btn i{left:6px;top:6px;width:16px;height:16px;background:var(--md-outline);box-shadow:none;transition:all .2s}
html[data-style=md3] .sw-btn.on{background:var(--md-primary);border-color:var(--md-primary);box-shadow:none}
html[data-style=md3] .sw-btn.on i{left:22px;top:2px;width:24px;height:24px;background:var(--md-on-primary)}
html[data-style=md3] .led.on{box-shadow:none}html[data-style=md3] .led.warn{box-shadow:none}html[data-style=md3] .led.bad{box-shadow:none}
html[data-style=md3] .orb{background:var(--md-primary-container);color:var(--md-on-primary-container);box-shadow:none;border-radius:28px}
html[data-style=md3] .orb.part{background:var(--md-tertiary-container);color:var(--md-on-tertiary-container);box-shadow:none}
html[data-style=md3] .secnav{top:80px;background:var(--md-surface);border:0;border-radius:0;backdrop-filter:none;-webkit-backdrop-filter:none;padding:4px 0;border-bottom:1px solid var(--md-outline-variant)}
html[data-style=md3] .secnav a{border-radius:var(--rb);font-weight:500}
html[data-style=md3] .choice,html[data-style=md3] .opt{background:transparent;border:1px solid var(--md-outline-variant);border-radius:12px}
html[data-style=md3] .choice:has(input:checked),html[data-style=md3] .opt:has(input:checked){border-color:var(--md-primary);box-shadow:inset 0 0 0 1px var(--md-primary);background:var(--md-sc)}
html[data-style=md3] .bar{background:var(--md-sc-highest)}
html[data-style=md3] .hbar i{background:var(--md-primary)}
html[data-style=md3] .qsearch{border-radius:28px;padding:6px 6px 6px 22px}
html[data-style=md3] .eyebrow{background:var(--md-sc);border:0;border-radius:8px}
html[data-style=md3] .lg h1{font-weight:400;font-size:40px;letter-spacing:0}
html[data-style=md3] .inp{border-radius:4px;border:1px solid var(--md-outline);background:transparent;height:56px}
html[data-style=md3] .inp:focus-within{border-color:var(--md-primary);box-shadow:inset 0 0 0 1px var(--md-primary)}
html[data-style=md3] .lg-btn{height:48px;border-radius:24px}
html[data-style=md3] .lg-art{border:0;box-shadow:none;border-radius:28px}
html[data-style=md3] .lg-full .lg-side,html[data-style=md3] .lg-simple .lg-side{background:var(--md-sc-low);border:0;box-shadow:var(--e3);backdrop-filter:none;border-radius:28px}
html[data-style=md3] .feats span{background:var(--md-sc-lowest);border:0;border-radius:8px}
html[data-style=md3] .lg-illu .glass{fill:var(--md-sc-lowest);stroke:var(--md-outline-variant)}
html[data-style=md3] .fab{display:inline-flex;position:fixed;right:28px;bottom:28px;z-index:25;height:56px;padding:0 20px 0 16px;gap:12px;align-items:center;border-radius:16px;background:var(--md-primary-container);color:var(--md-on-primary-container);font:500 14px var(--font);letter-spacing:.1px;text-decoration:none;box-shadow:var(--e3);overflow:hidden}
html[data-style=md3] .fab:hover{box-shadow:var(--e3),0 0 0 100px var(--st-on) inset}
html[data-style=md3] #toasts{bottom:100px;right:28px}
html[data-style=md3] a.nav,html[data-style=md3] .chip,html[data-style=md3] .tbtn,html[data-style=md3] .secnav a,html[data-style=md3] .tiles a,html[data-style=md3] .tabbar a,html[data-style=md3] .tabbar button{position:relative;overflow:hidden}
#snacks{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:70;display:flex;flex-direction:column;gap:8px;width:min(600px,calc(100% - 24px));pointer-events:none}
#snacks .flash{pointer-events:auto;margin:0;background:var(--md-inverse-surface);color:var(--md-inverse-on-surface);border:0;border-radius:4px;box-shadow:var(--e3);padding:4px 6px 4px 16px;min-height:48px;font-weight:400;animation:tin .25s}
#snacks .flash a{color:var(--md-inverse-primary)}
#snacks .flash.error .i{color:#f2b8b5}
.snack-x{margin-left:auto;font:500 14px var(--font);color:var(--md-inverse-primary);background:none;border:0;padding:10px 12px;border-radius:20px;cursor:pointer;flex-shrink:0}
.snack-x:hover{background:rgba(255,255,255,.08)}
#snacks .bye{opacity:0;transition:opacity .3s}

/* ================= colour tools, picture editor, chart, suggestions, dialogs ================= */
.lp{overflow:hidden}
.colorbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.cpick{position:relative;width:46px;height:46px;border-radius:50%;cursor:pointer;flex-shrink:0;box-shadow:0 0 0 1px var(--line2),0 0 0 4px var(--solid),0 0 0 5px var(--line2)}
.cpick input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer;padding:0;border:0}
.cpick span{position:absolute;inset:0;border-radius:50%;pointer-events:none}
#hex{width:118px;text-transform:lowercase;letter-spacing:.04em}
.swatches{display:grid;grid-template-columns:repeat(auto-fill,minmax(34px,1fr));gap:10px;margin-top:14px;max-width:560px}
.swatches .swatch{width:100%;height:auto;aspect-ratio:1;border-radius:50%;border:0;box-shadow:inset 0 0 0 1px rgba(255,255,255,.18),0 1px 2px rgba(0,0,0,.2);position:relative;transition:transform .12s}
.swatches .swatch:hover{transform:scale(1.12)}
.swatches .swatch.on{box-shadow:0 0 0 2px var(--solid),0 0 0 4px var(--acc)}
.swatches .swatch.on::after{content:"";position:absolute;inset:28%;background:#fff;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z'/%3E%3C/svg%3E") center/contain no-repeat}
.picgrid{display:grid;grid-template-columns:minmax(260px,1.1fr) 1fr;gap:20px;align-items:start}
.pic-drop{position:relative;height:230px;border-radius:var(--r);overflow:hidden;border:2px dashed var(--line2);background:linear-gradient(160deg,var(--af1),var(--af2));transition:border-color .15s}
.pic-drop.over{border-color:var(--acc);border-style:solid}
.pic-drop.has{border-style:solid;border-color:var(--line)}
.pic-drop input{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%;height:100%;z-index:3}
.pic-drop .shade{position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(2,6,23,calc(var(--shade,.45) * .2)) 25%,rgba(2,6,23,calc(var(--shade,.45) * 1.6)));display:none}
.pic-drop.has .shade{display:block}
.pic-hint{position:absolute;inset:0;z-index:2;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center;padding:16px;color:var(--m);font-size:13px}
.pic-hint b{color:var(--t);font-size:14.5px}
.pic-drop.has .pic-hint{justify-content:flex-end;color:rgba(255,255,255,.85)}.pic-drop.has .pic-hint b{color:#fff}.pic-drop.has .pic-hint .i{display:none}
.lg-pic{position:absolute;inset:0;overflow:hidden;background-size:cover;background-position:var(--pos,center)}
.lg-pic::before{content:"";position:absolute;inset:0;background-image:inherit;background-size:cover;background-position:inherit}
.lg-pic::after{content:"";position:absolute;inset:0;pointer-events:none}
.fx-bw::before{filter:grayscale(1) contrast(1.08)}
.fx-blur::before{filter:blur(9px) saturate(1.15);transform:scale(1.1)}
.fx-vivid::before{filter:saturate(1.5) contrast(1.1)}
.fx-soft::before{filter:brightness(1.12) saturate(.7) contrast(.9)}
.fx-soft::after{background:rgba(255,255,255,.18)}
.fx-school::before{filter:grayscale(1) contrast(1.15)}
.fx-school::after{background:linear-gradient(135deg,var(--p),var(--p3));mix-blend-mode:color;opacity:.95}
.fxgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.fxc{display:flex;flex-direction:column;gap:6px;font-size:12.5px;font-weight:600;cursor:pointer;text-align:center;color:var(--t)}
.fxc input{position:absolute;opacity:0;pointer-events:none}
.fxs{position:relative;display:block;height:62px;border-radius:12px;background-color:var(--chip);background-image:linear-gradient(135deg,#7dd3fc,#a78bfa 50%,#fcd34d);box-shadow:inset 0 0 0 1px var(--line)}
.fxc:has(input:checked) .fxs{box-shadow:0 0 0 2px var(--solid),0 0 0 4px var(--acc)}
.art-mini{position:relative;display:block;height:96px;border-radius:10px;overflow:hidden;background:linear-gradient(160deg,var(--af1),var(--af2))}
.art-mini .lg-illu{position:absolute;left:0;top:0;width:100%;height:100%}
.art-mini .fl1,.art-mini .fl2,.art-mini .fl3{animation:none}
.lg-illu.full{left:0;top:0;width:100%;height:100%}
.lg-illu .apple{fill:var(--badbg);stroke:var(--al);stroke-width:2.6}
.lg-illu .ws-a{stop-color:var(--p)}.lg-illu .ws-b{stop-color:var(--p3)}
.lg-illu .wb1{fill:var(--p);opacity:.55}.lg-illu .wb2{fill:#22d3ee;opacity:.32}.lg-illu .wb3{fill:var(--p3);opacity:.5}
.lg-illu .wv1{fill:url(#wl1);opacity:.28}.lg-illu .wv2{fill:var(--solid);opacity:.4}
.lg-illu .ring{stroke:var(--acc);stroke-width:1.5;stroke-dasharray:4 9;opacity:.5}.lg-illu .ring.r2{opacity:.3}
.lg-art.art-waves{background:linear-gradient(160deg,var(--af1),var(--af2))}
.chart{display:flex;align-items:stretch;gap:3px;height:200px;padding-top:26px}
.cb{position:relative;flex:1;display:flex;flex-direction:column;min-width:0;text-decoration:none}
.cb b{flex:1;display:flex;align-items:flex-end;min-height:0}
.cb i{display:block;width:100%;background:linear-gradient(var(--gt1),var(--gt2));border-radius:6px 6px 2px 2px;opacity:.8;transition:opacity .15s,transform .15s;transform-origin:bottom}
.cb:hover i{opacity:1}
.cb span{display:block;height:18px;margin-top:5px;font-size:10.5px;color:var(--m);text-align:center;white-space:nowrap;overflow:visible}
.cb:hover::after{content:attr(data-tip);position:absolute;bottom:calc(100% - 22px);left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--t);color:var(--bg);font-size:12px;font-weight:600;padding:4px 9px;border-radius:8px;z-index:3;pointer-events:none}
.gsearch{position:relative}
.sugg{display:none;position:absolute;top:calc(100% + 8px);left:0;right:0;z-index:40;background:var(--solid);border:1px solid var(--line);border-radius:18px;box-shadow:0 24px 48px -16px rgba(0,0,0,.35);padding:6px;max-height:70vh;overflow:auto;color:var(--t)}
.sugg.open{display:block}
.sg-h{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:600;color:var(--m);padding:8px 12px 6px}
.sg{display:flex;align-items:center;gap:14px;padding:9px 12px;border-radius:12px;color:var(--t);text-decoration:none}
.sg:hover,.sg.act{background:var(--hover)}
.sg .gr{min-width:58px;font-size:15px}
.sg-n{display:flex;flex-direction:column;min-width:0}.sg-n b{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sg-n small{color:var(--m);font-size:12.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sg-all{color:var(--acc);font-weight:600;border-top:1px solid var(--line);border-radius:0 0 12px 12px;margin-top:4px}
.dlg{position:fixed;inset:0;z-index:80;background:rgba(2,6,23,.5);display:none;align-items:center;justify-content:center;padding:16px;backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px)}
.dlg.open{display:flex}
.wipe-bar{display:flex;align-items:center;gap:14px 18px;flex-wrap:wrap;border:1.5px solid rgba(220,38,38,.6) !important;background:linear-gradient(135deg,rgba(220,38,38,.12),rgba(220,38,38,.03)),var(--card) !important}
.wipe-bar .ti,.card.danger .ti,.dlg .ti.red{background:rgba(220,38,38,.13) !important;color:#dc2626 !important}
.wipe-bar .wb-txt{flex:1;min-width:230px;line-height:1.45}
.wipe-bar .wb-time{display:flex;flex-direction:column;align-items:center;min-width:92px}
.wipe-bar .wb-time b{font:700 28px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:#dc2626;letter-spacing:1px}
.wipe-bar .wb-time small{opacity:.7;font-size:11.5px;margin-top:4px}
.wipe-bar form{margin:0}
.wipe-bar .wb-meter{flex-basis:100%;height:4px;border-radius:4px;background:rgba(220,38,38,.15);overflow:hidden}
.wipe-bar .wb-meter i{display:block;height:100%;width:100%;background:#dc2626;transition:width 1s linear}
.card.danger{border:1.5px solid rgba(220,38,38,.5) !important}
.card.danger details summary{cursor:pointer;padding:6px 0}
.card.danger .btn.red[disabled]{opacity:.45;cursor:not-allowed}
.flash.wipe-note{background:rgba(220,38,38,.1);color:#b91c1c;align-items:flex-start;line-height:1.45}
html[data-theme=dark] .flash.wipe-note{color:#fca5a5}
.dlg-body{background:var(--solid);color:var(--t);border-radius:var(--r);padding:24px;width:min(500px,100%);max-height:90vh;overflow:auto;box-shadow:0 30px 60px -20px rgba(0,0,0,.5);animation:tin .2s}
.dlg kbd{margin-left:3px}
@media(max-width:860px){.picgrid{grid-template-columns:1fr}.chart{height:160px;gap:2px}.cb span{font-size:9px}}
html[data-style=md3] input[type=color]{padding:3px}
html[data-style=md3] .sugg{background:var(--md-sc-high);border:0;border-radius:24px;box-shadow:var(--e2)}
html[data-style=md3] .sg{border-radius:16px}
html[data-style=md3] .cb i{background:var(--md-primary);border-radius:8px 8px 2px 2px}
html[data-style=md3] .cb:hover::after{background:var(--md-inverse-surface);color:var(--md-inverse-on-surface);border-radius:4px}
html[data-style=md3] .dlg-body{background:var(--md-sc-high);border-radius:28px;box-shadow:var(--e3)}
html[data-style=md3] .pic-drop{border-color:var(--md-outline);border-radius:16px}
html[data-style=md3] .fxs{border-radius:12px}
html[data-style=md3] .swatches .swatch.on{box-shadow:0 0 0 2px var(--md-surface),0 0 0 4px var(--md-primary)}



/* ================= dashboard widgets ================= */
:root{--d1:var(--acc);--d2:#14b8a6;--d3:#f59e0b;--d4:#ec4899;--d5:#8b5cf6;--d6:#94a3b8}
.dash{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));grid-auto-flow:row dense;gap:18px;align-items:stretch}
.dash>.w{min-width:0}.dash>.w[hidden]{display:none}
.dash>.w>.card,.dash>.w>form.card{margin:0;height:100%}
.w-full{grid-column:span 6}.w-half{grid-column:span 3}.w-third{grid-column:span 2}.w-2third{grid-column:span 4}
@media(max-width:1180px){.w-third{grid-column:span 3}.w-2third{grid-column:span 6}}
@media(max-width:860px){.dash{gap:12px}.w-half,.w-third,.w-2third{grid-column:span 6}}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px}
@media(max-width:1500px){.kpis{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:600px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.kpi b{font-size:24px}}
.kpi{position:relative;margin:0;display:flex;flex-direction:column;gap:2px;text-decoration:none;color:var(--t);overflow:hidden;transition:transform .15s,box-shadow .15s}
a.kpi:hover{transform:translateY(-2px)}
.kpi b{font-size:30px;font-weight:760;letter-spacing:-.03em;line-height:1.15;font-variant-numeric:tabular-nums;margin-top:6px}
.kpi>span:not(.kpi-ic){font-weight:600;font-size:14px}
.kpi small{color:var(--m);font-size:12.5px}
.kpi-ic{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;background:var(--ring);color:var(--acc)}
.kpi.warnk .kpi-ic{background:var(--warnbg);color:var(--warn)}
.kpi::after{content:"";position:absolute;right:-30px;top:-30px;width:110px;height:110px;border-radius:50%;background:var(--ring);opacity:.5;pointer-events:none}
.up{color:var(--ok);font-weight:700}.down{color:var(--bad);font-weight:700}
.ring-wrap,.donut-wrap{position:relative;display:grid;place-items:center;margin:6px auto 8px}
.ring{width:170px;height:170px;transform:rotate(-90deg)}
.ring circle{fill:none;stroke-width:9;stroke-linecap:round}
.ring-bg{stroke:var(--chip)}
.ring-fg{stroke:var(--acc);transition:stroke-dasharray .8s}.ring-fg.good{stroke:var(--ok)}.ring-fg.ok{stroke:var(--warn)}.ring-fg.bad{stroke:var(--bad)}
.ring-n,.donut-n{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.ring-n b,.donut-n b{font-size:28px;font-weight:760;letter-spacing:-.02em}.ring-n span,.donut-n span{color:var(--m);font-size:12.5px}
.hlist a{display:flex;justify-content:space-between;padding:8px 2px;border-bottom:1px solid var(--line);text-decoration:none;color:var(--t);font-size:14px}
.hlist a:last-child{border-bottom:0}.hlist b{color:var(--warn)}
.hbars{display:grid;gap:7px}
.hb{display:grid;grid-template-columns:42px 1fr 64px;align-items:center;gap:10px;text-decoration:none;color:var(--t);font-size:13.5px;padding:2px 0;border-radius:8px}
.hb:hover .hb-t i{filter:brightness(1.1)}
.hb-l{font-weight:700;font-family:var(--mono);font-size:12.5px;color:var(--m)}
.hb-t{height:14px;border-radius:99px;background:var(--chip);overflow:hidden}
.hb-t i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--bt1),var(--bt2))}
.hb-n{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.donut-wrap{display:flex;align-items:center;gap:22px;flex-wrap:wrap;justify-content:center}
.donut{width:170px;height:170px;transform:rotate(-90deg);flex-shrink:0}
.donut circle{fill:none;stroke-width:14}
.donut-box{position:relative;width:170px;height:170px;flex-shrink:0}
.legend{display:grid;gap:7px;font-size:13.5px;min-width:180px}
.legend span{display:flex;align-items:center;gap:8px}.legend i{width:11px;height:11px;border-radius:4px;flex-shrink:0}.legend small{color:var(--m)}.legend b{margin-left:auto}
.pl{display:grid;grid-template-columns:22px minmax(0,1fr) 70px 54px;align-items:center;gap:10px;padding:8px 2px;text-decoration:none;color:var(--t);border-bottom:1px solid var(--line);font-size:14px}
.pl:last-child{border-bottom:0}
.pl-r{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;background:var(--ring);color:var(--acc);font-size:11.5px;font-weight:700}
.pl-n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:560}
.pl-b{height:6px;border-radius:99px;background:var(--chip);overflow:hidden}.pl-b i{display:block;height:100%;background:var(--acc);border-radius:99px}
.pl b{text-align:right;font-variant-numeric:tabular-nums}
.qa{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:10px}
.qa a,.qa button{display:flex;flex-direction:column;align-items:center;gap:7px;padding:14px 6px;border-radius:16px;background:var(--chip);color:var(--t);text-decoration:none;font:inherit;font-size:12.5px;font-weight:600;border:0;cursor:pointer;width:100%;text-align:center;transition:background .15s,transform .15s}
.qa a:hover,.qa button:hover{background:var(--ring);color:var(--acc);transform:translateY(-2px)}
.qa form{margin:0;display:contents}
.otd-big{margin:4px 0 10px;font-size:15px;line-height:1.5}.otd-big b{font-size:22px;color:var(--acc)}
.otd-r{display:flex;align-items:center;gap:10px;padding:7px 2px;border-bottom:1px solid var(--line);text-decoration:none;color:var(--t);font-size:14px}
.otd-r:last-of-type{border-bottom:0}.otd-r small{margin-left:auto;color:var(--m);font-family:var(--mono)}
.feedmini{display:grid;gap:2px}
.fm{display:flex;gap:12px;padding:8px 2px;border-bottom:1px solid var(--line);font-size:13.5px;line-height:1.45}.fm:last-child{border-bottom:0}
.fm-dot{width:10px;height:10px;border-radius:50%;margin-top:5px;flex-shrink:0;background:currentColor}
.fm-a{font-weight:600}
.dlist{display:grid;gap:6px;max-height:55vh;overflow:auto}
.dl{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 10px;border-radius:12px;background:var(--chip)}
.dl .check{font-size:14px !important}.dl-b{display:flex;gap:4px}.dl .ibtn{width:34px;height:34px;box-shadow:none}
.dl .ibtn[disabled]{opacity:.3}
html[data-style=md3] .kpi::after{display:none}
html[data-style=md3] .kpi b{font-weight:400;font-size:34px;color:var(--md-primary)}
html[data-style=md3] .kpi-ic,html[data-style=md3] .pl-r{background:var(--md-secondary-container);color:var(--md-on-secondary-container);border-radius:50%}
html[data-style=md3] .kpi.warnk .kpi-ic{background:var(--md-tertiary-container);color:var(--md-on-tertiary-container)}
html[data-style=md3] .hb-t i,html[data-style=md3] .pl-b i{background:var(--md-primary)}
html[data-style=md3] .qa a,html[data-style=md3] .qa button{background:var(--md-sc-high);border-radius:16px}
html[data-style=md3] .qa a:hover,html[data-style=md3] .qa button:hover{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
html[data-style=md3] .ring-n b,html[data-style=md3] .donut-n b{font-weight:400}
html[data-style=md3] .dl{background:var(--md-sc)}
/* ================= USB backup page ================= */
.usb-run[hidden],.usb-files[hidden]{display:none !important}
.usb-run{display:flex;align-items:center;gap:12px;margin-top:16px;padding:12px 16px;border-radius:14px;background:var(--ring);color:var(--acc);font-weight:600}
.spin{width:18px;height:18px;border-radius:50%;border:2.5px solid currentColor;border-right-color:transparent;animation:spin .8s linear infinite;flex-shrink:0}
@keyframes spin{to{transform:rotate(360deg)}}
.drv{display:flex;align-items:center;gap:16px;padding:14px;border-radius:16px;background:var(--chip);margin-bottom:10px;flex-wrap:wrap}
.drv.unapp{background:var(--warnbg)}
.drv-ic{width:48px;height:48px;border-radius:14px;display:grid;place-items:center;background:var(--solid);color:var(--acc);flex-shrink:0}
.drv-main{flex:1;min-width:220px}.drv-main .bar{margin:8px 0 6px;max-width:420px}
.drv-acts{display:flex;gap:8px;flex-wrap:wrap}
.usb-ro{flex-basis:100%;display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:12px;background:var(--badbg);color:var(--t);font-size:13.5px;line-height:1.45}
.usb-ro .i{color:var(--bad);margin-top:2px}
.usb-empty{display:flex;flex-direction:column;align-items:center;gap:6px;padding:26px;border:2px dashed var(--line2);border-radius:16px;color:var(--m);text-align:center}
.usb-empty b{color:var(--t)}
.usb-files{margin-top:12px;padding:14px;border-radius:16px;border:1px solid var(--line)}
.tog{display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:14px;border:1px solid var(--line);cursor:pointer;background:var(--inp)}
.tog span{display:flex;flex-direction:column;gap:2px}.tog b{display:flex;align-items:center;gap:6px;font-size:14.5px}.tog small{color:var(--m);font-size:12.5px;line-height:1.45}
.tog.dis{opacity:.55;cursor:not-allowed}
.togs{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px}
input[type=checkbox].sw{-webkit-appearance:none;appearance:none;width:44px;height:26px;border-radius:99px;background:var(--line2);position:relative;cursor:pointer;flex-shrink:0;margin-top:1px;transition:background .2s;border:0;padding:0}
input[type=checkbox].sw::before{content:"";position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.3);transition:left .2s}
input[type=checkbox].sw:checked{background:linear-gradient(135deg,var(--bt1),var(--bt2))}
input[type=checkbox].sw:checked::before{left:21px}
html[data-style=md3] .tog{background:transparent;border-color:var(--md-outline-variant);border-radius:12px}
html[data-style=md3] input[type=checkbox].sw{background:var(--md-sc-highest);box-shadow:inset 0 0 0 2px var(--md-outline);width:52px;height:32px;box-sizing:border-box}
html[data-style=md3] input[type=checkbox].sw::before{top:8px;left:8px;width:16px;height:16px;background:var(--md-outline);box-shadow:none}
html[data-style=md3] input[type=checkbox].sw:checked{background:var(--md-primary);box-shadow:none}
html[data-style=md3] input[type=checkbox].sw:checked::before{top:4px;left:24px;width:24px;height:24px;background:var(--md-on-primary)}
html[data-style=md3] .drv{background:var(--md-sc);border-radius:16px}
html[data-style=md3] .drv.unapp{background:var(--md-tertiary-container)}
html[data-style=md3] .drv-ic{background:var(--md-secondary-container);color:var(--md-on-secondary-container);border-radius:50%}
html[data-style=md3] .usb-run{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
/* ================= alert cards & timeline ================= */
.sev-critical{--sv:#e11d48;--svbg:rgba(225,29,72,.12)}.sev-warning{--sv:#d97706;--svbg:rgba(217,119,6,.13)}.sev-info{--sv:#2563eb;--svbg:rgba(37,99,235,.11)}
[data-theme=dark] .sev-critical{--sv:#fb7185;--svbg:rgba(251,113,133,.15)}[data-theme=dark] .sev-warning{--sv:#fbbf24;--svbg:rgba(251,191,36,.14)}[data-theme=dark] .sev-info{--sv:#60a5fa;--svbg:rgba(96,165,250,.14)}
.nt-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.nt-c{font-size:12px;color:var(--m);font-weight:600;margin-left:2px}
.nt-sw{width:9px;height:9px;border-radius:50%;background:var(--sv);display:inline-block}
.nt-feed{position:relative}
.nt-group{position:relative;margin-bottom:8px}
.nt-group::before{content:"";position:absolute;left:31px;top:44px;bottom:28px;width:2px;border-radius:2px;background:linear-gradient(var(--line2),var(--line) 70%,transparent)}
.nt-feed.compact .nt-group::before{top:30px}
.nt-day{margin:6px 0 4px 8px;font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--m)}
.nt{position:relative;display:flex;gap:16px;padding:14px 16px 14px 12px;border-radius:calc(var(--r) - 4px);transition:background .2s}
.nt:hover{background:var(--hover)}
.nt.unread{background:linear-gradient(90deg,var(--svbg),transparent 75%)}
.nt-ic{position:relative;z-index:1;width:40px;height:40px;flex-shrink:0;border-radius:14px;display:grid;place-items:center;color:var(--sv);background:var(--solid);box-shadow:inset 0 0 0 1.5px var(--svbg),0 0 0 4px var(--bg)}
.nt.unread .nt-ic{background:var(--sv);color:#fff;box-shadow:0 6px 16px -6px var(--sv),0 0 0 4px var(--bg)}
.card .nt-ic{box-shadow:inset 0 0 0 1.5px var(--svbg),0 0 0 4px var(--card)}
.card .nt.unread .nt-ic{box-shadow:0 6px 16px -6px var(--sv),0 0 0 4px var(--card)}
.nt-main{flex:1;min-width:0}
.nt-meta{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px}
.nt-sev{font-weight:800;letter-spacing:.06em;text-transform:uppercase;font-size:10.5px;color:var(--sv);background:var(--svbg);padding:2px 8px;border-radius:99px}
.nt-kind{color:var(--m);font-weight:600}
.nt-time{margin-left:auto;color:var(--m);white-space:nowrap}
.nt-dot{width:8px;height:8px;border-radius:50%;background:var(--sv);box-shadow:0 0 0 3px var(--svbg)}
.nt-title{margin:5px 0 2px;font-size:15.5px;font-weight:700;letter-spacing:-.005em;line-height:1.35}
.nt:not(.unread) .nt-title{font-weight:600}
.nt-lead{margin:2px 0 0;color:var(--m);font-size:14px;line-height:1.5;overflow-wrap:anywhere}
.nt-items{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:6px}
.nt-items li{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;padding:9px 12px;border-radius:12px;background:var(--chip);font-size:13.5px;line-height:1.45}
.nt-items li[hidden]{display:none}
.nt-gr{font-family:var(--mono);font-weight:700;font-size:12.5px;color:var(--acc);background:var(--ring);padding:1px 7px;border-radius:6px}
.nt-d{color:var(--m);flex-basis:100%}
.nt-foot{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin-top:8px}
.nt-more{font:inherit;font-size:13px;font-weight:600;color:var(--acc);background:none;border:0;padding:4px 2px;cursor:pointer;display:inline-flex;align-items:center;gap:4px}
.nt-link{font-size:13px;font-weight:600;color:var(--acc);text-decoration:none;display:inline-flex;align-items:center;gap:4px}
.nt-acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.nt-acts:empty{display:none}
.nt.just-read{animation:ntfade .6s}
@keyframes ntfade{from{background:var(--svbg)}}
.nt[hidden],.nt-group[hidden]{display:none}
.nt-empty{text-align:center;padding:40px 22px}
.nt-bell{position:relative}
.nt-ping{position:absolute;top:6px;right:7px;width:9px;height:9px;border-radius:50%;background:#ef4444;box-shadow:0 0 0 2px var(--card);animation:ping 1.8s infinite}
@keyframes ping{0%{box-shadow:0 0 0 2px var(--card),0 0 0 2px rgba(239,68,68,.5)}80%,100%{box-shadow:0 0 0 2px var(--card),0 0 0 10px rgba(239,68,68,0)}}
.nt-card .nt-feed{margin:0 -8px}
.toast{display:flex;gap:12px;align-items:flex-start;padding:12px 14px;border-left:0}
.toast .nt-ic{width:34px;height:34px;border-radius:11px;background:var(--sv);color:#fff;box-shadow:none}
.tt-main{display:flex;flex-direction:column;gap:3px;min-width:0}
.tt-b{font-size:13px;color:var(--m);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
@media(max-width:860px){.nt{gap:12px;padding:12px 10px 12px 6px}.nt-group::before{left:25px}.nt-time{margin-left:0;flex-basis:100%;order:3}.nt-ic{width:36px;height:36px}}
html[data-style=md3] .nt{border-radius:16px}
html[data-style=md3] .nt-ic{border-radius:50%}
html[data-style=md3] .nt-items li{background:var(--md-sc);border-radius:12px}
html[data-style=md3] .nt-gr{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
html[data-style=md3] .nt-day{text-transform:none;letter-spacing:.1px;font-size:14px;font-weight:500}
html[data-style=md3] .toast .tt-b{color:var(--md-inverse-on-surface);opacity:.8}
@media(max-width:860px){
 html[data-style=md3] .content{padding-bottom:120px}
 html[data-style=md3] .tabbar{left:0;right:0;bottom:0;border-radius:0;padding:12px 8px calc(14px + env(safe-area-inset-bottom));background:var(--md-sc);border:0;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}
 html[data-style=md3] .tabbar a,html[data-style=md3] .tabbar button{gap:4px;padding:0;background:none !important;color:var(--m);font-size:12px;font-weight:500;border-radius:0}
 html[data-style=md3] .tabbar .i{width:64px;height:32px;padding:4px 20px;border-radius:16px;transition:background .15s}
 html[data-style=md3] .tabbar .on{color:var(--t)}
 html[data-style=md3] .tabbar .on .i{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
 html[data-style=md3] .tabbar .nbadge{top:0;right:calc(50% - 26px)}
 html[data-style=md3] .mtop{background:var(--md-surface);border-bottom:0;backdrop-filter:none;-webkit-backdrop-filter:none}
 html[data-style=md3] .sheet-body{border-radius:28px 28px 0 0;background:var(--md-sc-low);padding-top:28px;position:relative}
 html[data-style=md3] .sheet-body::before{content:"";position:absolute;top:12px;left:50%;width:32px;height:4px;margin-left:-16px;border-radius:2px;background:var(--m);opacity:.4}
 html[data-style=md3] .tiles a{background:var(--md-sc-high);border-radius:16px}
 html[data-style=md3] .tiles a.on{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
 html[data-style=md3] .fab{right:16px;bottom:100px;width:56px;padding:0;justify-content:center}
 html[data-style=md3] .fab span{display:none}
 html[data-style=md3] #toasts{bottom:170px;right:12px}
 #snacks{bottom:100px}
 html[data-style=md3] .secnav{top:62px}
}
"""

# ---------------------------------------------------------------- templates
BASE = r"""<!doctype html>
<html lang="en" data-force="{% block force %}{% endblock %}" data-shape="{{ S.shape or 'medium' }}" data-font="{{ S.font or 'auto' }}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#eef1f8" id="tc">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="{{ S.school_name }}">
<link rel="icon" href="{{ url_for('icon', v=S.logo_ver) }}"><link rel="apple-touch-icon" href="{{ url_for('icon', v=S.logo_ver) }}">
<title>{% block title %}{{ S.school_name }} · {{ S.subtitle }}{% endblock %}</title>
{% if (S.font or 'auto') != 'system' %}<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Flex:opsz,wght@8..144,300..800&display=swap">{% endif %}
<script>
(function(){   // appearance: school defaults (Settings) + this device's own choices (My Account → Appearance)
  var d = document.documentElement, forced = d.getAttribute("data-force");
  var DEF = {style: {{ (S.ui_style or 'md3')|tojson }}, theme: {{ (S.theme or 'light')|tojson }}, text: "normal",
             density: {{ (S.density or 'comfortable')|tojson }}, nav: {{ (S.nav_style or 'drawer')|tojson }}, motion: "on"};
  var SURF = {{ md_surface|tojson }};
  function get(k){ try { return localStorage.getItem("smc_" + k); } catch (e) { return null; } }
  function mq(q){ return !!(window.matchMedia && matchMedia(q).matches); }
  function apply(){
    for (var k in DEF) {
      var v = get(k) || DEF[k];
      if (k === "theme") { if (forced) v = forced; if (v === "auto") v = mq("(prefers-color-scheme: dark)") ? "dark" : "light"; }
      if (k === "motion" && !get(k) && mq("(prefers-reduced-motion: reduce)")) v = "off";
      d.setAttribute("data-" + k, v);
    }
    var dark = d.getAttribute("data-theme") === "dark", m = document.getElementById("tc");
    if (m) m.content = d.getAttribute("data-style") === "md3" ? SURF[dark ? "dark" : "light"] : (dark ? "#05070f" : "#eef1f8");
  }
  apply();
  window.smcPref = function(k, v){ try { v === "default" ? localStorage.removeItem("smc_" + k) : localStorage.setItem("smc_" + k, v); } catch (e) {} apply(); };
  window.smcGet = function(k){ return get(k) || "default"; };
  window.smcTheme = function(v){ smcPref("theme", v || (d.getAttribute("data-theme") === "dark" ? "light" : "dark")); };
  window.smcThemePref = function(){ return smcGet("theme"); };
  window.smcNav = function(){ smcPref("nav", d.getAttribute("data-nav") === "rail" ? "drawer" : "rail"); };
})();
</script>
<style>""" + CSS + r"""
{{ md_css }}</style></head><body>
{% block body %}{% endblock %}
<script>
document.addEventListener("pointerdown", function(e){   // Material ripple
  var d = document.documentElement;
  if (d.getAttribute("data-style") !== "md3" || d.getAttribute("data-motion") === "off") return;
  var el = e.target.closest(".btn,a.nav,.chip,.tabs button,.tabs a,.tabbar a,.tabbar button,.fab,.tbtn,.secnav a,.tiles a,.me");
  if (!el) return;
  var r = el.getBoundingClientRect(), s = Math.max(r.width, r.height) * 2, sp = document.createElement("span");
  sp.className = "rip";
  sp.style.cssText = "width:" + s + "px;height:" + s + "px;left:" + (e.clientX - r.left - s / 2) + "px;top:" + (e.clientY - r.top - s / 2) + "px";
  el.appendChild(sp); setTimeout(function(){ sp.remove(); }, 650);
}, {passive: true});
</script>
</body></html>"""

LOGO = r"""{% if S.logo %}<img class="logo {{ cls }}" src="{{ url_for('logo', v=S.logo_ver) }}" alt="">{% else %}<span class="brandmark {{ cls }}">GR</span>{% endif %}"""

LAYOUT = r"""{% extends "base.html" %}{% block body %}
<div class="mtop">
 <a class="brand" href="{{ url_for('dashboard') }}">{% with cls='' %}{% include 'logo.html' %}{% endwith %}<div><b>{{ S.school_name }}</b><span>{{ S.subtitle }}</span></div></a>
 <button type="button" class="ibtn" onclick="smcTheme()" aria-label="Light or dark">{{ ic('moon', 18, 'th-moon') }}{{ ic('sun', 18, 'th-sun') }}</button>
 <a class="ibtn" href="{{ url_for('notifications') }}" aria-label="Alerts">{{ ic('bell') }}<span class="nbadge" {{ 'style=display:none' if not unread }}>{{ unread }}</span></a>
</div>
<div class="app">
<aside class="side">
 <div class="side-head"><button type="button" class="ibtn menu-btn" onclick="smcNav()" title="Show / hide menu names" aria-label="Show or hide menu names">{{ ic('menu') }}</button>
  <a class="brand" href="{{ url_for('dashboard') }}">{% with cls='' %}{% include 'logo.html' %}{% endwith %}<div><b>{{ S.school_name }}</b><span>{{ S.subtitle }}</span></div></a></div>
 {% for group, items in navs %}<div class="nav-group">{{ group }}</div>
 {% for it in items %}<a class="nav {{ 'on' if request.endpoint == it.ep }}" href="{{ url_for(it.ep) }}">{{ ic(it.icon) }}<span>{{ it.label }}</span>{% if it.ep == 'notifications' %}<span class="nbadge" {{ 'style=display:none' if not unread }}>{{ unread }}</span>{% endif %}</a>{% endfor %}
 {% endfor %}
 <div class="grow"></div>
 <a class="me" href="{{ url_for('account') }}">{{ avatar(me) }}<div class="nm"><b>{{ me.username }}</b><span>{{ roles[me.role] }}</span></div></a>
 <div class="side-tools">
  <button type="button" class="tbtn" onclick="smcTheme()">{{ ic('moon', 16, 'th-moon') }}{{ ic('sun', 16, 'th-sun') }}<span class="tl th-moon">Dark</span><span class="tl th-sun">Light</span></button>
  <a class="tbtn" href="{{ url_for('logout') }}" title="Logout">{{ ic('logout', 16) }}<span class="tl">Logout</span></a>
 </div>
</aside>
<div class="main">
 <header class="top">
  <div class="when"><span class="live" id="srv"></span><span id="clock">{{ today_txt }}</span></div>
  <form class="gsearch" action="{{ url_for('search') }}">{{ ic('search') }}<input name="q" id="gq" placeholder="Search name or GR number…" autocomplete="off" role="combobox" aria-controls="sugg" aria-expanded="false"><kbd id="kk">⌘K</kbd><div class="sugg" id="sugg" role="listbox"></div></form>
  <button type="button" class="ibtn" onclick="smcKeys()" title="Keyboard shortcuts (?)" aria-label="Keyboard shortcuts">{{ ic('keyboard') }}</button>
  <a class="ibtn" href="{{ url_for('notifications') }}" title="Alerts">{{ ic('bell') }}<span class="nbadge" {{ 'style=display:none' if not unread }}>{{ unread }}</span></a>
 </header>
 <div class="content">
 {% for cat, msg in get_flashed_messages(with_categories=true) %}<div class="flash msg {{ cat }}">{{ ic('alert' if cat == 'error' else 'check') }}<span>{{ msg }}</span></div>{% endfor %}
 {% include 'wipe_bar.html' %}
 {% block main %}{% endblock %}
 <footer class="app-foot"><span>{{ about.copyright }} · {{ about.product.short }} {{ about.product.version }}</span>
  <nav><a href="{{ url_for('legal', doc='about') }}">About</a><a href="{{ url_for('legal', doc='terms') }}">Terms of Use</a><a href="{{ url_for('legal', doc='privacy') }}">Privacy Policy</a><a href="{{ url_for('legal', doc='eula') }}">License (EULA)</a></nav></footer>
 </div>
</div></div>
<nav class="tabbar">
 <a href="{{ url_for('dashboard') }}" class="{{ 'on' if request.endpoint == 'dashboard' }}">{{ ic('home', 21) }}Home</a>
 <a href="{{ url_for('search') }}" class="{{ 'on' if request.endpoint == 'search' }}">{{ ic('search', 21) }}Search</a>
 {% if can('admin') %}<a href="{{ url_for('add') }}" class="{{ 'on' if request.endpoint == 'add' }}">{{ ic('plus', 21) }}Add</a>{% endif %}
 {% if can('logs') %}<a href="{{ url_for('monitor') }}" class="{{ 'on' if request.endpoint == 'monitor' }}">{{ ic('radar', 21) }}Live</a>{% endif %}
 <button type="button" onclick="document.getElementById('sheet').classList.add('open')">{{ ic('grid', 21) }}More</button>
</nav>
<div class="sheet" id="sheet" onclick="if(event.target===this)this.classList.remove('open')"><div class="sheet-body">
 <div class="row" style="justify-content:space-between;margin-bottom:16px">
  <a class="row" href="{{ url_for('account') }}" style="text-decoration:none;color:var(--t)">{{ avatar(me) }}<div><b>{{ me.username }}</b><div class="muted small">{{ roles[me.role] }}</div></div></a>
  <button type="button" class="ibtn" onclick="document.getElementById('sheet').classList.remove('open')" aria-label="Close">{{ ic('x') }}</button>
 </div>
 <div class="tiles">{% for group, items in navs %}{% for it in items %}<a class="{{ 'on' if request.endpoint == it.ep }}" href="{{ url_for(it.ep) }}">{{ ic(it.icon, 22) }}{{ it.label }}</a>{% endfor %}{% endfor %}
  <a class="{{ 'on' if request.endpoint == 'account' }}" href="{{ url_for('account') }}">{{ ic('user', 22) }}My Account</a></div>
 <div class="row" style="margin-top:16px"><button type="button" class="btn ghost" style="flex:1" onclick="smcTheme()">{{ ic('moon', 16, 'th-moon') }}{{ ic('sun', 16, 'th-sun') }} Light / Dark</button>
  <a class="btn red" style="flex:1" href="{{ url_for('logout') }}">{{ ic('logout', 16) }} Logout</a></div>
</div></div>
<div id="toasts"></div><div id="snacks"></div>
<div class="dlg" id="keys" onclick="if(event.target===this)this.classList.remove('open')"><div class="dlg-body" role="dialog" aria-label="Keyboard shortcuts">
 <div class="ht"><div class="ti">{{ ic('keyboard') }}</div><div><h3>Keyboard shortcuts</h3><p>Work faster without the mouse (on a computer).</p></div></div>
 <div class="kv"><span>Search students</span><span><kbd>/</kbd> or <kbd>⌘</kbd><kbd>K</kbd></span></div>
 <div class="kv"><span>Move through suggestions, open one</span><span><kbd>↓</kbd><kbd>↑</kbd><kbd>Enter</kbd></span></div>
 <div class="kv"><span>Dashboard</span><span><kbd>g</kbd> then <kbd>h</kbd></span></div>
 <div class="kv"><span>Search page</span><span><kbd>g</kbd> then <kbd>s</kbd></span></div>
 {% if can('admin') %}<div class="kv"><span>Add entries</span><span><kbd>g</kbd> then <kbd>a</kbd></span></div>{% endif %}
 <div class="kv"><span>Alerts</span><span><kbd>g</kbd> then <kbd>n</kbd></span></div>
 {% if can('logs') %}<div class="kv"><span>Live monitor · Activity logs</span><span><kbd>g</kbd> <kbd>m</kbd> · <kbd>g</kbd> <kbd>l</kbd></span></div>{% endif %}
 <div class="kv"><span>My account</span><span><kbd>g</kbd> then <kbd>p</kbd></span></div>
 <div class="kv"><span>This help · close</span><span><kbd>?</kbd> · <kbd>Esc</kbd></span></div>
 <div style="margin-top:16px;text-align:right"><button type="button" class="btn" onclick="document.getElementById('keys').classList.remove('open')">Got it</button></div>
</div></div>
{% if request.endpoint == 'edit' and r is defined and r %}<script>
try {   // remember this student under "Recently opened"
  const k = "smc_recent_" + {{ me.username|tojson }};
  const it = {id: {{ r.id }}, gr: {{ (r.grno or '')|tojson }}, name: {{ ((r.firstname or '') ~ ' ' ~ (r.surname or ''))|title|tojson }},
              sub: {{ ('Father ' ~ (r.lastname or '')|title ~ ((' · Std ' ~ r.standard_in) if r.standard_in else ''))|tojson }}};
  let a = JSON.parse(localStorage.getItem(k) || "[]").filter(x => x.id !== it.id); a.unshift(it);
  localStorage.setItem(k, JSON.stringify(a.slice(0, 8)));
} catch (e) {}
</script>{% endif %}
<script>
(function(){   // instant search suggestions in the top bar
  const q = document.getElementById("gq"), box = document.getElementById("sugg"), EDIT = "{{ url_for('edit', sid=0) }}".replace(/0$/, "");
  const RK = "smc_recent_" + {{ me.username|tojson }}, SI = {{ ic('search', 16)|string|tojson }}, HI = {{ ic('history', 16)|string|tojson }};
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const T = s => String(s || "").toLowerCase().replace(/\b\w/g, c => c.toUpperCase());
  let t, seq = 0, act = -1;
  function recents(){ try { return JSON.parse(localStorage.getItem(RK) || "[]"); } catch (e) { return []; } }
  function close(){ box.classList.remove("open"); q.setAttribute("aria-expanded", "false"); act = -1; }
  function render(list, head, icon){
    const v = q.value.trim();
    box.innerHTML = (head ? `<div class="sg-h">${icon || ""}${esc(head)}</div>` : "") +
      list.map(r => `<a class="sg" role="option" href="${EDIT}${+r.id}"><span class="gr">${esc(r.gr)}</span><span class="sg-n"><b>${esc(r.name)}</b><small>${esc(r.sub || "")}</small></span></a>`).join("") +
      (v ? `<a class="sg sg-all" role="option" href="{{ url_for('search') }}?q=${encodeURIComponent(v)}">${SI}<span>See all results for “${esc(v)}”</span></a>` : "");
    act = -1; box.classList.add("open"); q.setAttribute("aria-expanded", "true");
  }
  async function run(){
    const v = q.value.trim(), my = ++seq;
    if (!v) { const r = recents(); return r.length ? render(r, "Recently opened", HI) : close(); }
    let d; try { d = await (await fetch("{{ url_for('api_search') }}?limit=6&q=" + encodeURIComponent(v))).json(); } catch (e) { return; }
    if (my !== seq) return;
    render(d.rows.map(r => ({id: r.id, gr: r.grno, name: T(r.firstname + " " + r.surname),
      sub: "Father " + T(r.lastname) + (r.standard_in ? " · Std " + r.standard_in : "") + (r.doa ? " · admitted " + r.doa : "")})),
      d.total ? d.total.toLocaleString() + " student" + (d.total === 1 ? "" : "s") + " found" : (d.suggest ? "No match — did you mean " + d.suggest + "?" : "No students found"));
  }
  q.addEventListener("input", () => { clearTimeout(t); t = setTimeout(run, 160); });
  q.addEventListener("focus", run);
  q.addEventListener("keydown", e => {
    const links = [...box.querySelectorAll(".sg")];
    if ((e.key === "ArrowDown" || e.key === "ArrowUp") && links.length) {
      e.preventDefault(); act = (act + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
      links.forEach((l, i) => l.classList.toggle("act", i === act)); links[act].scrollIntoView({block: "nearest"});
    } else if (e.key === "Enter" && act >= 0 && links[act]) { e.preventDefault(); location = links[act].href; }
    else if (e.key === "Escape") { close(); q.blur(); }
  });
  document.addEventListener("click", e => { if (!e.target.closest(".gsearch")) close(); });
})();
(function(){   // keyboard shortcuts
  let g = 0;
  const go = {h: "{{ url_for('dashboard') }}", s: "{{ url_for('search') }}", n: "{{ url_for('notifications') }}", p: "{{ url_for('account') }}",
              a: {{ (url_for('add') if can('admin') else '')|tojson }}, l: {{ (url_for('logs') if can('logs') else '')|tojson }}, m: {{ (url_for('monitor') if can('logs') else '')|tojson }}};
  window.smcKeys = () => document.getElementById("keys").classList.add("open");
  document.addEventListener("keydown", e => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest("input,textarea,select,[contenteditable]")) return;
    if (e.key === "Escape") { document.querySelectorAll(".dlg.open,.sheet.open").forEach(x => x.classList.remove("open")); return; }
    if (e.key === "?") { e.preventDefault(); smcKeys(); return; }
    if (e.key === "/") { e.preventDefault(); const q = document.getElementById("gq"); if (q && q.offsetParent) q.focus(); else location = go.s; return; }
    if (g && Date.now() - g < 1200 && go[e.key]) { location = go[e.key]; g = 0; return; }
    g = e.key === "g" ? Date.now() : 0;
  });
})();
</script>
{% if can('admin') and request.endpoint in ('dashboard', 'search', 'health', 'insights', 'import_page') %}<a class="fab" href="{{ url_for('add') }}" title="Add entries">{{ ic('plus', 24) }}<span>Add entries</span></a>{% endif %}
<script>
(function(){   // Material 3: messages appear as snackbars at the bottom
  if (document.documentElement.getAttribute("data-style") !== "md3") return;
  const box = document.getElementById("snacks");
  document.querySelectorAll(".content > .flash.msg").forEach(f => {
    const x = document.createElement("button");
    x.type = "button"; x.className = "snack-x"; x.textContent = f.classList.contains("error") ? "Dismiss" : "OK";
    x.onclick = () => f.remove(); f.appendChild(x); box.appendChild(f);
    if (!f.classList.contains("error") && !f.querySelector("a")) setTimeout(() => { f.classList.add("bye"); setTimeout(() => f.remove(), 320); }, 6000);
  });
})();
(function(){   // live alerts: badge + pop-up toasts on every page
  const KEY = "smc_last_alert_" + {{ me.username|tojson }}, API = "{{ url_for('api_notifications') }}";
  let last = 0, firstVisit = false, firstPoll = true;
  try { last = +localStorage.getItem(KEY) || 0; firstVisit = !localStorage.getItem(KEY); } catch (e) {}
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  function toast(n){
    const t = document.createElement("div");
    t.className = "toast sev-" + n.severity;
    t.innerHTML = "<span class='nt-ic'>" + (n.icon || "") + "</span><span class='tt-main'><span class='nt-meta'><span class='nt-sev'>" + ({critical: "Urgent", warning: "Warning"}[n.severity] || "Info") +
      "</span><span class='nt-kind'>" + esc(n.label || "") + "</span></span><b>" + esc(n.title) + "</b><span class='tt-b'>" + esc(n.body) + "</span></span>";
    t.onclick = () => location = "{{ url_for('notification_open', nid=0) }}".replace(/0$/, n.id);
    document.getElementById("toasts").appendChild(t);
    setTimeout(() => t.remove(), n.severity === "critical" ? 30000 : 12000);
    try { if (document.hidden && "Notification" in window && Notification.permission === "granted") new Notification(n.title, {body: n.body}); } catch (e) {}
  }
  async function poll(){
    const dot = document.getElementById("srv");
    let d; try { d = await (await fetch(API + "?after=" + last)).json(); } catch (e) { if (dot) { dot.className = "live off"; dot.title = "Can't reach the GR Finder"; } return; }
    if (dot) { dot.className = "live"; dot.title = "Connected"; }
    document.querySelectorAll(".nbadge").forEach(b => { b.textContent = d.unread; b.style.display = d.unread ? "" : "none"; });
    if (d.items.length) { last = Math.max(last, ...d.items.map(n => n.id)); try { localStorage.setItem(KEY, last); } catch (e) {} }
    if (!(firstPoll && firstVisit)) d.items.filter(n => !n.seen).slice(0, 4).reverse().forEach(toast);
    firstPoll = false;
  }
  poll(); setInterval(poll, 20000);
  // clock + ⌘K / Ctrl+K search
  const clock = document.getElementById("clock");
  function tick(){ const d = new Date(); clock.textContent = d.toLocaleDateString(undefined, {weekday: "long", day: "numeric", month: "long"}) + " · " + d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"}); }
  tick(); setInterval(tick, 15000);
  if (!/Mac|iPhone|iPad/.test(navigator.platform)) document.getElementById("kk").textContent = "Ctrl K";
  document.addEventListener("keydown", e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); const q = document.getElementById("gq"); q.focus(); q.select(); } });
})();
</script>{% endblock %}"""

LOGIN_ART = r"""<svg class="lg-illu" viewBox="0 0 640 520" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)"><line x1="0" y1="0" x2="0" y2="8" class="hl"/></pattern></defs>
 <ellipse cx="320" cy="300" rx="296" ry="88" class="orbit"/>
 <circle cx="40" cy="282" r="6" class="dotp"/><circle cx="604" cy="336" r="4.5" class="dotc"/><circle cx="470" cy="214" r="3.5" class="dotp"/>
 <rect x="285" y="96" width="70" height="110" class="ln f3"/>
 <path d="M275 98 L320 62 L365 98 Z" class="ln f2"/>
 <path d="M320 62 V24" class="ln"/><path d="M321 26 h34 l-9 9 l9 9 h-34" class="flag"/>
 <rect x="306" y="118" width="28" height="40" rx="14" class="ln win"/>
 <rect x="130" y="236" width="380" height="214" class="ln f1"/>
 <rect x="148" y="270" width="30" height="44" rx="3" class="ln win"/><rect x="192" y="270" width="30" height="44" rx="3" class="ln f2"/>
 <rect x="148" y="340" width="30" height="44" rx="3" class="ln f2"/><rect x="192" y="340" width="30" height="44" rx="3" class="ln win"/>
 <rect x="418" y="270" width="30" height="44" rx="3" class="ln f2"/><rect x="462" y="270" width="30" height="44" rx="3" class="ln win"/>
 <rect x="418" y="340" width="30" height="44" rx="3" class="ln win"/><rect x="462" y="340" width="30" height="44" rx="3" class="ln f2"/>
 <path d="M110 240 L320 160 L530 240 Z" class="ln f2"/>
 <circle cx="320" cy="210" r="19" class="ln f1"/><path d="M320 200 V210 L328 215" class="ln"/>
 <rect x="244" y="262" width="20" height="188" class="ln hatch"/><rect x="270" y="262" width="20" height="188" class="ln hatch"/>
 <rect x="350" y="262" width="20" height="188" class="ln hatch"/><rect x="376" y="262" width="20" height="188" class="ln hatch"/>
 <path d="M300 450 V372 a20 20 0 0 1 40 0 V450" class="ln f3"/>
 <path d="M236 450 h168 M224 466 h192 M212 482 h216" class="ln"/>
 <path d="M14 482 H626" class="ln"/>
 <path d="M70 482 V418" class="ln"/><circle cx="70" cy="392" r="34" class="ln tree"/><path d="M70 428 l-13 -13 M70 440 l13 -13" class="ln"/>
 <path d="M574 482 V430" class="ln"/><circle cx="574" cy="406" r="26" class="ln tree"/><path d="M574 440 l-10 -10" class="ln"/>
 <g class="fl1"><rect x="420" y="70" width="196" height="58" rx="16" class="glass"/><circle cx="450" cy="97" r="10" class="ln2"/><path d="M457.5 104.5 l7 7" class="ln2"/><rect x="474" y="87" width="112" height="9" rx="4.5" class="bar1"/><rect x="474" y="103" width="70" height="7" rx="3.5" class="bar2"/></g>
 <g class="fl2"><rect x="22" y="118" width="196" height="66" rx="16" class="glass"/><rect x="38" y="134" width="34" height="34" rx="10" class="okt"/><path d="M47 151 l5 5 l10 -11" class="okp"/><text x="84" y="148" class="tx1">GR 4521</text><text x="84" y="168" class="tx2">Record verified ✓</text></g>
 <g class="fl3"><rect x="470" y="430" width="150" height="40" rx="14" class="glass"/><circle cx="492" cy="450" r="5" class="dotc"/><rect x="506" y="446" width="96" height="8" rx="4" class="bar1"/></g>
</svg>"""

ART_BOOKS = r"""<svg class="lg-illu" viewBox="0 0 640 520" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <ellipse cx="320" cy="300" rx="296" ry="88" class="orbit"/>
 <circle cx="44" cy="270" r="6" class="dotp"/><circle cx="600" cy="330" r="4.5" class="dotc"/><circle cx="520" cy="96" r="3.5" class="dotp"/>
 <path d="M30 436 H610" class="ln"/>
 <rect x="170" y="380" width="300" height="56" rx="6" class="ln f2"/><path d="M200 380 V436 M440 392 H462 M440 404 H462 M440 416 H462" class="ln"/>
 <rect x="190" y="324" width="270" height="56" rx="6" class="ln f3"/><path d="M220 324 V380 M430 336 H452 M430 348 H452 M430 360 H452" class="ln"/>
 <rect x="160" y="268" width="290" height="56" rx="6" class="ln f1"/><path d="M190 268 V324" class="ln"/><rect x="232" y="286" width="120" height="20" rx="4" class="ln win"/>
 <path d="M230 194 V234 Q320 270 410 234 V194" class="ln f1"/>
 <path d="M320 120 L478 172 L320 224 L162 172 Z" class="ln f2"/>
 <circle cx="320" cy="172" r="5" class="flag"/><path d="M320 172 Q400 182 466 176 V240" class="ln"/><circle cx="466" cy="248" r="8" class="flag"/>
 <g transform="rotate(-38 545 395)"><rect x="480" y="384" width="118" height="20" rx="4" class="ln win"/><path d="M598 384 L622 394 L598 404 Z" class="ln f1"/><path d="M480 384 V404" class="ln"/></g>
 <circle cx="104" cy="408" r="26" class="ln apple"/><path d="M104 382 q4 -16 18 -18" class="ln"/><path d="M104 384 q-14 -8 -20 -20 q14 0 20 20" class="ln tree"/>
 <g class="fl1"><rect x="420" y="62" width="196" height="58" rx="16" class="glass"/><circle cx="450" cy="89" r="10" class="ln2"/><path d="M457.5 96.5 l7 7" class="ln2"/><rect x="474" y="79" width="112" height="9" rx="4.5" class="bar1"/><rect x="474" y="95" width="70" height="7" rx="3.5" class="bar2"/></g>
 <g class="fl2"><rect x="24" y="110" width="196" height="66" rx="16" class="glass"/><rect x="40" y="126" width="34" height="34" rx="10" class="okt"/><path d="M49 143 l5 5 l10 -11" class="okp"/><text x="86" y="140" class="tx1">GR 4521</text><text x="86" y="160" class="tx2">Record verified ✓</text></g>
</svg>"""

ART_WAVES = r"""<svg class="lg-illu full" viewBox="0 0 640 520" preserveAspectRatio="none" fill="none" aria-hidden="true">
 <defs>
  <filter id="wblur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="48"/></filter>
  <linearGradient id="wl1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" class="ws-a"/><stop offset="1" class="ws-b"/></linearGradient>
 </defs>
 <g filter="url(#wblur)"><circle cx="140" cy="150" r="150" class="wb1"/><circle cx="520" cy="110" r="130" class="wb2"/><circle cx="430" cy="410" r="170" class="wb3"/><circle cx="100" cy="470" r="110" class="wb2"/></g>
 <path d="M0 330 C120 280 220 380 340 330 S560 260 640 300 V520 H0Z" class="wv1"/>
 <path d="M0 392 C140 352 250 432 380 392 S560 332 640 372 V520 H0Z" class="wv2"/>
</svg><svg class="lg-illu" viewBox="0 0 640 520" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <circle cx="470" cy="190" r="68" class="ring"/><circle cx="470" cy="190" r="104" class="ring r2"/><circle cx="470" cy="190" r="6" class="dotp"/><circle cx="160" cy="330" r="4.5" class="dotc"/>
 <g class="fl1"><rect x="52" y="120" width="230" height="62" rx="18" class="glass"/><circle cx="84" cy="149" r="10" class="ln2"/><path d="M91.5 156.5 l7 7" class="ln2"/><rect x="110" y="139" width="140" height="9" rx="4.5" class="bar1"/><rect x="110" y="155" width="84" height="7" rx="3.5" class="bar2"/></g>
 <g class="fl2"><rect x="300" y="262" width="230" height="70" rx="18" class="glass"/><rect x="318" y="280" width="34" height="34" rx="10" class="okt"/><path d="M327 297 l5 5 l10 -11" class="okp"/><text x="366" y="294" class="tx1">GR 4521</text><text x="366" y="314" class="tx2">Found instantly</text></g>
 <g class="fl3"><rect x="120" y="380" width="170" height="44" rx="14" class="glass"/><circle cx="144" cy="402" r="6" class="dotp"/><rect x="160" y="397" width="104" height="9" rx="4.5" class="bar1"/></g>
</svg>"""

LOGIN = r"""{% extends "base.html" %}{% block title %}Sign in · {{ S.school_name }}{% endblock %}{% block body %}
<div class="lg lg-{{ S.login_layout or 'split' }}">
 <section class="lg-side">
  <div class="lg-brand">{% with cls='' %}{% include 'logo.html' %}{% endwith %}<div><b>{{ S.school_name }}</b><span>{{ S.subtitle }}</span></div></div>
  <div class="lg-box">
   <div class="eyebrow"><span class="live"></span> Secure sign-in</div>
   <h1>{{ S.login_title }}</h1>
   {% if S.login_text %}<p class="muted lg-text">{{ S.login_text }}</p>{% endif %}
   {% if error %}<div class="flash error">{{ ic('alert') }}<span>{{ error }}</span></div>{% endif %}
   {% if wipe %}<div class="flash wipe-note">{{ ic('history') }}<span>All data was wiped at {{ wipe.at_txt }}. The Master can sign in and press <b>Recover Data</b> until {{ wipe.until_txt }} (<b data-wipe-left="{{ wipe.left }}">--:--</b> left).</span></div>{% include 'wipe_js.html' %}{% endif %}
   <form method="post">
    <label class="fld"><span>Username</span><div class="inp">{{ ic('user') }}<input name="username" required {{ '' if last_user else 'autofocus' }} autocapitalize="none" autocorrect="off" autocomplete="username" placeholder="Your username" value="{{ last_user }}"></div></label>
    <label class="fld"><span>Password</span><div class="inp">{{ ic('lock') }}<input name="password" id="pw" type="password" required {{ 'autofocus' if last_user }} autocomplete="current-password" placeholder="Enter password"><button type="button" class="eye" id="eye" aria-label="Show password" title="Show / hide password">{{ ic('eye') }}</button></div></label>
    <div class="caps" id="caps">{{ ic('alert', 14) }} Caps Lock is on</div>
    <div class="lg-row"><label class="check"><input type="checkbox" name="remember"> Keep me signed in</label><span class="muted">Forgot it? Ask the Master user</span></div>
    <button class="btn lg-btn">Sign in {{ ic('arrow', 18) }}</button>
   </form>
   <p class="lg-legal">By signing in you agree to the <a href="{{ url_for('legal', doc='terms') }}">Terms of Use</a> and acknowledge the <a href="{{ url_for('legal', doc='privacy') }}">Privacy Policy</a>.</p>
  </div>
  <div class="lg-foot"><span class="lg-copy"><span>{{ about.copyright }}</span><span><a href="{{ url_for('legal', doc='about') }}">About</a><a href="{{ url_for('legal', doc='privacy') }}">Privacy</a><a href="{{ url_for('legal', doc='terms') }}">Terms</a><a href="{{ url_for('legal', doc='eula') }}">EULA</a></span></span>
   <button type="button" class="tbtn" onclick="smcTheme()" aria-label="Light or dark">{{ ic('moon', 15, 'th-moon') }}{{ ic('sun', 15, 'th-sun') }}</button></div>
 </section>
 <section class="lg-art {{ 'has-pic' if has_pic else 'art-' ~ (S.login_art or 'school') }}" style="--pos:{{ S.login_pic_pos or 'center' }};--shade:{{ (S.login_pic_shade or '45')|int / 100 }}">
  {% if has_pic %}<div class="lg-pic fx-{{ S.login_pic_fx or 'none' }}" style="background-image:url('{{ url_for('login_picture', v=S.login_pic_ver) }}')"></div>
  {% else %}{% include 'art_' ~ (S.login_art or 'school') ~ '.html' %}{% endif %}
  <div class="lg-quote">
   {% if S.login_headline %}<span class="q">{{ ic('quote', 30) }}</span><p>{{ S.login_headline }}</p>{% endif %}
   {% if S.login_caption %}<div class="cap">{{ S.login_caption }}</div>{% endif %}
   {% if S.login_features == '1' %}<div class="feats"><span>{{ ic('search', 14) }} Instant GR search</span><span>{{ ic('sparkles', 14) }} AI-checked records</span><span>{{ ic('bell', 14) }} Live alerts</span><span>{{ ic('database', 14) }} Daily backups</span></div>{% endif %}
  </div>
 </section>
</div>
<script>
const pw = document.getElementById("pw"), eye = document.getElementById("eye"), caps = document.getElementById("caps");
eye.onclick = () => { pw.type = pw.type === "password" ? "text" : "password"; eye.classList.toggle("on"); pw.focus(); };
document.addEventListener("keydown", e => { try { caps.style.display = e.getModifierState && e.getModifierState("CapsLock") ? "flex" : "none"; } catch (x) {} });
</script>{% endblock %}"""

DASHBOARD = r"""{% extends "layout.html" %}{% block main %}
{% set h = now.hour %}
<div class="hero">
 <div><h1>{{ 'Good morning' if h < 12 else ('Good afternoon' if h < 17 else 'Good evening') }}, {{ me.username|title }}</h1>
  <p class="sub">{{ '{:,}'.format(d.total) }} students on record{% if unread %} · <a href="{{ url_for('notifications') }}">{{ unread }} alert{{ '' if unread == 1 else 's' }} waiting</a>{% endif %}</p></div>
 <div class="row" style="margin-bottom:18px">
  <button type="button" class="btn ghost" onclick="dashCustomize()">{{ ic('grid', 16) }} Customize</button>
  {% if can('admin') %}<a class="btn" href="{{ url_for('add') }}">{{ ic('plus', 16) }} Add entries</a>{% endif %}</div>
</div>
{% if S.notice %}<div class="flash notice">{{ ic('megaphone') }}<span>{{ S.notice }}</span></div>{% endif %}
<div class="dash" id="dash">

{% if S.dash_quick == '1' %}<section class="w w-full" data-w="quick" data-name="Quick search"><form class="card qsearch" action="{{ url_for('search') }}">{{ ic('search', 22) }}
 <input name="q" placeholder="Name or GR number…" autofocus autocomplete="off"><button class="btn">Search {{ ic('arrow', 16) }}</button></form></section>{% endif %}

<section class="w w-full" data-w="recents" data-name="Recently opened" id="recents-w" hidden><div class="card" id="recents"><div class="ht"><div class="ti">{{ ic('history') }}</div><div><h3>Recently opened</h3><p>Students you looked at on this device.</p></div><button type="button" class="btn sm ghost end" id="rclear">Clear</button></div><div class="row" id="rlist" style="gap:6px"></div></div></section>

{% if top_alerts %}{% from 'alert_card.html' import card, script with context %}<section class="w w-full" data-w="alerts" data-name="Alerts that need attention"><div class="card nt-card"><div class="ht"><div class="ti nt-bell">{{ ic('bell') }}<span class="nt-ping"></span></div><div><h3>{{ unread }} alert{{ '' if unread == 1 else 's' }} need{{ 's' if unread == 1 else '' }} attention</h3><p>The newest warnings from the AI watchdog and security checks.</p></div><a class="btn sm ghost end" href="{{ url_for('notifications') }}">See all {{ ic('arrow', 14) }}</a></div>
 <div class="nt-feed compact"><section class="nt-group">{% for a in top_alerts %}{{ card(a, 2) }}{% endfor %}</section></div></div>{{ script() }}</section>{% endif %}

{% if S.dash_kpis == '1' %}<section class="w w-full" data-w="kpis" data-name="Key numbers"><div class="kpis">
 <a class="card kpi" href="{{ url_for('search') }}"><span class="kpi-ic">{{ ic('users') }}</span><b>{{ '{:,}'.format(d.total) }}</b><span>Students on record</span><small>{{ '{:,}'.format(d.studying) }} studying · {{ '{:,}'.format(d.left) }} left</small></a>
 <div class="card kpi"><span class="kpi-ic">{{ ic('layers') }}</span><b>{{ '{:,}'.format(d.studying) }}</b><span>Currently studying</span><small>no leaving date yet · {{ (100 * d.studying / d.total)|round|int if d.total else 0 }}% of all</small></div>
 <a class="card kpi" href="{{ url_for('add') if can('admin') else url_for('search') }}"><span class="kpi-ic">{{ ic('plus') }}</span><b>{{ '{:,}'.format(d.added_month) }}</b><span>Added this month</span><small>{{ '{:,}'.format(d.added_week) }} in the last 7 days</small></a>
 <div class="card kpi"><span class="kpi-ic">{{ ic('pulse') }}</span><b>{{ '{:,}'.format(d.edits_week) }}</b><span>Edits this week</span>
  <small>{% if d.edits_week > d.edits_prev %}<span class="up">▲ {{ d.edits_week - d.edits_prev }}</span>{% elif d.edits_week < d.edits_prev %}<span class="down">▼ {{ d.edits_prev - d.edits_week }}</span>{% else %}same{% endif %} vs the week before</small></div>
 <a class="card kpi {{ 'warnk' if d.health_bad }}" href="{{ url_for('health') if can('admin') else '#' }}"><span class="kpi-ic">{{ ic('shield') }}</span><b>{{ '{:,}'.format(d.health_bad) }}</b><span>Records to fix</span><small>{{ d.health_pct }}% of the register is perfect</small></a>
 <a class="card kpi {{ 'warnk' if unread }}" href="{{ url_for('notifications') }}"><span class="kpi-ic">{{ ic('bell') }}</span><b>{{ unread }}</b><span>Unread alerts</span><small>{{ 'all caught up' if not unread else 'tap to review' }}</small></a>
</div></section>{% endif %}

{% if S.dash_stats == '1' %}<section class="w w-full" data-w="stats" data-name="Totals by standard"><div class="grid g4" style="margin:0">
 {% for r in s.by_std[:3] %}<div class="card stat"><div class="si">{{ ic('layers') }}</div><b>{{ '{:,}'.format(r.n) }}</b><span>Admitted in Std {{ r.s }}</span></div>{% endfor %}
 <div class="card stat"><div class="si">{{ ic('map') }}</div><b>{{ '{:,}'.format(s.places) }}</b><span>Birth places</span></div>
</div></section>{% endif %}

{% if S.dash_health == '1' %}<section class="w w-third" data-w="health" data-name="Data health score"><div class="card hcard">
 <div class="ht"><div class="ti">{{ ic('shield') }}</div><div><h3>Data health</h3><p>How complete and correct the register is.</p></div></div>
 <div class="ring-wrap"><svg viewBox="0 0 100 100" class="ring"><circle cx="50" cy="50" r="40" class="ring-bg"/><circle cx="50" cy="50" r="40" class="ring-fg {{ 'good' if d.health_pct >= 98 else ('ok' if d.health_pct >= 90 else 'bad') }}" stroke-dasharray="{{ (251.33 * d.health_pct / 100)|round(2) }} 251.33"/></svg>
  <div class="ring-n"><b>{{ d.health_pct }}%</b><span>perfect</span></div></div>
 {% if d.health_top %}<div class="hlist">{% for k, l, n in d.health_top %}<a href="{{ url_for('health', show=k) if can('admin') else '#' }}"><span>{{ l }}</span><b>{{ '{:,}'.format(n) }}</b></a>{% endfor %}</div>
 {% if can('admin') %}<a class="btn sm ghost" style="margin-top:12px" href="{{ url_for('health') }}">{{ ic('arrow', 14) }} Fix records</a>{% endif %}{% else %}<p class="ok" style="text-align:center">✓ Every record is perfect.</p>{% endif %}
</div></section>{% endif %}

{% if S.dash_chart == '1' and s.years|length > 1 %}
{% set mx = s.years|map(attribute='n')|max %}{% set best = s.years|sort(attribute='n')|last %}{% set step = (s.years|length // 14) + 1 %}
<section class="w w-2third" data-w="chart" data-name="Admissions by year"><div class="card"><div class="ht"><div class="ti">{{ ic('layers') }}</div><div><h3>Admissions by year</h3><p>{{ s.years[0].y }}–{{ s.years[-1].y }} · busiest year {{ best.y }} with {{ '{:,}'.format(best.n) }} students. Tap a bar to see them.</p></div></div>
 <div class="chart" role="img" aria-label="Admissions by year">{% for r in s.years %}<a class="cb" href="{{ url_for('search', q='admitted ' ~ r.y) }}" data-tip="{{ r.y }} · {{ '{:,}'.format(r.n) }}" aria-label="{{ r.y }}: {{ r.n }} students"><b><i style="height:{{ [2, (100 * r.n / mx)|round(1)]|max }}%"></i></b><span>{{ r.y if loop.index0 % step == 0 else '' }}</span></a>{% endfor %}</div></div></section>{% endif %}

{% if S.dash_standards == '1' %}<section class="w w-half" data-w="standards" data-name="Students by standard"><div class="card"><div class="ht"><div class="ti">{{ ic('list') }}</div><div><h3>Students by standard</h3><p>Standard each student was admitted in. Tap to see them.</p></div></div>
 <div class="hbars">{% for r in d.by_std %}<a class="hb" href="{{ url_for('search', std=r.s) }}"><span class="hb-l">{{ r.s }}</span><span class="hb-t"><i style="width:{{ [0.5, (100 * r.n / d.std_max)|round(1)]|max }}%"></i></span><span class="hb-n">{{ '{:,}'.format(r.n) }}</span></a>{% endfor %}</div></div></section>{% endif %}

{% if S.dash_religion == '1' and d.religion %}<section class="w w-half" data-w="religion" data-name="Religion mix"><div class="card"><div class="ht"><div class="ti">{{ ic('palette') }}</div><div><h3>Religion mix</h3><p>As written in the register.</p></div></div>
 <div class="donut-wrap"><div class="donut-box"><svg viewBox="0 0 100 100" class="donut">{% for x in d.religion %}<circle cx="50" cy="50" r="40" stroke="{{ x.color }}" stroke-dasharray="{{ x.dash }}" stroke-dashoffset="{{ x.off }}"><title>{{ x.label }}: {{ x.n }}</title></circle>{% endfor %}</svg>
  <div class="donut-n"><b>{{ d.religion[0].pct|round|int }}%</b><span>{{ d.religion[0].label }}</span></div></div>
  <div class="legend">{% for x in d.religion %}<span><i style="background:{{ x.color }}"></i>{{ x.label }} <b>{{ '{:,}'.format(x.n) }}</b> <small>{{ x.pct }}%</small></span>{% endfor %}</div>
 </div></div></section>{% endif %}

{% if S.dash_places == '1' and d.places %}<section class="w w-third" data-w="places" data-name="Top birth places"><div class="card"><div class="ht"><div class="ti">{{ ic('map') }}</div><div><h3>Top birth places</h3><p>Where students were born.</p></div></div>
 {% for r in d.places %}<a class="pl" href="{{ url_for('search', q='from ' ~ r.p) }}"><span class="pl-r">{{ loop.index }}</span><span class="pl-n">{{ r.p }}</span><span class="pl-b"><i style="width:{{ (100 * r.n / d.place_max)|round }}%"></i></span><b>{{ '{:,}'.format(r.n) }}</b></a>{% endfor %}</div></section>{% endif %}

{% if S.dash_actions == '1' %}<section class="w w-third" data-w="actions" data-name="Quick actions"><div class="card"><div class="ht"><div class="ti">{{ ic('zap') }}</div><div><h3>Quick actions</h3><p>One tap to the things you do most.</p></div></div>
 <div class="qa">
  <a href="{{ url_for('search') }}">{{ ic('search', 22) }}<span>Search</span></a>
  {% if can('admin') %}<a href="{{ url_for('add') }}">{{ ic('plus', 22) }}<span>Add entries</span></a>
  <a href="{{ url_for('import_page') }}">{{ ic('fileup', 22) }}<span>Import Excel</span></a>
  <a href="{{ url_for('export_csv') }}">{{ ic('download', 22) }}<span>Export all</span></a>
  <a href="{{ url_for('health') }}">{{ ic('shield', 22) }}<span>Fix records</span></a>
  <a href="{{ url_for('insights') }}">{{ ic('sparkles', 22) }}<span>AI Insights</span></a>{% endif %}
  {% if can('master') %}<form method="post" action="{{ url_for('settings_backup') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button>{{ ic('save', 22) }}<span>Back up now</span></button></form>
  <a href="{{ url_for('usb_page') }}">{{ ic('usb', 22) }}<span>USB backup</span></a>
  <a href="{{ url_for('users') }}">{{ ic('users', 22) }}<span>Users</span></a>{% endif %}
  {% if not can('admin') %}<a href="{{ url_for('notifications') }}">{{ ic('bell', 22) }}<span>Alerts</span></a>
  <a href="{{ url_for('account') }}">{{ ic('user', 22) }}<span>My account</span></a>{% endif %}
 </div></div></section>{% endif %}

{% if S.dash_onthisday == '1' %}<section class="w w-third" data-w="onthisday" data-name="On this day"><div class="card otd"><div class="ht"><div class="ti">{{ ic('clock') }}</div><div><h3>On this day</h3><p>{{ d.today }} in the school's history.</p></div></div>
 {% if d.adm_today_n %}<p class="otd-big"><b>{{ '{:,}'.format(d.adm_today_n) }}</b> student{{ '' if d.adm_today_n == 1 else 's' }} joined the school on {{ d.today }}{% if d.first_year %}, the first in {{ d.first_year }}{% endif %}.</p>
 {% for r in d.adm_today %}<a class="otd-r" href="{{ url_for('edit', sid=r.id) }}"><span class="gr">{{ r.grno }}</span><span>{{ (r.firstname or '')|title }} {{ (r.surname or '')|title }}</span><small>{{ r.doa[-4:] }}</small></a>{% endfor %}
 {% else %}<p class="muted">Nobody was admitted on {{ d.today }} in any year.</p>{% endif %}
 {% if d.born_today_n %}<p class="muted small" style="margin:10px 0 0">🎂 {{ '{:,}'.format(d.born_today_n) }} student{{ '' if d.born_today_n == 1 else 's' }} in the register {{ 'was' if d.born_today_n == 1 else 'were' }} born on {{ d.today }}.</p>{% endif %}
</div></section>{% endif %}

{% if S.dash_recent == '1' %}<section class="w w-2third" data-w="recent" data-name="Recently added"><div class="card"><div class="ht"><div class="ti">{{ ic('clock') }}</div><div><h3>Recently added</h3><p>Newest records in the register.</p></div>{% if can('admin') %}<a class="btn sm ghost end" href="{{ url_for('add') }}">{{ ic('plus', 14) }} Add</a>{% endif %}</div>
  <div class="scroll"><table><thead><tr><th>GR No.</th><th>Name</th><th class="hide-m">Father</th><th>Std In</th><th class="hide-m">Admission</th></tr></thead><tbody>
  {% for r in s.recent %}<tr onclick="location='{{ url_for('edit', sid=r.id) }}'" style="cursor:pointer"><td class="gr">{{ r.grno }}</td><td>{{ r.firstname|title }} {{ r.surname|title }}</td><td class="hide-m">{{ r.lastname|title }}</td><td>{{ r.standard_in }}</td><td class="hide-m">{{ r.doa }}</td></tr>{% endfor %}
  </tbody></table></div></div></section>{% endif %}

{% if S.dash_surnames == '1' %}<section class="w w-third" data-w="surnames" data-name="Top surnames"><div class="card"><div class="ht"><div class="ti">{{ ic('pulse') }}</div><div><h3>Top surnames</h3><p>Tap one to see everyone.</p></div></div>
  {% set mx = s.surnames[0].n if s.surnames else 1 %}
  {% for r in s.surnames %}<a href="{{ url_for('search', q=r.s, mode='Surname') }}" style="text-decoration:none;color:inherit">
  <div class="row" style="justify-content:space-between"><span style="font-weight:560">{{ r.s|title }}</span><span class="muted mono">{{ '{:,}'.format(r.n) }}</span></div>
  <div class="bar"><i style="width:{{ (100*r.n/mx)|round }}%"></i></div></a>{% endfor %}
 </div></section>{% endif %}

{% if S.dash_status == '1' %}<section class="w w-half" data-w="status" data-name="System status"><div class="card"><div class="ht"><div class="ti">{{ ic('cpu') }}</div><div><h3>System status</h3><p>Is everything running and safe?</p></div>{% if can('master') %}<a class="btn sm ghost end" href="{{ url_for('services') }}">{{ ic('power', 14) }} Services</a>{% endif %}</div>
 <div class="kv"><span class="muted">App</span><b class="row" style="gap:8px"><span class="led on"></span>Running for {{ d.uptime }}</b></div>
 <div class="kv"><span class="muted">Online now</span><b class="row" style="gap:8px"><span class="led on"></span>{{ d.online }} {{ 'person' if d.online == 1 else 'people' }}</b></div>
 <div class="kv"><span class="muted">Laptop backup</span><b class="row" style="gap:8px"><span class="led {{ 'on' if d.last_backup else 'warn' }}"></span>{{ d.last_backup or 'none yet' }}</b></div>
 <div class="kv"><span class="muted">USB backup</span><b class="row" style="gap:8px"><span class="led {{ 'on' if d.usb_last else ('warn' if d.usb_on else '') }}"></span>{{ d.usb_last or ('never — plug in the drive' if d.usb_on else 'off') }}</b></div>
 {% if d.wifi %}<div class="kv"><span class="muted">Phones & PCs</span><b class="mono">{{ d.wifi }}</b></div>{% endif %}
</div></section>{% endif %}

{% if S.dash_activity == '1' and feed %}<section class="w w-half" data-w="activity" data-name="Latest activity"><div class="card"><div class="ht"><div class="ti">{{ ic('list') }}</div><div><h3>{{ 'Latest activity' if feed_full else 'My latest activity' }}</h3><p>What just happened in the app.</p></div><a class="btn sm ghost end" href="{{ url_for('logs') }}">All {{ ic('arrow', 14) }}</a></div>
 <div class="feedmini">{% for l in feed %}<div class="fm"><span class="fm-dot {{ term_class(l.action) }}"></span><div><b>{{ l.username }}</b> <span class="fm-a">{{ l.action|lower }}</span>{% if l.detail %} <span class="muted">— {{ l.detail|truncate(70) }}</span>{% endif %}<div class="muted small">{{ l.ts[11:16] }} · {{ l.ts[:10] }}</div></div></div>{% endfor %}</div>
</div></section>{% endif %}
</div>

<div class="dlg" id="dashdlg" onclick="if(event.target===this)this.classList.remove('open')"><div class="dlg-body" role="dialog" aria-label="Customize dashboard">
 <div class="ht"><div class="ti">{{ ic('grid') }}</div><div><h3>Customize your dashboard</h3><p>Show, hide and move the boxes. Only changes this device.{% if can('master') %} Choose what everyone can see in Settings → Dashboard.{% endif %}</p></div></div>
 <div id="dashlist" class="dlist"></div>
 <div class="row" style="justify-content:space-between;margin-top:16px"><button type="button" class="btn ghost" id="dashreset">{{ ic('refresh', 14) }} Reset</button>
  <button type="button" class="btn" onclick="document.getElementById('dashdlg').classList.remove('open')">Done</button></div>
</div></div>
<script>
(function(){
  const K = "smc_dash_" + {{ me.username|tojson }}, RK = "smc_recent_" + {{ me.username|tojson }}, EDIT = "{{ url_for('edit', sid=0) }}".replace(/0$/, "");
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const UP = {{ ic('arrow', 15)|string|tojson }};
  // recently opened students
  let a = []; try { a = JSON.parse(localStorage.getItem(RK) || "[]"); } catch (e) {}
  const rw = document.getElementById("recents-w");
  if (a.length) { rw.dataset.has = "1"; document.getElementById("rlist").innerHTML = a.map(x => `<a class="chip" href="${EDIT}${+x.id}"><span class="gr">${esc(x.gr)}</span> ${esc(x.name)}</a>`).join(""); }
  document.getElementById("rclear").onclick = () => { try { localStorage.removeItem(RK); } catch (e) {} rw.dataset.has = ""; apply(); };
  // layout: order + hidden, per device and person
  const box = document.getElementById("dash"), items = () => [...box.querySelectorAll(":scope > .w")];
  function load(){ try { return JSON.parse(localStorage.getItem(K) || "{}"); } catch (e) { return {}; } }
  function save(c){ try { localStorage.setItem(K, JSON.stringify(c)); } catch (e) {} }
  function apply(){
    const c = load(), order = c.order || [], hide = c.hidden || [];
    items().forEach((el, i) => {
      const w = el.dataset.w, k = order.indexOf(w);
      el.style.order = k >= 0 ? k : 100 + i;
      el.hidden = hide.includes(w) || (w === "recents" && !el.dataset.has);
    });
  }
  function list(){
    const c = load(), hide = c.hidden || [];
    const els = items().sort((x, y) => (+x.style.order) - (+y.style.order));
    document.getElementById("dashlist").innerHTML = els.map((el, i) => `<div class="dl" data-w="${el.dataset.w}">
      <label class="check"><input type="checkbox" class="sw" ${hide.includes(el.dataset.w) ? "" : "checked"}> ${esc(el.dataset.name)}</label>
      <span class="dl-b"><button type="button" class="ibtn" data-m="-1" ${i === 0 ? "disabled" : ""} aria-label="Move up"><span style="display:inline-flex;transform:rotate(-90deg)">${UP}</span></button>
      <button type="button" class="ibtn" data-m="1" ${i === els.length - 1 ? "disabled" : ""} aria-label="Move down"><span style="display:inline-flex;transform:rotate(90deg)">${UP}</span></button></span></div>`).join("");
  }
  function current(){ return [...document.querySelectorAll("#dashlist .dl")].map(x => x.dataset.w); }
  document.getElementById("dashlist").addEventListener("change", e => {
    const c = load(); c.order = current();
    c.hidden = [...document.querySelectorAll("#dashlist .dl")].filter(x => !x.querySelector("input").checked).map(x => x.dataset.w);
    save(c); apply();
  });
  document.getElementById("dashlist").addEventListener("click", e => {
    const b = e.target.closest("button[data-m]"); if (!b) return;
    const o = current(), w = b.closest(".dl").dataset.w, i = o.indexOf(w), j = i + (+b.dataset.m);
    if (j < 0 || j >= o.length) return; [o[i], o[j]] = [o[j], o[i]];
    const c = load(); c.order = o; save(c); apply(); list();
  });
  document.getElementById("dashreset").onclick = () => { try { localStorage.removeItem(K); } catch (e) {} apply(); list(); };
  window.dashCustomize = () => { list(); document.getElementById("dashdlg").classList.add("open"); };
  apply();
})();
</script>
{% endblock %}"""

ACCOUNT = r"""{% extends "layout.html" %}{% block main %}
<h1>My Account</h1>
<div class="grid g11">
<div class="card">
 <div class="row" style="gap:18px">{{ avatar(me, 'xl') }}<div><b style="font-size:20px">{{ me.username }}</b> <span class="badge {{ me.role }}">{{ roles[me.role] }}</span>
  <p class="muted" style="margin:6px 0 0">{{ role_help[me.role] }}</p></div></div>
 <form method="post" action="{{ url_for('account_photo') }}" enctype="multipart/form-data" style="margin-top:18px"><input type="hidden" name="csrf" value="{{ csrf }}">
  <p class="lbl" style="margin-top:0">Profile photo — shown in the menu, Users and Live Monitor</p>
  <div class="row"><input type="file" name="photo" accept="image/*" required style="flex:1;min-width:200px"><button class="btn sm">{{ ic('camera', 15) }} Upload</button>
  {% if has_photo %}<button class="btn sm ghost" name="remove" value="1" formnovalidate>{{ ic('trash', 15) }} Remove</button>{% endif %}</div>
 </form>
</div>
<div class="card">
 <div class="ht"><div class="ti">{{ ic('palette') }}</div><div><h3>Appearance on this device</h3><p>Only changes the phone or computer you're using now. “School default” follows the Master's Settings.</p></div></div>
 {% for key, label, opts in [
   ('style', 'Design style', [('default', 'School default'), ('md3', 'Material 3'), ('future', 'Futuristic')]),
   ('theme', 'Light or dark', [('default', 'School default'), ('light', 'Light'), ('dark', 'Dark'), ('auto', 'Auto')]),
   ('text', 'Text size', [('small', 'Small'), ('default', 'Default'), ('large', 'Large'), ('xl', 'Extra large')]),
   ('density', 'Spacing', [('default', 'School default'), ('comfortable', 'Comfortable'), ('compact', 'Compact')]),
   ('nav', 'Menu on computers', [('default', 'School default'), ('drawer', 'Full menu'), ('rail', 'Icons only')]),
   ('motion', 'Animations', [('default', 'On'), ('off', 'Off')])] %}
 <p class="lbl" style="{{ 'margin-top:0' if loop.first else '' }}">{{ label }}</p>
 <div class="tabs" data-pref="{{ key }}" style="max-width:100%;overflow-x:auto">{% for v, l in opts %}<button type="button" data-v="{{ v }}">{{ l }}</button>{% endfor %}</div>
 {% endfor %}
</div>
</div>
<div class="grid g11">
<form method="post" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('key') }}</div><div><h3>Change password</h3><p>At least 6 characters.</p></div></div>
 <div class="form" style="grid-template-columns:1fr">
 <label>Current password<input type="password" name="old" required autocomplete="current-password"></label>
 <label>New password<input type="password" name="new" minlength="6" required autocomplete="new-password"></label>
 <label>Confirm new password<input type="password" name="confirm" minlength="6" required autocomplete="new-password"></label>
 <button class="btn">Update password</button></div></form>
<form method="post" action="{{ url_for('account_email') }}" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('mail') }}</div><div><h3>Email alerts</h3><p>Get the alerts you're allowed to see by email, even when the app is closed.{% if S.email_on != '1' %} <b>(The Master hasn't switched email sending on yet.)</b>{% endif %}</p></div></div>
 <div class="form" style="grid-template-columns:1fr">
  <label>My email address<input name="email" type="email" value="{{ me.email or '' }}" placeholder="name@example.com" autocapitalize="none"></label>
  <label>Send me<select name="email_level">{% for v, l in email_levels %}<option value="{{ v }}" {{ 'selected' if (me.email_level or 'warning') == v }}>{{ l }}</option>{% endfor %}</select></label>
  <button class="btn">Save</button></div></form>
</div>
<a class="btn ghost" href="{{ url_for('logout') }}">{{ ic('logout', 16) }} Logout</a>
<script>
document.querySelectorAll(".tabs[data-pref]").forEach(box => {
  const key = box.dataset.pref;
  function mark(){ const p = smcGet(key); box.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.v === p)); }
  box.onclick = e => { const b = e.target.closest("button"); if (!b) return; smcPref(key, b.dataset.v); mark(); };
  mark();
});
</script>{% endblock %}"""

LOGS = r"""{% extends "layout.html" %}{% block main %}
<div class="hero"><div><h1>{{ 'Activity Logs' if full else 'My Activity' }}</h1>
 <p class="sub">{% if full %}Everything that happened in the GR Finder — who did what, when, and from which device.{% else %}Everything you did in the GR Finder. Other people's activity is only shown to Master and Administrative users.{% endif %}</p></div>
 <div class="row" style="margin-bottom:18px"><div class="tabs" id="vt"><button type="button" data-v="table">{{ ic('list', 15) }} Table</button><button type="button" data-v="console">{{ ic('terminal', 15) }} Console</button></div>
 <a class="btn ghost" href="{{ url_for('monitor') }}">{{ ic('radar', 16) }} Live</a></div></div>
<form class="card row">
 <input name="q" value="{{ q }}" placeholder="Search {{ 'user, IP, ' if full }}GR no., details…" style="flex:1;min-width:200px" autocomplete="off">
 <select name="action" onchange="this.form.submit()"><option value="">All actions</option>{% for a in actions %}<option {{ 'selected' if a==action }}>{{ a }}</option>{% endfor %}</select>
 {% if full %}<select name="user" onchange="this.form.submit()"><option value="">All users</option>{% for u in users %}<option {{ 'selected' if u==user }}>{{ u }}</option>{% endfor %}</select>{% endif %}
 <button class="btn">{{ ic('search', 16) }} Filter</button>
 <a class="btn ghost" href="{{ url_for('logs_csv', q=q, action=action, user=user) }}">{{ ic('download', 16) }} Export CSV</a>
</form>
<div class="card" id="v-table"><p class="muted" style="margin-top:0">{{ '{:,}'.format(total) }} entr{{ 'y' if total==1 else 'ies' }}{% if total > rows|length %} — showing newest {{ rows|length }}{% endif %}</p>
<div class="scroll wide"><table><thead><tr><th>Time</th><th>User</th>{% if full %}<th>IP address</th>{% endif %}<th>Device</th><th>Action</th><th>Details</th></tr></thead><tbody>
{% for l in rows %}<tr><td class="mono">{{ l.ts }}</td><td>{{ l.username }} {% if l.role %}<span class="badge {{ l.role }}">{{ roles.get(l.role, l.role) }}</span>{% endif %}</td>{% if full %}<td class="mono">{{ l.ip }}</td>{% endif %}<td class="muted">{{ l.device or '' }}</td>
 <td><span class="badge {{ 'off' if l.action in bad_actions else '' }}">{{ l.action }}</span></td><td style="white-space:normal;min-width:260px">{{ l.detail }}</td></tr>
{% else %}<tr><td colspan="6" class="muted">No activity found</td></tr>{% endfor %}</tbody></table></div>
<div class="cards">{% for l in rows %}<div class="scard"><div class="t"><span class="nm">{{ l.username }}</span><span class="badge {{ 'off' if l.action in bad_actions else '' }}">{{ l.action }}</span></div>
 <div class="d">{{ l.ts }}{% if full %} · {{ l.ip }}{% endif %}{% if l.detail %}<br>{{ l.detail }}{% endif %}</div></div>{% else %}<p class="muted">No activity found</p>{% endfor %}</div>
</div>
<div class="term" id="v-console" style="display:none"><div class="tbar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i><span>{{ me.username }}@gr-finder — activity log — {{ '{:,}'.format(total) }} entries</span></div><div class="body">
{% for l in rows|reverse %}<div class="ln"><span class="c-t">[{{ l.ts }}]</span> <span class="c-u">{{ l.username }}</span>{% if full and l.ip %}<span class="c-t">@</span><span class="c-ip">{{ l.ip }}</span>{% endif %} <span class="{{ term_class(l.action) }}">{{ l.action }}</span>{% if l.detail %} <span class="c-dim">— {{ l.detail }}</span>{% endif %}</div>
{% endfor %}<div class="ln"><span class="c-pr">❯</span> <span class="cursor"></span></div></div></div>
<script>
(function(){
  const vt = document.getElementById("vt"), K = "smc_logs_view";
  function show(v){ document.getElementById("v-table").style.display = v === "table" ? "" : "none"; const c = document.getElementById("v-console"); c.style.display = v === "console" ? "" : "none"; if (v === "console") c.scrollTop = c.scrollHeight;
    vt.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.v === v)); try { localStorage.setItem(K, v); } catch (e) {} }
  vt.onclick = e => { const b = e.target.closest("button"); if (b) show(b.dataset.v); };
  let v = "table"; try { v = localStorage.getItem(K) || "table"; } catch (e) {} show(v);
})();
</script>{% endblock %}"""

MONITOR = r"""{% extends "layout.html" %}{% block main %}
<div class="hero"><div><h1>Live Monitor</h1><p class="sub">{{ 'Who is online, what they are doing, and how the app is running — updated every 5 seconds.' if full else 'Who is online and your own activity, updated every 5 seconds.' }}</p></div>
 <div class="row" style="margin-bottom:18px"><span class="badge okb" id="live"><span class="live"></span> Live</span>
  <div class="tabs" id="vt"><button type="button" data-v="cards">{{ ic('grid', 15) }} Cards</button><button type="button" data-v="console">{{ ic('terminal', 15) }} Console</button></div>
  <button type="button" class="btn sm ghost" id="pause">Pause</button>
  <a class="btn sm ghost" href="{{ url_for('logs') }}">{{ ic('list', 15) }} {{ 'All logs' if full else 'My activity' }}</a></div></div>
<div id="alerts"></div>
<div class="grid g4" id="today"></div>
<div class="grid g2">
 <div class="card"><div class="ht"><div class="ti">{{ ic('users') }}</div><div><h3>Online now <span class="muted" id="oncount"></span></h3><p>Anyone active in the last 5 minutes.</p></div></div>
  <div class="scroll" style="max-height:340px"><table><thead><tr><th>User</th><th>Device</th>{% if full %}<th>IP address</th><th class="hide-m">Page</th>{% endif %}<th>Last seen</th>{% if is_master %}<th></th>{% endif %}</tr></thead><tbody id="online"></tbody></table></div></div>
 <div class="card"><div class="ht"><div class="ti">{{ ic('cpu') }}</div><div><h3>App status</h3><p>This laptop is the server.</p></div></div><div id="server"></div></div>
</div>
<div class="card" id="v-cards"><div class="ht"><div class="ti">{{ ic('zap') }}</div><div><h3>Live activity</h3><p>{{ 'Every action as it happens.' if full else 'Your own actions as they happen.' }}</p></div></div>
 <div class="scroll" style="max-height:520px"><table class="wide"><thead><tr><th>Time</th><th>User</th>{% if full %}<th>IP address</th>{% endif %}<th>Action</th><th>Details</th></tr></thead><tbody id="feed"></tbody></table>
 <div class="cards" id="feedm"></div></div></div>
<div id="v-console" style="display:none">
 <div class="term" id="term" style="margin-bottom:18px"><div class="tbar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i><span>{{ me.username }}@gr-finder — live activity</span></div><div class="body" id="tfeed"></div></div>
 {% if is_master %}<div class="ht"><div class="ti">{{ ic('terminal') }}</div><div><h3>Server console</h3><p>What the server itself prints (logs/app.log). Background checks are hidden unless you tick the box.</p></div>
  <label class="check end small"><input type="checkbox" id="noisy"> Show background requests</label></div>
 <div class="term" id="srvterm"><div class="tbar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i><span>python3 smc_gr_finder.py — app.log</span></div><div class="body" id="srvlog"></div></div>{% endif %}
</div>
<script>
const ROLES = {{ roles|tojson }}, BAD = {{ bad_actions|tojson }}, CSRF = {{ csrf|tojson }}, ME = {{ me.username|tojson }}, FULL = {{ full|tojson }}, MASTER = {{ is_master|tojson }};
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const ago = s => s < 60 ? Math.round(s) + "s ago" : s < 3600 ? Math.round(s/60) + "m ago" : Math.round(s/3600) + "h ago";
const badge = r => r ? `<span class="badge ${r}">${esc(ROLES[r] || r)}</span>` : "";
const tcls = a => BAD.includes(a) ? "c-bad" : a === "Login" ? "c-ok" : /added|import|Backup made|restored/i.test(a) ? "c-add" : /edit|change|merge|password/i.test(a) ? "c-ed" : "c-dim";
const av = o => o.avatar ? `<img class="av sm" src="${esc(o.avatar)}" alt="">` : `<span class="av sm" style="${esc(o.avstyle)}">${esc(o.username.slice(0, 2).toUpperCase())}</span>`;
let lastId = 0, paused = false, first = true, view = "cards";
async function tick(){
  if (paused) return;
  let d; try { d = await (await fetch("{{ url_for('api_monitor') }}")).json(); }
  catch (e) { const l = document.getElementById("live"); l.className = "badge off"; l.innerHTML = '<span class="live off"></span> Offline'; return; }
  const l = document.getElementById("live"); l.className = "badge okb"; l.innerHTML = '<span class="live"></span> Live';
  document.getElementById("alerts").innerHTML =
    d.alerts.map(a => `<div class="flash error">⚠ <span><b>${a.n} wrong passwords</b> in the last hour from <b>${esc(a.ip)}</b> (tried: ${esc(a.users)}) — last at ${esc(a.last.slice(11))}</span></div>`).join("") +
    d.blocked.map(a => `<div class="flash error">⛔ <span>Blocked device <b>${esc(a.ip)}</b> tried to open the app (${a.n}× today, last ${esc(a.last.slice(11))})</span></div>`).join("");
  const t = d.today;
  document.getElementById("today").innerHTML = (FULL ? [
    ["users", d.online.length, "Online now"], ["key", t["Login"] || 0, "Logins today"], ["alert", t["Login failed"] || 0, "Failed logins today"],
    ["plus", t["Students added"] || 0, "Add actions today"], ["pulse", t["Student edited"] || 0, "Edits today"], ["trash", t["Student deleted"] || 0, "Deletes today"]]
    : [["users", d.online.length, "Online now"], ["key", t["Login"] || 0, "My logins today"], ["pulse", Object.values(t).reduce((a, b) => a + b, 0), "My actions today"]])
    .map(([i, n, lab]) => `<div class="card stat"><div class="si">${ICON[i]}</div><b>${n}</b><span>${lab}</span></div>`).join("");
  document.getElementById("oncount").textContent = "(" + d.online.length + ")";
  document.getElementById("online").innerHTML = d.online.map(o => `<tr><td><span class="row" style="gap:8px;flex-wrap:nowrap">${av(o)}<b>${esc(o.username)}</b> ${badge(o.role)}</span></td><td>${esc(o.device)}</td>` +
     (FULL ? `<td class="mono">${esc(o.ip)}</td><td class="hide-m muted">${esc(o.page)}</td>` : "") + `<td>${ago(o.ago)}</td>` +
     (MASTER ? `<td>${o.username !== ME ? `<button class="btn sm red" onclick="kick('${esc(o.username)}')">Sign out</button>` : '<span class="muted">you</span>'}</td>` : "") + `</tr>`).join("")
     || `<tr><td colspan="6" class="muted">Nobody online</td></tr>`;
  const s = d.server;
  document.getElementById("server").innerHTML = s.rows.map(([k, v, led]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="row" style="gap:8px">${led ? `<span class="led ${led}"></span>` : ""}${esc(v)}</b></div>`).join("");
  const isNew = r => !first && r.id > lastId ? "new" : "";
  document.getElementById("feed").innerHTML = d.feed.map(r => `<tr class="${isNew(r)}"><td class="mono">${esc(r.ts.slice(11))}<br><span class="muted" style="font-size:12px">${esc(r.ts.slice(0,10))}</span></td><td>${esc(r.username)} ${badge(r.role)}</td>` +
     (FULL ? `<td class="mono">${esc(r.ip)}</td>` : "") + `<td><span class="badge ${BAD.includes(r.action) ? "off" : ""}">${esc(r.action)}</span></td><td style="white-space:normal;min-width:240px">${esc(r.detail)}</td></tr>`).join("")
     || `<tr><td colspan="5" class="muted">Nothing yet today</td></tr>`;
  document.getElementById("feedm").innerHTML = d.feed.map(r => `<div class="scard ${isNew(r)}"><div class="t"><span class="nm">${esc(r.username)}</span><span class="badge ${BAD.includes(r.action) ? "off" : ""}">${esc(r.action)}</span></div>
     <div class="d">${esc(r.ts)}${FULL ? " · " + esc(r.ip) : ""}${r.detail ? "<br>" + esc(r.detail) : ""}</div></div>`).join("");
  const tf = document.getElementById("tfeed"), stick = tf.parentElement.scrollTop + tf.parentElement.clientHeight >= tf.parentElement.scrollHeight - 30;
  tf.innerHTML = d.feed.slice().reverse().map(r => `<div class="ln ${isNew(r)}"><span class="c-t">[${esc(r.ts)}]</span> <span class="c-u">${esc(r.username)}</span>${FULL && r.ip ? `<span class="c-t">@</span><span class="c-ip">${esc(r.ip)}</span>` : ""} <span class="${tcls(r.action)}">${esc(r.action)}</span>${r.detail ? ` <span class="c-dim">— ${esc(r.detail)}</span>` : ""}</div>`).join("") + '<div class="ln"><span class="c-pr">❯</span> <span class="cursor"></span></div>';
  if (stick || first) tf.parentElement.scrollTop = tf.parentElement.scrollHeight;
  lastId = Math.max(lastId, ...d.feed.map(r => r.id), 0); first = false;
  if (MASTER && view === "console") serverLog();
}
async function serverLog(){
  let d; try { d = await (await fetch("{{ url_for('api_console') }}?all=" + (document.getElementById("noisy").checked ? 1 : 0))).json(); } catch (e) { return; }
  const box = document.getElementById("srvterm"), stick = box.scrollTop + box.clientHeight >= box.scrollHeight - 30;
  const col = l => / 5\d\d /.test(l) || /error|traceback|exception|failed/i.test(l) ? "c-bad" : / 4\d\d /.test(l) ? "c-ed" : /===/.test(l) ? "c-pr" : / 200 | 302 /.test(l) ? "c-ok" : "c-dim";
  document.getElementById("srvlog").innerHTML = (d.lines.length ? d.lines.map(l => `<div class="ln ${col(l)}">${esc(l)}</div>`).join("") : `<div class="ln c-dim">${esc(d.note || "Nothing logged yet.")}</div>`) + '<div class="ln"><span class="c-pr">❯</span> <span class="cursor"></span></div>';
  if (stick) box.scrollTop = box.scrollHeight;
}
async function kick(u){
  if (!confirm("Sign out " + u + " on all their devices?")) return;
  const f = new FormData(); f.append("csrf", CSRF);
  await fetch("{{ url_for('monitor_kick', name='__U__') }}".replace("__U__", encodeURIComponent(u)), {method: "POST", body: f});
  tick();
}
const ICON = {{ icons_js|tojson }};
const vt = document.getElementById("vt");
function show(v){ view = v; document.getElementById("v-cards").style.display = v === "cards" ? "" : "none"; document.getElementById("v-console").style.display = v === "console" ? "" : "none";
  vt.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.v === v)); try { localStorage.setItem("smc_mon_view", v); } catch (e) {}
  if (v === "console") { const tt = document.getElementById("term"); tt.scrollTop = tt.scrollHeight; if (MASTER) serverLog().then(() => { const b = document.getElementById("srvterm"); b.scrollTop = b.scrollHeight; }); } }
vt.onclick = e => { const b = e.target.closest("button"); if (b) show(b.dataset.v); };
if (MASTER) document.getElementById("noisy").onchange = serverLog;
try { show(localStorage.getItem("smc_mon_view") || "cards"); } catch (e) { show("cards"); }
document.getElementById("pause").onclick = e => { paused = !paused; e.target.textContent = paused ? "Resume" : "Pause"; if (!paused) tick(); };
tick(); setInterval(tick, 5000);
</script>{% endblock %}"""

SERVICES = r"""{% extends "layout.html" %}{% block main %}
<h1>Services</h1>
<p class="sub">Turn the GR Finder's background services on or off. Changes work straight away.</p>
<div class="card"><div class="row" style="justify-content:space-between;gap:18px">
 <div class="row" style="gap:18px;flex-wrap:nowrap"><div class="orb {{ '' if n_on == n_total else 'part' }}">{{ ic('power', 30) }}</div>
  <div><h3 style="margin:0;font-size:20px">{{ n_on }} of {{ n_total }} services on</h3>
  <p class="muted" style="margin:4px 0 0">Running for {{ uptime }} · on this laptop <span class="mono">http://127.0.0.1:{{ S.port }}</span>{% if S.lan_access == '1' %} · Wi-Fi <span class="mono">http://{{ ip }}:{{ S.port }}</span>{% endif %}</p></div></div>
 <div class="row">
  <form method="post" action="{{ url_for('services_all') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn" {{ 'disabled' if n_on == n_total }}>{{ ic('zap', 16) }} Turn on all services</button></form>
  <form method="post" action="{{ url_for('settings_restart') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn ghost" onclick="return confirm('Restart the app now? Everyone is back in about 5 seconds.')">{{ ic('refresh', 16) }} Restart</button></form>
  <form method="post" action="{{ url_for('services_stop') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn ghost" onclick="return confirm('Stop the GR Finder for everyone?\n\nStart it again with the SMC GR Finder button on your Desktop.')">{{ ic('stop', 16) }} Stop</button></form>
 </div></div></div>
<div class="grid g3">
{% for s in services %}<div class="card svc" id="svc-{{ s.key }}">
 <div class="row" style="justify-content:space-between;align-items:flex-start"><div class="ti">{{ ic(s.icon) }}</div>
  {% if s.toggle %}<form method="post" action="{{ url_for('services_set', name=s.key) }}"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="on" value="{{ '0' if s.on else '1' }}">
   <button class="sw-btn {{ 'on' if s.on }}" title="Turn {{ 'off' if s.on else 'on' }}" aria-label="Turn {{ s.name }} {{ 'off' if s.on else 'on' }}" {% if s.confirm %}onclick="return confirm({{ s.confirm|tojson }})"{% endif %}><i></i></button></form>{% endif %}</div>
 <h3>{{ s.name }}</h3>
 <div class="state"><span class="led {{ s.led }}"></span>{{ s.state }}</div>
 <p>{{ s.help }}</p>
 {% if s.actions %}<div class="foot">{% for ep, label, icon in s.actions %}{% if ep.startswith('/') or ep.startswith('#') %}<a class="btn sm ghost" href="{{ ep }}">{{ ic(icon, 14) }} {{ label }}</a>{% else %}<form method="post" action="{{ url_for(ep) }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn sm ghost">{{ ic(icon, 14) }} {{ label }}</button></form>{% endif %}{% endfor %}</div>{% endif %}
</div>{% endfor %}
</div>
<div class="card"><div class="ht"><div class="ti">{{ ic('monitor') }}</div><div><h3>The Desktop button</h3>
 <p>Double-click <b>SMC GR Finder</b> on your Mac's Desktop: if the app is off it starts all services and opens the app; if it's already running you can <b>Open</b>, <b>Restart</b> or <b>Stop</b> it. Keep the Terminal window it opens (you can minimise it).</p></div></div></div>
{% endblock %}"""

RESTORE = r"""{% extends "layout.html" %}{% block main %}
<h1>Restore a backup</h1>
<p class="sub">Check what's inside before anything is replaced.</p>
<div class="grid g11">
 <div class="card"><div class="ht"><div class="ti">{{ ic('database') }}</div><div><h3>{{ info.label }}</h3><p class="mono">{{ name }}</p></div></div>
  <div class="kv"><span class="muted">Made</span><b>{{ info.when }}</b></div>
  <div class="kv"><span class="muted">Students in this backup</span><b>{{ '{:,}'.format(info.students) }}</b></div>
  <div class="kv"><span class="muted">Students now</span><b>{{ '{:,}'.format(now_students) }}{% if info.students != now_students %} <span class="badge {{ 'warnb' if info.students < now_students else 'okb' }}">{{ '%+d'|format(info.students - now_students) }}</span>{% endif %}</b></div>
  <div class="kv"><span class="muted">Newest record in backup</span><b>{{ info.newest or '—' }}</b></div>
  <div class="kv"><span class="muted">Users in backup</span><b style="white-space:normal;text-align:right">{{ info.users|join(', ') if info.users else '—' }}</b></div>
  <div class="kv"><span class="muted">School name in backup</span><b>{{ info.school or '—' }}</b></div>
 </div>
 <form method="post" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
  <div class="ht"><div class="ti">{{ ic('history') }}</div><div><h3>What should be restored?</h3><p>Activity logs and alerts are never replaced.</p></div></div>
  <label class="opt"><input type="radio" name="scope" value="students" checked><div><b>Student records only</b><p>Replace the {{ '{:,}'.format(now_students) }} current students with the {{ '{:,}'.format(info.students) }} in this backup. Users, passwords and settings stay as they are.</p></div></label>
  <label class="opt" style="{{ '' if info.users else 'opacity:.5' }}"><input type="radio" name="scope" value="all" {{ '' if info.users else 'disabled' }}><div><b>Students, users and settings</b><p>Also bring back the user accounts, passwords and settings from the backup. The network settings (port, Wi-Fi access, allowed devices) stay as they are now. You may have to sign in again.</p></div></label>
  <p class="muted small">A backup of the current data is made first, so you can undo this restore from Settings → Backups.</p>
  <label class="check" style="margin:12px 0 16px"><input type="checkbox" required> I understand the current data will be replaced</label>
  <div class="row"><button class="btn red">{{ ic('history', 16) }} Restore now</button><a class="btn ghost" href="{{ url_for('settings') }}#backups">Cancel</a></div>
 </form>
</div>{% endblock %}"""

SETTINGS = r"""{% extends "layout.html" %}{% block main %}
<h1>Settings</h1>
<nav class="secnav">
 <a href="#look">{{ ic('palette', 15) }} Look</a><a href="#style">{{ ic('layout', 15) }} Style</a><a href="#login">{{ ic('image', 15) }} Login page</a><a href="#dash">{{ ic('layout', 15) }} Dashboard</a>
 <a href="#access">{{ ic('radar', 15) }} Logs access</a><a href="#network">{{ ic('wifi', 15) }} Network</a><a href="#alerts">{{ ic('bell', 15) }} Alerts & AI</a>
 <a href="#email">{{ ic('mail', 15) }} Email</a><a href="#backups">{{ ic('database', 15) }} Backups</a><a href="#danger">{{ ic('trash', 15) }} Wipe data</a><a href="#history">{{ ic('history', 15) }} History</a>
 <a href="{{ url_for('services') }}">{{ ic('power', 15) }} Services</a><a href="{{ url_for('users') }}">{{ ic('users', 15) }} Users</a>
</nav>
{% if hist %}<div class="card" style="padding:14px 18px"><div class="row" style="justify-content:space-between">
 <div class="row" style="flex-wrap:nowrap;min-width:0"><div class="ti">{{ ic('undo') }}</div><div style="min-width:0"><b>Last change:</b> {{ hist[0].what }}<div class="muted small">{{ hist[0].username }} · {{ hist[0].ts }}</div></div></div>
 <form method="post" action="{{ url_for('settings_undo') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn">{{ ic('undo', 16) }} Undo</button></form></div></div>{% endif %}

<form method="post" action="{{ url_for('settings_brand') }}" enctype="multipart/form-data" class="card" id="look"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('palette') }}</div><div><h3>School name, colour, logo & theme</h3><p>Shown everywhere in the app, on the login page and on the phone home-screen.</p></div></div>
 <div class="form">
  <label>School name<input name="school_name" value="{{ S.school_name }}" maxlength="40" required></label>
  <label>Subtitle<input name="subtitle" value="{{ S.subtitle }}" maxlength="40"></label>
 </div>
 <p class="lbl">Main colour <span class="muted" style="font-weight:400">— everything else (buttons, Material colours, dark theme) is made from it</span></p>
 <div class="colorbar">
  <label class="cpick" title="Pick any colour"><input type="color" name="color" id="color" value="{{ S.color }}"><span id="cdot" style="background:{{ S.color }}"></span></label>
  <input id="hex" value="{{ S.color }}" maxlength="7" spellcheck="false" autocomplete="off" aria-label="Colour code" class="mono">
  {% if S.logo %}<button type="button" class="btn sm ghost" onclick="fromImage('{{ url_for('logo', v=S.logo_ver) }}', this)">{{ ic('palette', 14) }} Colour from logo</button>{% endif %}
  {% if has_login_pic %}<button type="button" class="btn sm ghost" onclick="fromImage('{{ url_for('login_picture', v=S.login_pic_ver) }}', this)">{{ ic('image', 14) }} From login picture</button>{% endif %}
 </div>
 <div class="swatches">{% for c, n in presets %}<button type="button" class="swatch {{ 'on' if c == S.color }}" style="background:{{ c }}" title="{{ n }} {{ c }}" aria-label="{{ n }}" data-c="{{ c }}"></button>{% endfor %}</div>
 <script>
 (function(){
   const pick = document.getElementById("color"), hex = document.getElementById("hex"), dot = document.getElementById("cdot");
   function set(c, from){ c = c.toLowerCase(); if (from !== "pick") pick.value = c; if (from !== "hex") hex.value = c; dot.style.background = c;
     document.querySelectorAll(".swatch").forEach(b => b.classList.toggle("on", b.dataset.c === c)); }
   window.setColour = set;
   pick.oninput = () => set(pick.value, "pick");
   hex.oninput = () => { let v = hex.value.trim(); if (!v.startsWith("#")) v = "#" + v; if (/^#[0-9a-f]{6}$/i.test(v)) set(v, "hex"); };
   document.querySelector(".swatches").onclick = e => { const b = e.target.closest(".swatch"); if (b) set(b.dataset.c); };
   window.fromImage = function(url, btn){   // most common strong colour of a picture, darkened enough for white text
     const img = new Image(); img.onload = () => {
       const W = 80, H = Math.max(1, Math.round(80 * img.height / img.width)), cv = document.createElement("canvas"); cv.width = W; cv.height = H;
       const x = cv.getContext("2d"); x.drawImage(img, 0, 0, W, H); let d; try { d = x.getImageData(0, 0, W, H).data; } catch (e) { return; }
       const B = {};
       for (let i = 0; i < d.length; i += 4) {
         const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255; if (d[i + 3] < 200) continue;
         const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, c = mx - mn; if (!c) continue;
         const sat = c / (1 - Math.abs(2 * l - 1)); if (sat < .3 || l < .1 || l > .92) continue;
         let h = mx === r ? ((g - b) / c) % 6 : mx === g ? (b - r) / c + 2 : (r - g) / c + 4; h = (h * 60 + 360) % 360;
         const k = Math.round(h / 20) % 18, o = B[k] || (B[k] = {w: 0, h: 0, s: 0, l: 0}), w = sat;
         o.w += w; o.h += h * w; o.s += sat * w; o.l += l * w;
       }
       const best = Object.values(B).sort((a, b) => b.w - a.w)[0];
       if (!best) { btn.textContent = "No clear colour found"; return; }
       let h = best.h / best.w, sat = Math.min(.85, best.s / best.w), l = Math.min(.42, best.l / best.w);
       const f = n => { const k = (n + h / 30) % 12, a = sat * Math.min(l, 1 - l); return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))).toString(16).padStart(2, "0"); };
       set("#" + f(0) + f(8) + f(4));
     }; img.src = url;
   };
 })();
 </script>
 <p class="lbl">Theme for everyone (each person can still switch on their own device)</p>
 <div class="choices">
  {% for v, l, d in themes %}<label class="choice"><input type="radio" name="theme" value="{{ v }}" {{ 'checked' if (S.theme or 'light') == v }}>
   <span class="thp" style="background:{{ '#eef1f8' if v == 'light' else ('#05070f' if v == 'dark' else 'linear-gradient(90deg,#eef1f8 50%,#05070f 50%)') }}"><i style="background:{{ S.color }}"></i><i style="background:{{ '#fff' if v == 'light' else '#1e293b' }};height:85%"></i><i style="background:{{ '#cbd5e1' if v == 'light' else '#334155' }};height:45%"></i></span>
   {{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <p class="lbl">Logo (PNG, JPG, SVG or WebP, max 2 MB)</p>
 <div class="row">{% with cls='' %}{% include 'logo.html' %}{% endwith %}
  <input type="file" name="logo" accept="image/png,image/jpeg,image/svg+xml,image/webp">
  {% if S.logo %}<label class="check"><input type="checkbox" name="remove_logo"> Remove logo</label>{% endif %}</div>
 <div style="margin-top:18px"><button class="btn">{{ ic('save', 16) }} Save look</button></div>
</form>

<form method="post" action="{{ url_for('settings_style') }}" class="card" id="style"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('layout') }}</div><div><h3>Design style & layout</h3><p>The look everyone gets. Each person can still change the style, light/dark, text size, spacing and menu for their own device under My Account → Appearance.</p></div></div>
 <p class="lbl" style="margin-top:0">Design style</p>
 <div class="choices">
  {% for v, l, d in ui_styles %}<label class="choice"><input type="radio" name="ui_style" value="{{ v }}" {{ 'checked' if (S.ui_style or 'md3') == v }}>
   {% if v == 'md3' %}<span class="lp" style="background:{{ swatches.tonal[3] }};align-items:flex-end;padding:7px"><i style="flex:none;width:22px;height:100%;border-radius:6px;background:#fff"></i><i style="flex:1;height:60%;border-radius:10px;background:#fff"></i><i style="flex:none;width:18px;height:18px;border-radius:6px;background:{{ swatches.tonal[0] }}"></i></span>
   {% else %}<span class="lp" style="background:linear-gradient(135deg,#0b1020,#24205a);align-items:flex-end;padding:7px"><i style="flex:none;width:22px;height:100%;border-radius:6px;background:rgba(255,255,255,.12)"></i><i style="flex:1;height:60%;border-radius:10px;background:linear-gradient(135deg,{{ th.pb }},{{ th.p3b }})"></i></span>{% endif %}
   {{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <p class="lbl">Material 3 colours (made automatically from the main colour)</p>
 <div class="choices">
  {% for v, l, d in md_variants %}<label class="choice"><input type="radio" name="md_variant" value="{{ v }}" {{ 'checked' if (S.md_variant or 'tonal') == v }}>
   <span class="lp" style="padding:6px;gap:8px;align-items:center;justify-content:center">{% for c in swatches[v][:3] %}<i style="flex:none;width:34px;height:34px;background:{{ c }};border-radius:50%;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)"></i>{% endfor %}</span>
   {{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <p class="lbl">Corners</p>
 <div class="choices">
  {% for v, l, d, r in shapes %}<label class="choice"><input type="radio" name="shape" value="{{ v }}" {{ 'checked' if (S.shape or 'medium') == v }}>
   <span class="lp" style="align-items:center;justify-content:center;gap:8px"><i style="width:54px;height:34px;flex:none;border-radius:{{ r }}px;background:var(--line2)"></i><i style="width:40px;height:18px;flex:none;border-radius:{{ [r, 9]|min if v != 'sharp' else 4 }}px;background:var(--acc)"></i></span>
   {{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <div class="form" style="margin-top:16px">
  <label>Font<select name="font">{% for v, l in fonts %}<option value="{{ v }}" {{ 'selected' if (S.font or 'auto') == v }}>{{ l }}</option>{% endfor %}</select></label>
  <label>Spacing<select name="density">{% for v, l in densities %}<option value="{{ v }}" {{ 'selected' if (S.density or 'comfortable') == v }}>{{ l }}</option>{% endfor %}</select></label>
  <label>Menu on computers<select name="nav_style">{% for v, l in nav_styles %}<option value="{{ v }}" {{ 'selected' if (S.nav_style or 'drawer') == v }}>{{ l }}</option>{% endfor %}</select></label>
 </div>
 <div style="margin-top:18px"><button class="btn">{{ ic('save', 16) }} Save style</button></div>
</form>

<form method="post" action="{{ url_for('settings_login') }}" enctype="multipart/form-data" class="card" id="login"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('image') }}</div><div><h3>Login page</h3><p>Choose the layout, the words and the picture people see before they sign in.</p></div>
  <a class="btn sm ghost end" href="{{ url_for('login', preview=1) }}" target="_blank">{{ ic('eye', 14) }} Preview</a></div>
 <p class="lbl" style="margin-top:0">Layout</p>
 <div class="choices">
  {% for v, l, d in login_layouts %}<label class="choice"><input type="radio" name="login_layout" value="{{ v }}" {{ 'checked' if (S.login_layout or 'split') == v }}>
   <span class="lp">{% if v == 'split' %}<i style="flex:1"></i><i class="pic" style="flex:1.2"></i>{% elif v == 'left' %}<i class="pic" style="flex:1.2"></i><i style="flex:1"></i>{% elif v == 'full' %}<i class="pic" style="flex:1;position:relative;display:flex;justify-content:flex-end;padding:6px"><i style="width:40%;background:var(--solid);opacity:.9"></i></i>{% else %}<i style="flex:1;margin:4px 30%"></i>{% endif %}</span>
   {{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <div class="form" style="margin-top:16px">
  <label>Heading<input name="login_title" value="{{ S.login_title }}" maxlength="60" required></label>
  <label>Welcome text<input name="login_text" value="{{ S.login_text }}" maxlength="160"></label>
  <label>Big message on the picture<input name="login_headline" value="{{ S.login_headline }}" maxlength="140" placeholder="Leave empty for none"></label>
  <label>Small line under it (e.g. a name)<input name="login_caption" value="{{ S.login_caption }}" maxlength="80" placeholder="e.g. — Principal, SMC School"></label>
 </div>
 <label class="check" style="margin-top:14px"><input type="checkbox" name="login_features" {{ 'checked' if S.login_features == '1' }}> Show feature badges (Instant GR search · AI-checked records · Live alerts · Daily backups)</label>
 <p class="lbl">Picture</p>
 <div class="picgrid">
  <div>
   <div class="pic-drop {{ 'has' if has_login_pic }}" id="drop" style="--pos:{{ S.login_pic_pos or 'center' }};--shade:{{ (S.login_pic_shade or '45')|int / 100 }}">
    <div class="lg-pic fx-{{ S.login_pic_fx or 'none' }}" id="picprev" {% if has_login_pic %}style="background-image:url('{{ url_for('login_picture', v=S.login_pic_ver) }}')"{% endif %}></div>
    <div class="shade"></div>
    <div class="pic-hint">{{ ic('upload', 26) }}<b id="pichint">{{ 'Drop a new photo here, or click to change' if has_login_pic else 'Drop a school photo here, or click to choose' }}</b><span>JPG, PNG, WebP or iPhone photo · up to 15 MB · big photos are made smaller</span></div>
    <input type="file" name="picture" id="picfile" accept="image/*" aria-label="Choose a login picture">
   </div>
   {% if has_login_pic %}<label class="check" style="margin-top:10px"><input type="checkbox" name="remove_picture" id="rmpic"> Remove the picture and use built-in artwork</label>{% endif %}
  </div>
  <div>
   <p class="lbl" style="margin-top:0">Effect — re-colour the picture</p>
   <div class="fxgrid">{% for v, l in pic_effects %}<label class="fxc"><input type="radio" name="login_pic_fx" value="{{ v }}" {{ 'checked' if (S.login_pic_fx or 'none') == v }}>
     <span class="fxs lg-pic fx-{{ v }}" {% if has_login_pic %}style="background-image:url('{{ url_for('login_picture', v=S.login_pic_ver) }}')"{% endif %}></span>{{ l }}</label>{% endfor %}</div>
   <div class="form" style="margin-top:14px;grid-template-columns:1fr 1fr">
    <label>Keep in view<select name="login_pic_pos" id="picpos">{% for v, l in pic_positions %}<option value="{{ v }}" {{ 'selected' if (S.login_pic_pos or 'center') == v }}>{{ l }}</option>{% endfor %}</select></label>
    <label>Darken under the text <span id="shadev">{{ S.login_pic_shade or '45' }}%</span><input type="range" name="login_pic_shade" id="shade" min="0" max="80" step="5" value="{{ S.login_pic_shade or '45' }}" style="padding:0;border:0;box-shadow:none"></label>
   </div>
  </div>
 </div>
 <p class="lbl">Artwork when there is no picture</p>
 <div class="choices">
  {% for v, l, d in login_arts %}<label class="choice"><input type="radio" name="login_art" value="{{ v }}" {{ 'checked' if (S.login_art or 'school') == v }}>
   <span class="art-mini">{% include 'art_' ~ v ~ '.html' %}</span>{{ l }}<small>{{ d }}</small></label>{% endfor %}
 </div>
 <script>
 (function(){
   const drop = document.getElementById("drop"), file = document.getElementById("picfile"), prev = document.getElementById("picprev");
   file.onchange = () => { const f = file.files[0]; if (!f) return; const u = URL.createObjectURL(f);
     prev.style.backgroundImage = "url('" + u + "')"; document.querySelectorAll(".fxs").forEach(x => x.style.backgroundImage = "url('" + u + "')");
     drop.classList.add("has"); document.getElementById("pichint").textContent = f.name + " — press Save to use it"; const rm = document.getElementById("rmpic"); if (rm) rm.checked = false; };
   ["dragenter", "dragover"].forEach(ev => drop.addEventListener(ev, () => drop.classList.add("over")));
   ["dragleave", "drop"].forEach(ev => drop.addEventListener(ev, () => drop.classList.remove("over")));
   document.querySelectorAll("input[name=login_pic_fx]").forEach(r => r.onchange = () => prev.className = "lg-pic fx-" + r.value);
   document.getElementById("picpos").onchange = e => drop.style.setProperty("--pos", e.target.value);
   const sh = document.getElementById("shade"); sh.oninput = () => { drop.style.setProperty("--shade", sh.value / 100); document.getElementById("shadev").textContent = sh.value + "%"; };
 })();
 </script>
 <div style="margin-top:18px"><button class="btn">{{ ic('save', 16) }} Save login page</button></div>
</form>

<form method="post" action="{{ url_for('settings_dashboard') }}" class="card" id="dash"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('layout') }}</div><div><h3>Dashboard</h3><p>What everyone sees on the home page.</p></div></div>
 <div class="form" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">
  {% for k, l in dash_widgets %}
  <label class="check"><input type="checkbox" name="{{ k }}" {{ 'checked' if S[k]=='1' }}> {{ l }}</label>{% endfor %}
 </div>
 <label style="display:flex;flex-direction:column;gap:6px;margin-top:16px" class="muted small">Notice shown to everyone on the dashboard (leave empty for none)
  <textarea name="notice" rows="2" maxlength="300">{{ S.notice }}</textarea></label>
 <div style="margin-top:16px"><button class="btn">{{ ic('save', 16) }} Save dashboard</button></div>
</form>

<form method="post" action="{{ url_for('settings_access') }}" class="card" id="access"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('radar') }}</div><div><h3>Logs & Live Monitor access</h3><p>Who can open Activity Logs and the Live Monitor.</p></div></div>
 {% for v, l, d in logs_choices %}<label class="opt"><input type="radio" name="logs_access" value="{{ v }}" {{ 'checked' if S.logs_access == v }}><div><b>{{ l }}</b><p>{{ d }}</p></div></label>{% endfor %}
 <button class="btn">{{ ic('save', 16) }} Save access</button>
</form>

<form method="post" action="{{ url_for('settings_network') }}" class="card" id="network"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('wifi') }}</div><div><h3>IP & network</h3><p>This laptop's Wi-Fi address: <b class="mono">{{ ip }}</b> · your device: <span class="mono">{{ request.remote_addr }}</span></p></div></div>
 <p style="margin-top:0">{% if S.lan_access == '1' %}Open on phones / PCs: <b class="gr">http://{{ ip }}:{{ S.port }}</b>{% else %}<span class="muted">Other devices are blocked — only this laptop can open it.</span>{% endif %}</p>
 <div class="form">
  <label class="check"><input type="checkbox" name="lan_access" {{ 'checked' if S.lan_access=='1' }}> Allow phones / other computers on the Wi-Fi</label>
  <label>Port (1024–65535)<input name="port" type="number" min="1024" max="65535" value="{{ S.port }}" required></label>
 </div>
 <label style="display:flex;flex-direction:column;gap:6px;margin-top:16px" class="muted small">Only allow these devices (optional — one per line). Empty = any device on the Wi-Fi.
  Examples: <span><code>192.168.0.25</code> one device · <code>192.168.0.*</code> · <code>192.168.0.0/24</code>. This laptop is always allowed.</span>
  <textarea name="ip_allow" rows="3" placeholder="e.g. 192.168.0.*">{{ S.ip_allow }}</textarea></label>
 <p class="muted small">Changing "Allow other devices" or the port restarts the app (about 3 seconds).</p>
 <div class="row"><button class="btn">{{ ic('save', 16) }} Save network</button>
  <button class="btn ghost" formaction="{{ url_for('settings_restart') }}" onclick="return confirm('Restart the app now?')">{{ ic('refresh', 16) }} Restart app</button></div>
</form>

<form method="post" action="{{ url_for('settings_alerts') }}" class="card" id="alerts"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('sparkles') }}</div><div><h3>Alerts & AI</h3><p>Choose who is notified for each kind of alert. Alerts appear in the bell, pop up on screen for everyone signed in, and show on the dashboard.</p></div></div>
 <div class="scroll" style="max-height:none"><table><thead><tr><th>Alert</th><th>Who gets it</th></tr></thead><tbody>
 {% for k, label, default, sev in alert_kinds %}<tr><td style="white-space:normal"><span class="badge {{ 'off' if sev == 'critical' else ('warnb' if sev == 'warning' else 'admin') }}">{{ sev|capitalize }}</span> {{ label }}</td>
  <td><select name="a_{{ k }}">{% for v, l in audiences %}<option value="{{ v }}" {{ 'selected' if alert_cfg[k] == v }}>{{ l }}</option>{% endfor %}</select></td></tr>{% endfor %}
 </tbody></table></div>
 <div class="form" style="margin-top:16px">
  <label>AI sensitivity<select name="ai_sensitivity">{% for v, l in [('low','Low — only very clear problems'),('normal','Normal (recommended)'),('high','High — flag more, may include false alarms')] %}<option value="{{ v }}" {{ 'selected' if S.ai_sensitivity == v }}>{{ l }}</option>{% endfor %}</select></label>
  <label class="check"><input type="checkbox" name="notify_mac" {{ 'checked' if S.notify_mac == '1' }}> Also show warnings as Mac notifications on this laptop (with sound)</label>
 </div>
 <div class="row" style="margin-top:16px"><button class="btn">{{ ic('save', 16) }} Save alerts</button>
  <button class="btn ghost" formaction="{{ url_for('settings_test_alert') }}">{{ ic('bell', 16) }} Send a test alert to everyone</button></div>
</form>

<form method="post" action="{{ url_for('settings_email') }}" class="card" id="email"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('mail') }}</div><div><h3>Email alerts</h3><p>Alerts are also emailed — so people are told even when the app is closed. Each person needs an email address (set it in <a href="{{ url_for('users') }}">Users</a>, or each person under My Account). Alerts that happen close together arrive as one email.</p></div></div>
 <label class="check"><input type="checkbox" name="email_on" {{ 'checked' if S.email_on == '1' }}> <b>Send alerts by email</b></label>
 <div class="row" style="margin:14px 0 6px"><span class="muted small">Quick setup:</span>
  {% for n, h, p, s in [('Gmail','smtp.gmail.com',465,'ssl'),('Outlook / Hotmail','smtp.office365.com',587,'starttls'),('Yahoo','smtp.mail.yahoo.com',465,'ssl'),('Zoho','smtp.zoho.in',465,'ssl')] %}
  <button type="button" class="btn sm ghost" onclick="smtp('{{ h }}',{{ p }},'{{ s }}')">{{ n }}</button>{% endfor %}</div>
 <div class="form">
  <label>Email server (SMTP)<input name="smtp_host" id="smtp_host" value="{{ S.smtp_host }}" placeholder="smtp.gmail.com" autocapitalize="none"></label>
  <label>Port<input name="smtp_port" id="smtp_port" type="number" value="{{ S.smtp_port }}"></label>
  <label>Security<select name="smtp_security" id="smtp_security">{% for v, l in [('ssl','SSL (port 465)'),('starttls','STARTTLS (port 587)'),('none','None')] %}<option value="{{ v }}" {{ 'selected' if S.smtp_security == v }}>{{ l }}</option>{% endfor %}</select></label>
  <label>School email account<input name="smtp_user" value="{{ S.smtp_user }}" placeholder="school.office@gmail.com" autocapitalize="none" autocomplete="off"></label>
  <label>Password / App Password<input type="password" name="smtp_password" placeholder="{{ '•••••••• saved — leave empty to keep' if has_smtp_pw else 'Gmail: use an App Password' }}" autocomplete="new-password"></label>
  <label>Send from (optional)<input name="smtp_from" value="{{ S.smtp_from }}" placeholder="same as the account" autocapitalize="none"></label>
  <label>Link address used in emails<input name="app_url" value="{{ S.app_url }}" placeholder="{{ default_url }}" autocapitalize="none"></label>
 </div>
 <p class="muted small"><b>Gmail:</b> turn on 2-Step Verification for the school Google account, then create an <b>App Password</b> (Google Account → Security → App passwords) and paste it above — the normal Gmail password won't work. The password is kept only on this laptop, inside the GR Finder database and its backups.</p>
 {% if S.email_status %}<p style="margin:8px 0">Last sending: <b>{{ S.email_status }}</b></p>{% endif %}
 <p class="muted small">Getting emails: {% for u in email_users %}<span class="badge {{ u.role }}" style="margin:1px">{{ u.username }} · {{ dict(email_levels)[u.email_level or 'warning'] }}</span>{% else %}nobody yet — add email addresses in Users.{% endfor %}</p>
 <div class="row"><button class="btn" name="action" value="save">{{ ic('save', 16) }} Save email settings</button>
  <input name="test_to" type="email" placeholder="Send a test to…" value="{{ me.email or S.smtp_user }}" style="min-width:220px">
  <button class="btn ghost" name="action" value="test">{{ ic('mail', 16) }} Save & send test email</button></div>
</form>
<script>function smtp(h, p, s){ document.getElementById("smtp_host").value = h; document.getElementById("smtp_port").value = p; document.getElementById("smtp_security").value = s; }</script>

<div class="card" id="backups">
 <div class="ht"><div class="ti">{{ ic('database') }}</div><div><h3>Backups & restore</h3><p>A full copy of all students, users and settings is saved <b>every day</b>, <b>before every import</b> and <b>before every restore</b> (newest 40 kept) in the <b>backups</b> folder next to the program.</p></div></div>
 <div class="row" style="justify-content:space-between">
  <form method="post" action="{{ url_for('settings_backup') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn">{{ ic('save', 16) }} Back up now</button></form>
  <form method="post" action="{{ url_for('restore_upload') }}" enctype="multipart/form-data" class="row"><input type="hidden" name="csrf" value="{{ csrf }}">
   <input type="file" name="file" accept=".db,.sqlite,.sqlite3,.bak,application/octet-stream" required style="max-width:270px">
   <button class="btn ghost">{{ ic('upload', 16) }} Restore from a file…</button></form>
 </div>
 {% if backups %}<div class="scroll" style="max-height:360px;margin-top:16px"><table><thead><tr><th>Backup</th><th>Made</th><th>Size</th><th></th></tr></thead><tbody>
 {% for b in backups %}<tr><td><span class="badge {{ b.cls }}">{{ b.label }}</span> <span class="muted small mono hide-m">{{ b.name }}</span></td><td>{{ b.when }}</td><td>{{ b.size }}</td>
  <td><div class="row" style="flex-wrap:nowrap;gap:6px"><a class="btn sm ghost" href="{{ url_for('download_backup', name=b.name) }}">{{ ic('download', 14) }} Download</a><a class="btn sm" href="{{ url_for('restore_check', name=b.name) }}">{{ ic('history', 14) }} Restore…</a></div></td></tr>{% endfor %}
 </tbody></table></div>{% endif %}
</div>

<div class="card danger" id="danger">
 <div class="ht"><div class="ti">{{ ic('trash') }}</div><div><h3>Wipe all data</h3><p>Removes <b>every student record, the activity log and all alerts</b>. Users, passwords, settings, pictures and the backups folder are kept. Everything can be recovered for <b>30 minutes</b> with <b>Recover Data</b>; after that it is deleted for good.</p></div></div>
 {% if has_wipe_pw and not wipe_open %}
 <div class="wipe-lock">
  <div class="row" style="gap:10px;margin-bottom:12px"><span class="badge off">{{ ic('lock', 13) }} Locked</span><span class="muted">Enter the wipe password to open this section.</span></div>
  <form method="post" action="{{ url_for('wipe_open') }}" class="row" autocomplete="off" style="gap:10px;flex-wrap:wrap"><input type="hidden" name="csrf" value="{{ csrf }}">
   <input type="password" name="password" required placeholder="Wipe password" autocomplete="off" aria-label="Wipe password" style="flex:1;min-width:220px;max-width:340px">
   <button class="btn">{{ ic('lock', 16) }} Open</button></form>
  <details style="margin-top:14px"><summary class="muted small">Forgot the wipe password?</summary>
  <form method="post" action="{{ url_for('wipe_password') }}" autocomplete="off" style="margin-top:10px"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="forgot" value="1">
   <p class="muted small" style="margin:0 0 8px">Set a new one with your Master login password. For safety, Wipe All Data is then locked for 24 hours.</p>
   <div class="form">
    <label>Your Master login password<input type="password" name="master_password" required autocomplete="current-password"></label>
    <label>New wipe password (8+ characters)<input type="password" name="new" minlength="8" required autocomplete="new-password"></label>
    <label>New wipe password again<input type="password" name="new2" minlength="8" required autocomplete="new-password"></label>
   </div>
   <button class="btn ghost" style="margin-top:10px">{{ ic('key', 16) }} Reset wipe password</button>
  </form></details>
 </div>
 {% else %}
 {% if has_wipe_pw %}<div class="row" style="justify-content:space-between;gap:10px;margin:-4px 0 14px;flex-wrap:wrap"><span class="badge okb">{{ ic('lock', 13) }} Open for {{ wipe_open_min }} min</span>
  <form method="post" action="{{ url_for('wipe_lock') }}" style="margin:0"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn sm ghost">{{ ic('lock', 14) }} Lock now</button></form></div>{% endif %}
 <div class="row" style="justify-content:space-between;flex-wrap:wrap;gap:12px">
  <div style="flex:1;min-width:220px">{% if wipe %}<span class="badge warnb">Wipe waiting</span> Use <b>Recover Data</b> at the top of the page.
   {% elif not has_wipe_pw %}<span class="badge off">No wipe password</span> Set a separate wipe password below first.
   {% elif wipe_hold %}<span class="badge warnb">Locked</span> Locked until {{ wipe_hold }} because the wipe password was reset.
   {% else %}<span class="badge okb">Ready</span> <span class="muted">Needs a second sign-in with the wipe password.</span>{% endif %}</div>
  <button type="button" class="btn red" {{ 'disabled' if wipe or not has_wipe_pw or wipe_hold }} onclick="document.getElementById('wipedlg').classList.add('open');setTimeout(function(){document.getElementById('wpw').focus()},60)">{{ ic('trash', 16) }} Wipe All Data…</button>
 </div>
 <details style="margin-top:14px"{{ ' open' if not has_wipe_pw }}><summary><b>{{ 'Change the wipe password' if has_wipe_pw else 'Set the wipe password' }}</b> <span class="muted small">— a second password, different from the Master login password</span></summary>
 <form method="post" action="{{ url_for('wipe_password') }}" autocomplete="off" style="margin-top:10px"><input type="hidden" name="csrf" value="{{ csrf }}">
  <div class="form">
   <label>Your Master login password<input type="password" name="master_password" required autocomplete="current-password"></label>
   {% if has_wipe_pw %}<label>Current wipe password<input type="password" name="old" id="oldwp" autocomplete="off"></label>{% endif %}
   <label>New wipe password (8+ characters)<input type="password" name="new" minlength="8" required autocomplete="new-password"></label>
   <label>New wipe password again<input type="password" name="new2" minlength="8" required autocomplete="new-password"></label>
  </div>
  {% if has_wipe_pw %}<label class="check" style="margin:10px 0"><input type="checkbox" name="forgot" value="1" onchange="document.getElementById('oldwp').disabled=this.checked"> I forgot the wipe password (Wipe All Data is then locked for 24 hours)</label>{% endif %}
  <button class="btn" style="margin-top:10px">{{ ic('lock', 16) }} Save wipe password</button>
 </form></details>
 {% endif %}
</div>
<div class="dlg" id="wipedlg" onclick="if(event.target===this)this.classList.remove('open')"><div class="dlg-body" role="dialog" aria-label="Second sign-in to wipe all data">
 <form method="post" action="{{ url_for('wipe_all_data') }}" autocomplete="off"><input type="hidden" name="csrf" value="{{ csrf }}">
  <div class="ht"><div class="ti red">{{ ic('lock') }}</div><div><h3>Sign in again to wipe</h3><p>Enter the separate <b>wipe password</b>, not your normal Master password.</p></div></div>
  <div class="form" style="grid-template-columns:1fr">
   <label>Username<input name="username" value="{{ me.username }}" readonly></label>
   <label>Wipe password<input type="password" name="wipe_password" id="wpw" required autocomplete="off"></label>
  </div>
  <label class="check" style="margin:14px 0"><input type="checkbox" name="understand" value="1" required> I understand that all {{ '{:,}'.format(student_count) }} student records, the activity log and alerts will be removed. They can be recovered for 30 minutes only.</label>
  <div class="row" style="justify-content:flex-end;gap:8px"><button type="button" class="btn ghost" onclick="document.getElementById('wipedlg').classList.remove('open')">Cancel</button><button class="btn red">{{ ic('trash', 16) }} Wipe All Data</button></div>
 </form></div></div>

<div class="card" id="history">
 <div class="ht"><div class="ti">{{ ic('history') }}</div><div><h3>Settings history</h3><p>Every settings change is remembered. Go back to how things were before any change — going back is remembered too, so it can be undone as well.</p></div></div>
 {% if hist %}<div class="scroll" style="max-height:420px"><table><thead><tr><th>When</th><th>Who</th><th>Change</th><th></th></tr></thead><tbody>
 {% for h in hist %}<tr><td class="mono small">{{ h.ts }}</td><td>{{ h.username }}</td><td style="white-space:normal;min-width:260px">{{ h.what }}<div class="muted small">Changed: {{ h['keys'] }}</div></td>
  <td><form method="post" action="{{ url_for('settings_revert', hid=h.id) }}" onsubmit="return confirm('Put the settings back to how they were before this change?{{ ' (Later changes are undone too.)' if not loop.first }}')"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn sm ghost">{{ ic('undo', 14) }} {{ 'Undo' if loop.first else 'Go back to before this' }}</button></form></td></tr>{% endfor %}
 </tbody></table></div>{% else %}<p class="muted" style="margin:0">No settings changes yet — from now on every change can be undone here.</p>{% endif %}
</div>

<div class="card"><div class="ht"><div class="ti">{{ ic('lock') }}</div><div><h3>Recent logins</h3><p>Successful and failed sign-ins.</p></div><a class="btn sm ghost end" href="{{ url_for('logs') }}">{{ ic('list', 14) }} All activity logs</a></div>
 <div class="scroll" style="max-height:340px"><table><thead><tr><th>Time</th><th>User</th><th>IP address</th><th>Result</th></tr></thead><tbody>
 {% for l in log %}<tr><td class="mono small">{{ l.ts }}</td><td>{{ l.username }}</td><td class="mono">{{ l.ip }}</td><td>{% if l.action == 'Login' %}<span class="badge okb">OK</span>{% else %}<span class="badge off">{{ l.detail or 'Failed' }}</span>{% endif %}</td></tr>
 {% else %}<tr><td colspan="4" class="muted">No logins yet</td></tr>{% endfor %}
 </tbody></table></div></div>
{% endblock %}"""

ALERT_CARD = r"""{% macro card(a, lim=3) %}
<article class="nt sev-{{ a.sev }} {{ '' if a.seen else 'unread' }}" data-sev="{{ a.sev }}" data-id="{{ a.id }}">
 <div class="nt-ic">{{ ic(a.icon, 20) }}</div>
 <div class="nt-main">
  <div class="nt-meta"><span class="nt-sev">{{ a.sev_label }}</span><span class="nt-kind">{{ a.label }}</span>
   <span class="nt-time" title="{{ a.ts }}">{{ a.when }}</span>{% if not a.seen %}<span class="nt-dot" title="Unread"></span>{% endif %}</div>
  <h4 class="nt-title">{{ a.title }}</h4>
  {% if a.lead %}<p class="nt-lead">{{ a.lead }}</p>{% endif %}
  {% if a.rows %}<ul class="nt-items">{% for it in a.rows %}<li {{ 'hidden' if loop.index > lim }}>
   {% if it.gr %}<span class="nt-gr">GR {{ it.gr }}</span><b>{{ it.name }}</b>{% elif it.head %}<b>{{ it.head }}</b>{% endif %}<span class="nt-d">{{ it.detail }}</span></li>{% endfor %}</ul>{% endif %}
  {% if a.rows|length > lim or a.more %}<div class="nt-foot">
   {% if a.rows|length > lim %}<button type="button" class="nt-more" onclick="ntMore(this)">{{ ic('plus', 14) }} Show {{ a.rows|length - lim }} more</button>{% endif %}
   {% if a.more %}<a class="nt-link" href="{{ url_for('notification_open', nid=a.id) }}">+{{ '{:,}'.format(a.more) }} more in AI Insights {{ ic('arrow', 14) }}</a>{% endif %}</div>{% endif %}
  <div class="nt-acts">
   {% if a.link %}<a class="btn sm" href="{{ url_for('notification_open', nid=a.id) }}">{{ ic('arrow', 14) }} Open</a>{% endif %}
   {% if not a.seen %}<button type="button" class="btn sm ghost nt-rd" onclick="ntRead(this)">{{ ic('check', 14) }} Mark as read</button>{% endif %}
  </div>
 </div>
</article>
{% endmacro %}
{% macro script() %}<script>
function ntMore(b){ b.closest(".nt").querySelectorAll(".nt-items li[hidden]").forEach(li => li.hidden = false); b.remove(); }
async function ntRead(b){
  const c = b.closest(".nt"); b.disabled = true;
  try {
    const r = await fetch("{{ url_for('notification_read', nid=0) }}".replace(/0\/read$/, c.dataset.id + "/read"), {method: "POST", headers: {"X-CSRF": {{ csrf|tojson }}}});
    const d = await r.json();
    c.classList.remove("unread"); c.classList.add("just-read"); c.querySelector(".nt-dot")?.remove(); b.remove();
    document.querySelectorAll(".nbadge").forEach(x => { x.textContent = d.unread; x.style.display = d.unread ? "" : "none"; });
    const u = document.getElementById("unread-n"); if (u) u.textContent = d.unread;
  } catch (e) { b.disabled = false; }
}
</script>{% endmacro %}"""

NOTIFICATIONS = r"""{% extends "layout.html" %}{% from 'alert_card.html' import card, script with context %}{% block main %}
<div class="hero"><div><h1>Alerts</h1><p class="sub">{% if only_unread %}<b id="unread-n">{{ unread_n }}</b> unread — what the AI watchdog and the security checks noticed.{% else %}All {{ total }} recent alerts.{% endif %}</p></div>
 <div class="row" style="margin-bottom:18px">
  <button type="button" class="btn sm ghost" id="desk" style="display:none" onclick="Notification.requestPermission().then(()=>location.reload())">{{ ic('monitor', 14) }} Desktop pop-ups</button>
  {% if unread %}<form method="post" action="{{ url_for('notifications_read') }}" style="margin:0"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn sm">{{ ic('check', 14) }} Mark all as read</button></form>{% endif %}
  {% if can('master') %}<a class="btn sm ghost" href="{{ url_for('settings') }}#alerts">{{ ic('sliders', 14) }} Who gets what</a>{% endif %}
 </div></div>
<div class="nt-bar">
 <div class="tabs"><a class="{{ 'on' if only_unread }}" href="{{ url_for('notifications') }}">Unread</a><a class="{{ 'on' if not only_unread }}" href="{{ url_for('notifications', all=1) }}">All</a></div>
 <div class="row nt-filter" style="gap:4px">
  <button type="button" class="chip on" data-f="">Everything <span class="nt-c">{{ total }}</span></button>
  {% for k, l in [('critical','Urgent'),('warning','Warnings'),('info','Info')] %}{% if counts[k] %}<button type="button" class="chip" data-f="{{ k }}"><span class="nt-sw sev-{{ k }}"></span>{{ l }} <span class="nt-c">{{ counts[k] }}</span></button>{% endif %}{% endfor %}
 </div>
</div>
{% if groups %}<div class="nt-feed">
 {% for gname, items in groups %}<section class="nt-group"><h5 class="nt-day">{{ gname }}</h5>
  {% for a in items %}{{ card(a) }}{% endfor %}</section>{% endfor %}
</div>{% else %}
<div class="card nt-empty"><div class="orb" style="margin:0 auto 14px">{{ ic('check', 30) }}</div><h3>{{ 'All caught up' if only_unread else 'No alerts yet' }}</h3>
 <p class="muted">{{ 'No unread alerts. The AI watchdog will tell you when something needs a look.' if only_unread else 'Alerts appear here when something unusual happens.' }}</p>
 {% if only_unread %}<a class="btn ghost" href="{{ url_for('notifications', all=1) }}">See earlier alerts</a>{% endif %}</div>{% endif %}
{{ script() }}
<script>
document.querySelector(".nt-filter")?.addEventListener("click", e => {
  const b = e.target.closest(".chip"); if (!b) return;
  document.querySelectorAll(".nt-filter .chip").forEach(x => x.classList.toggle("on", x === b));
  const f = b.dataset.f;
  document.querySelectorAll(".nt").forEach(c => c.hidden = !!f && c.dataset.sev !== f);
  document.querySelectorAll(".nt-group").forEach(gr => gr.hidden = ![...gr.querySelectorAll(".nt")].some(c => !c.hidden));
});
try { if ("Notification" in window && window.isSecureContext && Notification.permission === "default") document.getElementById("desk").style.display = ""; } catch (e) {}
</script>{% endblock %}"""

USB_PAGE = r"""{% extends "layout.html" %}{% block main %}
<div class="hero"><div><h1>USB Backup</h1><p class="sub">Copies of everything onto the school's USB stick or external hard disk — so the records survive even if this laptop is lost or broken.</p></div></div>
<div class="card usb-hero"><div class="row" style="justify-content:space-between;gap:18px">
 <div class="row" style="gap:18px;flex-wrap:nowrap;min-width:0"><div class="orb {{ '' if S.usb_on == '1' else 'part' }}">{{ ic('usb', 30) }}</div>
  <div style="min-width:0"><h3 style="margin:0;font-size:20px">{{ 'Automatic USB backup is on' if S.usb_on == '1' else 'Automatic USB backup is off' }}</h3>
   <p class="muted" style="margin:4px 0 0">{{ next_txt }} · <span id="lastline">Checking drives…</span></p></div></div>
 <form method="post" action="{{ url_for('services_set', name='usb') }}"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="on" value="{{ '0' if S.usb_on == '1' else '1' }}">
  <button class="sw-btn {{ 'on' if S.usb_on == '1' }}" title="Turn automatic USB backup {{ 'off' if S.usb_on == '1' else 'on' }}"><i></i></button></form>
</div>
 <div class="usb-run" id="runbox" hidden><span class="spin"></span><span id="runtxt"></span></div>
</div>

<div class="card" id="drives"><div class="ht"><div class="ti">{{ ic('drive') }}</div><div><h3>Drives plugged in now</h3><p>Plug in the backup drive — it shows up here within a few seconds.{% if S.usb_only_approved == '1' %} Only <b>approved</b> drives receive backups.{% endif %}</p></div></div>
 <div id="drvlist"><p class="muted">Looking for drives…</p></div>
 <div id="files" class="usb-files" hidden></div>
</div>

<form method="post" action="{{ url_for('usb_settings') }}" class="card" id="options"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="ht"><div class="ti">{{ ic('sliders') }}</div><div><h3>Options</h3><p>Every change is remembered and can be undone from Settings → History.</p></div></div>
 <label class="tog"><input type="checkbox" class="sw" name="usb_on" {{ 'checked' if S.usb_on == '1' }}><span><b>Automatic USB backup</b><small>Turn off to stop all automatic copies (Back up now still works)</small></span></label>

 <p class="lbl">When to back up</p>
 <div class="choices">{% for v, l, d in when_opts %}<label class="choice"><input type="radio" name="usb_when" value="{{ v }}" {{ 'checked' if S.usb_when == v }}>{{ l }}<small>{{ d }}</small></label>{% endfor %}</div>
 <div class="form" style="margin-top:14px">
  <label>Daily backup time<input type="time" name="usb_time" value="{{ S.usb_time }}"></label>
  <label>When plugged in, not more often than every<select name="usb_gap">{% for h, l in [('0','time it is plugged in'),('1','1 hour'),('3','3 hours'),('6','6 hours'),('12','12 hours'),('24','day')] %}<option value="{{ h }}" {{ 'selected' if S.usb_gap == h }}>{{ l }}</option>{% endfor %}</select></label>
 </div>

 <p class="lbl">What to copy</p>
 <div class="choices">{% for v, l, d in what_opts %}<label class="choice"><input type="radio" name="usb_what" value="{{ v }}" {{ 'checked' if S.usb_what == v }}>{{ l }}<small>{{ d }}</small></label>{% endfor %}</div>

 <p class="lbl">How many to keep on the drive</p>
 <div class="choices">{% for v, l, d in keep_opts %}<label class="choice"><input type="radio" name="usb_keep" value="{{ v }}" {{ 'checked' if S.usb_keep == v }}>{{ l }}<small>{{ d }}</small></label>{% endfor %}</div>
 <div class="form" style="margin-top:14px">
  <label>"Last few" keeps<input type="number" name="usb_keep_n" min="1" max="500" value="{{ S.usb_keep_n }}"></label>
  <label>Folder name on the drive<input name="usb_folder" value="{{ S.usb_folder }}" maxlength="60"></label>
 </div>

 <p class="lbl">Protection & extras</p>
 <div class="togs">
  <label class="tog {{ '' if mac else 'dis' }}"><input type="checkbox" class="sw" name="usb_encrypt" id="enc" {{ 'checked' if S.usb_encrypt == '1' }} {{ '' if mac else 'disabled' }}><span><b>{{ ic('lock', 15) }} Password-protect</b><small>Each backup is locked (AES-256). A lost USB can't be opened without the password.{% if not mac %} Mac only.{% endif %}</small></span></label>
  <label class="tog"><input type="checkbox" class="sw" name="usb_only_approved" {{ 'checked' if S.usb_only_approved == '1' }}><span><b>{{ ic('shield', 15) }} Only approved drives</b><small>A random USB stick plugged in never receives student data.</small></span></label>
  <label class="tog"><input type="checkbox" class="sw" name="usb_verify" {{ 'checked' if S.usb_verify == '1' }}><span><b>{{ ic('check', 15) }} Check every copy</b><small>Re-opens the backup on the drive to make sure it isn't damaged.</small></span></label>
  <label class="tog"><input type="checkbox" class="sw" name="usb_alerts" {{ 'checked' if S.usb_alerts == '1' }}><span><b>{{ ic('bell', 15) }} Alerts</b><small>Bell (and email) when a backup works, fails, or hasn't happened for 7 days.</small></span></label>
  <label class="tog {{ '' if mac else '' }}"><input type="checkbox" class="sw" name="usb_eject" {{ 'checked' if S.usb_eject == '1' }}><span><b>{{ ic('upload', 15) }} Eject when done</b><small>Safely ejects the drive after the backup so it can be pulled out straight away.</small></span></label>
 </div>
 <div class="form pwbox" id="pwbox" style="margin-top:14px">
  <label>Backup password {% if has_pw %}<span class="badge okb">saved</span>{% endif %}<input type="password" name="usb_password" minlength="8" autocomplete="new-password" placeholder="{{ 'Leave empty to keep the saved one' if has_pw else 'At least 8 characters' }}"></label>
  <label>Type it again<input type="password" name="usb_password2" minlength="8" autocomplete="new-password"></label>
 </div>
 <p class="muted small" id="pwnote">Write the password down and keep it safe — without it a protected backup can't be opened, by anyone.</p>
 <div style="margin-top:16px"><button class="btn">{{ ic('save', 16) }} Save options</button></div>
</form>

{% if approved %}<div class="card"><div class="ht"><div class="ti">{{ ic('shield') }}</div><div><h3>Approved drives</h3><p>Drives allowed to receive backups.</p></div></div>
 {% for d in approved %}<div class="kv"><span><b>{{ d.name }}</b> <span class="muted small">approved {{ d.added }}</span></span>
  <form method="post" action="{{ url_for('usb_approve') }}" style="margin:0"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="id" value="{{ d.id }}"><input type="hidden" name="name" value="{{ d.name }}"><input type="hidden" name="forget" value="1">
  <button class="btn sm ghost" onclick="return confirm('Stop using {{ d.name }} for backups?')">{{ ic('x', 14) }} Remove</button></form></div>{% endfor %}</div>{% endif %}

<div class="card"><div class="ht"><div class="ti">{{ ic('history') }}</div><div><h3>Recent USB backups</h3><p>Every copy, successful or not.</p></div></div>
 {% if log %}<div class="scroll" style="max-height:380px"><table><thead><tr><th>When</th><th>Result</th><th>Details</th></tr></thead><tbody>
 {% for l in log %}<tr><td class="mono small">{{ l.ts }}</td><td>{% if l.action == 'USB backup' %}<span class="badge okb">OK</span>{% else %}<span class="badge off">Failed</span>{% endif %}</td><td style="white-space:normal;min-width:260px">{{ l.detail }}</td></tr>{% endfor %}
 </tbody></table></div>{% else %}<p class="muted" style="margin:0">No USB backups yet — plug in the drive to make the first one.</p>{% endif %}</div>

<script>
(function(){
  const CSRF = {{ csrf|tojson }}, APPROVE_ONLY = {{ (S.usb_only_approved == '1')|tojson }};
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const I = {drive: {{ ic('drive', 22)|string|tojson }}, save: {{ ic('save', 14)|string|tojson }}, up: {{ ic('upload', 14)|string|tojson }}, list: {{ ic('list', 14)|string|tojson }}, shield: {{ ic('shield', 14)|string|tojson }}, restore: {{ ic('history', 14)|string|tojson }}};
  const TYPES = {db: "Data", zip: "Data + program", dmg: "Password-protected"};
  let open = null, busy = false;
  async function post(url, data){ const f = new FormData(); f.append("csrf", CSRF); for (const k in data) f.append(k, data[k]);
    return (await fetch(url, {method: "POST", body: f, headers: {"X-CSRF": CSRF}})).json(); }
  function snack(msg, bad){ const s = document.getElementById("snacks"), d = document.createElement("div");
    d.className = "flash msg " + (bad ? "error" : ""); d.textContent = msg;
    if (document.documentElement.dataset.style === "md3") { s.appendChild(d); setTimeout(() => d.remove(), 6000); }
    else { document.querySelector(".content").prepend(d); setTimeout(() => d.remove(), 8000); } }
  async function tick(){
    let d; try { d = await (await fetch("{{ url_for('api_usb') }}")).json(); } catch (e) { return; }
    const rb = document.getElementById("runbox"); busy = !!d.running;
    rb.hidden = !d.running; if (d.running) document.getElementById("runtxt").textContent = `Backing up to ${d.running.drive}… ${d.running.step || ""} (${d.running.secs}s)`;
    const lasts = d.drives.filter(x => x.last).map(x => x.last + " on " + x.name);
    document.getElementById("lastline").textContent = d.last ? (d.last.ok ? "Last: " + d.last.msg : "Last try failed: " + d.last.msg) :
      (lasts.length ? "Last backup " + lasts.sort().reverse()[0] : (d.drives.length ? "Drive connected" : "No drive plugged in"));
    document.getElementById("drvlist").innerHTML = d.drives.length ? d.drives.map(x => `
      <div class="drv ${x.readonly ? "unapp" : (x.approved || !APPROVE_ONLY ? "" : "unapp")}"><div class="drv-ic">${I.drive}</div>
       <div class="drv-main"><div class="row" style="gap:8px"><b>${esc(x.name)}</b>${x.approved ? '<span class="badge okb">Approved</span>' : (APPROVE_ONLY ? '<span class="badge warnb">Not approved</span>' : "")}<span class="muted small">${esc(x.fs)}</span></div>
        <div class="bar" title="${x.used}% used"><i style="width:${x.used}%"></i></div>
        <div class="muted small">${esc(x.free)} free of ${esc(x.total)} · ${x.last ? "last backup " + esc(x.last) + (x.size ? " (" + esc(x.size) + ")" : "") : "no backup here yet"}${x.ok === false ? ' · <span class="warn">last try failed: ' + esc(x.msg) + "</span>" : ""}</div></div>
       ${x.readonly ? `<div class="usb-ro">${I.shield}<span><b>Read-only — can't save backups here.</b> ${/ntfs/i.test(x.fs) ? "Macs can't write to NTFS (Windows-formatted) drives. " : ""}Reformat it as <b>ExFAT</b> (works on Mac and Windows) in Disk Utility — this erases what's on it — or use another drive.</span></div>` : ""}
       <div class="drv-acts">
        ${x.readonly ? "" : !x.approved && APPROVE_ONLY ? `<button class="btn sm" data-a="approve" data-id="${esc(x.id)}" data-n="${esc(x.name)}">${I.shield} Approve</button>` : `<button class="btn sm" data-a="run" data-id="${esc(x.id)}" ${busy ? "disabled" : ""}>${I.save} Back up now</button>`}
        <button class="btn sm ghost" data-a="files" data-id="${esc(x.id)}">${I.list} Backups</button>
        <button class="btn sm ghost" data-a="eject" data-id="${esc(x.id)}" ${busy ? "disabled" : ""}>${I.up} Eject</button></div></div>`).join("")
      : `<div class="usb-empty">${I.drive}<b>No USB stick or external disk plugged in</b><span>Plug one in — it appears here automatically. Not showing up? Try another USB port or cable, and check it appears in Finder.</span></div>`;
    if (open && !d.drives.some(x => x.id === open)) { open = null; document.getElementById("files").hidden = true; }
  }
  document.getElementById("drvlist").addEventListener("click", async e => {
    const b = e.target.closest("button[data-a]"); if (!b) return;
    const id = b.dataset.id, a = b.dataset.a;
    if (a === "approve") { if (!confirm("Use '" + b.dataset.n + "' as the school's backup drive?")) return; await post("{{ url_for('usb_approve') }}", {id, name: b.dataset.n}); location.reload(); }
    if (a === "run") { b.disabled = true; const r = await post("{{ url_for('usb_run') }}", {id}); snack(r.msg, !r.ok); setTimeout(tick, 600); }
    if (a === "eject") { const r = await post("{{ url_for('usb_eject') }}", {id}); snack(r.msg, !r.ok); tick(); }
    if (a === "files") {
      const box = document.getElementById("files"); open = id; box.hidden = false; box.innerHTML = '<p class="muted">Reading the drive…</p>';
      const r = await (await fetch("{{ url_for('usb_files') }}?id=" + encodeURIComponent(id))).json();
      box.innerHTML = `<div class="row" style="justify-content:space-between"><b>Backups on this drive</b><span class="muted small mono">${esc(r.folder || "")}</span></div>` + (r.files.length ?
        `<div class="scroll" style="max-height:320px;margin-top:8px"><table><thead><tr><th>Backup</th><th>Type</th><th>Size</th><th></th></tr></thead><tbody>` +
        r.files.map(f => `<tr><td class="mono small">${esc(f.when)}</td><td>${TYPES[f.type] || f.type}</td><td>${esc(f.size)}</td><td>
          <form method="post" action="{{ url_for('usb_restore') }}" style="margin:0" onsubmit="return confirm('Open this backup? You will see what is inside before anything is replaced.')">
          <input type="hidden" name="csrf" value="${CSRF}"><input type="hidden" name="id" value="${esc(id)}"><input type="hidden" name="file" value="${esc(f.name)}">
          <button class="btn sm ghost">${I.restore} Restore…</button></form></td></tr>`).join("") + "</tbody></table></div>"
        : `<p class="muted">${esc(r.msg || "No GR Finder backups on this drive yet.")}</p>`);
    }
  });
  const enc = document.getElementById("enc"), pw = () => { document.getElementById("pwbox").style.display = enc.checked ? "" : "none"; document.getElementById("pwnote").style.display = enc.checked ? "" : "none"; };
  enc.onchange = pw; pw();
  tick(); setInterval(tick, 4000);
})();
</script>{% endblock %}"""

STOPPED = r"""{% extends "base.html" %}{% block body %}
<div style="min-height:100vh;display:grid;place-items:center;padding:16px"><div class="card" style="max-width:440px;text-align:center;padding:34px">
 <div class="orb part" style="margin:0 auto 18px">{{ ic('power', 30) }}</div>
 <h1 style="font-size:26px">The GR Finder is stopped</h1>
 <p class="muted">All services are off for everyone. To start them again, double-click <b>SMC GR Finder</b> on this Mac's Desktop.</p>
</div></div>{% endblock %}"""

WIPE_JS = "<script>(function(){var tot=1800;document.querySelectorAll('[data-wipe-left]').forEach(function(el){\n if(el.dataset.on)return;el.dataset.on=1;var end=Date.now()+(+el.dataset.wipeLeft)*1000,bar=document.getElementById('wbm');\n function t(){var s=Math.max(0,Math.round((end-Date.now())/1000));el.textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');\n  if(bar)bar.style.width=Math.min(100,s/tot*100)+'%';if(s<=0){clearInterval(iv);setTimeout(function(){location.reload()},2000)}}\n var iv=setInterval(t,1000);t()})})()</script>"
WIPE_BAR = '{% if wipe %}<div class="card wipe-bar" role="status" aria-live="polite">\n <div class="ti">{{ ic(\'trash\') }}</div>\n <div class="wb-txt"><b>All data was wiped at {{ wipe.at_txt }}</b> by {{ wipe.by }}: {{ \'{:,}\'.format(wipe.students) }} students, {{ \'{:,}\'.format(wipe.logs) }} log entries and {{ \'{:,}\'.format(wipe.alerts) }} alerts.\n  <div class="muted small">{% if me and me.role == \'master\' %}<b>Recover Data</b> puts everything back exactly as it was. It is available until {{ wipe.until_txt }}; after that the data is deleted for good.{% else %}Only the Master can recover it, until {{ wipe.until_txt }}.{% endif %}</div></div>\n <div class="wb-time"><b data-wipe-left="{{ wipe.left }}">--:--</b><small>left to recover</small></div>\n {% if me and me.role == \'master\' %}<form method="post" action="{{ url_for(\'wipe_recover_data\') }}" onsubmit="return confirm(\'Recover all wiped data?\\n\\nEverything goes back exactly as it was at {{ wipe.at_txt }}. Anything added after the wipe will be replaced.\')"><input type="hidden" name="csrf" value="{{ csrf }}"><button class="btn">{{ ic(\'undo\', 16) }} Recover Data</button></form>{% endif %}\n <div class="wb-meter"><i id="wbm"></i></div>\n</div>{% include \'wipe_js.html\' %}{% endif %}'

TEMPLATES = {
    "alert_card.html": ALERT_CARD,
    "notifications.html": NOTIFICATIONS,
    "stopped.html": STOPPED,
    "usb.html": USB_PAGE,
    "base.html": BASE,
    "logo.html": LOGO,
    "layout.html": LAYOUT,
    "wipe_bar.html": WIPE_BAR,
    "wipe_js.html": WIPE_JS,
    "login.html": LOGIN,
    "login_art.html": LOGIN_ART,
    "art_school.html": LOGIN_ART,
    "art_books.html": ART_BOOKS,
    "art_waves.html": ART_WAVES,
    "dashboard.html": DASHBOARD,
    "account.html": ACCOUNT,
    "logs.html": LOGS,
    "monitor.html": MONITOR,
    "services.html": SERVICES,
    "restore.html": RESTORE,
    "settings.html": SETTINGS,
}
