"""
Shared look for the project's figures: Georgia for titles, Avenir for everything
else, and a four-colour palette.

    SAND    #ae8665    the data colour
    INK     #313639    text, reference lines, the highlighted mark
    LINE    #e9e5e3    gridlines and baselines
    SURF    #f6f4f2    the surface everything sits on

Greys other than these four are the same INK at reduced opacity (tick labels,
source notes), so nothing outside the palette appears.

Usage:
    import style
    style.apply()
"""

from pathlib import Path

import matplotlib as mpl

SAND = "#ae8665"
INK = "#313639"
LINE = "#e9e5e3"
SURF = "#f6f4f2"

MUTED = (0.192, 0.212, 0.224, 0.60)     # INK at 60%
FAINT = (0.192, 0.212, 0.224, 0.42)     # INK at 42%

TITLE_FONT = "Georgia"
BODY_FONT = "Avenir"


def apply():
    mpl.rcParams.update({
        # text becomes outlines in the SVG, so it renders identically on a
        # machine without Avenir and PowerPoint cannot resample it
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
        "font.family": "sans-serif",
        "font.sans-serif": [BODY_FONT, "Avenir Next", "Helvetica Neue", "DejaVu Sans"],
        "figure.facecolor": SURF,
        "savefig.facecolor": SURF,
        "axes.facecolor": SURF,
        "text.color": INK,
        "axes.edgecolor": LINE,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": MUTED,
        "ytick.labelcolor": MUTED,
        "grid.color": LINE,
    })


def title(fig, x, y, text, size=19):
    """Figure-level title in Georgia."""
    return fig.text(x, y, text, fontsize=size, fontweight="bold",
                    color=INK, fontname=TITLE_FONT)


def save(fig, path, dpi=400):
    """
    Write the figure as SVG, PNG and PDF.

    Drop the .svg into PowerPoint - it stays vector, so it is sharp at any
    size and PowerPoint's image compression cannot touch it. The PNG is a
    fallback for anything that will not take SVG; at 400 dpi it survives
    PowerPoint's default 220 ppi downsampling.
    """
    path = Path(path).with_suffix("")
    path.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for ext in ("svg", "png", "pdf"):
        out = path.with_suffix(f".{ext}")
        fig.savefig(out, dpi=dpi, facecolor=SURF)
        written.append(out)
    return written
