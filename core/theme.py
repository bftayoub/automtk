"""Identité visuelle de la chaîne : palette, grille 9:16 et composants arrondis."""

import manimpango
import numpy as np
from manim import (
    CapStyleType,
    LineJointType,
    ManimColor,
    MathTex,
    Mobject,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    interpolate_color,
    rate_functions,
)

# --- Palette verrouillée (voir CLAUDE.md) -----------------------------------
BG = "#100B1D"
SURFACE = "#1B1430"
BORDER = "#322654"
TEXT = "#F4F2FA"
MUTED = "#8E86A8"
CYAN = "#38BDF8"  # donnée initiale, hypothèse, rang n
AMBER = "#FBBF24"  # élément déclencheur, terme ajouté, déclic
EMERALD = "#34D399"  # validation, preuve, résultat atteint
CORAL = "#FB7185"  # contre-exemple, erreur, blocage

# --- Safe zone TikTok (frame_width = 8, frame_height ≈ 14.22) ---------------
SAFE_LEFT, SAFE_RIGHT = -3.5, 2.7
SAFE_BOTTOM, SAFE_TOP = -3.2, 5.0
SAFE_MAX_WIDTH = 6.0

# La safe zone n'est pas centrée sur l'écran : son axe vertical est x = -0.4.
SAFE_X = (SAFE_LEFT + SAFE_RIGHT) / 2
TITLE_POS = (SAFE_X, 4.5, 0)
EQUATION_POS = (SAFE_X, 2.2, 0)
STAGE_POS = (SAFE_X, -0.6, 0)

# --- Rythme -----------------------------------------------------------------
EASE_OUT = rate_functions.ease_out_cubic
SMOOTH = rate_functions.smooth
# Pour remplacer un texte par un autre au même endroit : l'ancien sort, puis le nouveau entre.
EARLY = rate_functions.squish_rate_func(SMOOTH, 0, 0.5)
LATE = rate_functions.squish_rate_func(SMOOTH, 0.5, 1)
MIN_RUN_TIME, MAX_RUN_TIME = 0.4, 1.2

# --- Typographie ------------------------------------------------------------
_PREFERRED_FONTS = ("Inter", "Poppins", "Montserrat", "Helvetica Neue", "Arial")
_installed = set(manimpango.list_fonts())
FONT = next((f for f in _PREFERRED_FONTS if f in _installed), "sans-serif")
RADIUS = 0.28


class Badge(VGroup):
    """Pastille arrondie : texte coloré sur fond SURFACE, bord de la même couleur."""

    def __init__(self, text: str, color: str = CYAN, font_size: float = 32) -> None:
        text_mob = Text(text, font=FONT, weight="BOLD", font_size=font_size, color=color)
        height = text_mob.height + 0.36
        box = RoundedRectangle(
            width=text_mob.width + 0.7,
            height=height,
            corner_radius=height / 2,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=color,
            stroke_width=3,
        )
        super().__init__(box, text_mob.move_to(box))
        fit_safe(self)


def label(text: str, color: str = TEXT, font_size: float = 36, weight: str = "MEDIUM") -> Text:
    """Texte courant, réduit automatiquement s'il dépasse la largeur autorisée."""
    return fit_safe(Text(text, font=FONT, weight=weight, font_size=font_size, color=color))


def equation(*tex: str, colors: dict[str, str] | None = None, font_size: float = 52) -> MathTex:
    """Équation active, posée à sa place fixe. `colors` associe un fragment TeX à sa couleur.

    Découper le TeX en morceaux (`equation("n^2", "+", "2n+1")`) pour que
    `TransformMatchingTex` et la coloration retrouvent chaque fragment.
    """
    eq = MathTex(*tex, font_size=font_size, color=TEXT)
    for fragment, color in (colors or {}).items():
        eq.set_color_by_tex(fragment, color)
    return fit_safe(eq).move_to(EQUATION_POS)


def card(
    content: Mobject | None = None,
    width: float = 5.0,
    height: float = 3.0,
    padding: float = 0.4,
    border: str = BORDER,
) -> VGroup:
    """Carte arrondie : ajustée autour de `content`, ou de taille width x height sans contenu.

    Marges comprises, elle ne dépasse jamais la largeur autorisée.
    """
    if content is not None:
        width, height = content.width + 2 * padding, content.height + 2 * padding
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=min(RADIUS, width / 2, height / 2),
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=border,
        stroke_width=3,
    )
    if content is None:
        return fit_safe(VGroup(box))
    return fit_safe(VGroup(box.move_to(content), content))


def shade(color: str, amount: float = 0.45) -> ManimColor:
    """Couleur de la palette assombrie vers BG, pour les faces à l'ombre et les reliefs."""
    return interpolate_color(ManimColor(color), ManimColor(BG), amount)


def check_mark(color: str = EMERALD, size: float = 0.4) -> VMobject:
    """Coche ✓ dessinée, aux bouts arrondis."""
    return _stroke([(-0.5, 0.0), (-0.12, -0.38), (0.5, 0.42)], color, size)


def cross_mark(color: str = CORAL, size: float = 0.4) -> VGroup:
    """Croix ✗ dessinée, aux bouts arrondis."""
    return VGroup(
        _stroke([(-0.4, 0.4), (0.4, -0.4)], color, size),
        _stroke([(-0.4, -0.4), (0.4, 0.4)], color, size),
    )


def glow(shape: VMobject, color: str = AMBER, strength: float = 1.0) -> VGroup:
    """Halo lumineux qui suit le contour de `shape`."""
    base = shape.get_stroke_width()  # le halo déborde aussi autour d'un trait épais
    layers = ((5, 0.9), (14, 0.28), (28, 0.13), (46, 0.07))
    return VGroup(
        *(
            shape.copy().set_fill(opacity=0).set_stroke(color, width=base + width, opacity=opacity * strength)
            for width, opacity in layers
        )
    )


def _stroke(points: list[tuple[float, float]], color: str, size: float) -> VMobject:
    line = VMobject(stroke_color=color, stroke_width=20 * size, joint_type=LineJointType.ROUND)
    line.set_points_as_corners([np.array([x * size, y * size, 0]) for x, y in points])
    return line.set_cap_style(CapStyleType.ROUND)


def fit_safe(mob: Mobject, max_width: float = SAFE_MAX_WIDTH) -> Mobject:
    """Réduit `mob` s'il dépasse `max_width` ; ne l'agrandit jamais."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob
