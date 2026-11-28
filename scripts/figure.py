"""Render and check the burn-to-USDC lag card from the pinned verifier report."""
import argparse
import hashlib
import io
from contextlib import redirect_stdout
from math import log10
from pathlib import Path
import re
from statistics import median
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np

from scripts import verify_redemption_study as study

INK, PAPER, MARK = "#142E28", "#F4F5EF", "#DFFF5E"
FONT_DIR = Path(__file__).resolve().parent.parent / "assets/fonts"
FONT_HASHES = {
    "Archivo-VF.ttf": "0e094a7d3c7c4c25cf1310c4b30014f1dae9332220b1c2c88f4fa996f0b05053",
    "IBMPlexSans-Regular.ttf": "975dcda37d80f038dcd143c22e33ca2d97a0cc5a929aace1c749153b0fe1afa5",
}
OUTPUT = Path("evidence/burn-to-usdc.png")
SIZE, DPI = (12, 6.75), 100
AXES = (0.07, 0.93, 0.18, 0.62)  # left, right, bottom, top of the plot area, as figure fractions
X_MIN, X_MAX = 2.6, 52.0  # minutes, log scale
TICKS = (3, 5, 10, 20, 40)
DOT_AREA = 130  # marker area in points squared
WORD_LIMIT = 20


def lags_minutes():
    """Return the paired lags in minutes from the offline replay of the pinned evidence."""
    bundle = study.read_pin()
    with redirect_stdout(io.StringIO()):
        report = study.report(bundle)
    standalone = report["standalone"]
    if standalone["unique_matches"] != standalone["targets"]:
        raise ValueError("The card needs every standalone burn paired")
    return sorted(seconds / 60 for seconds in standalone["lag_seconds"]), standalone


def copy_for(minutes, standalone):
    low, high = round(min(minutes)), round(max(minutes))
    return {
        "title": f"One redeemer’s USDC arrived\n{low}–{high} min after the burn",
        "subtitle": f"{standalone['unique_matches']} of {standalone['targets']} burns paired",
        "axis": "Minutes, log scale",
        "median": f"Median {median(minutes):.1f} min",
    }


def swarm(minutes, width_px, diameter_px):
    """Stack dots that would overlap on the log axis, lowest free level first."""
    span = log10(X_MAX) - log10(X_MIN)
    positions = [(log10(value) - log10(X_MIN)) / span * width_px for value in minutes]
    levels, placed = [], []
    for position in positions:
        level = 0
        while any(lv == level and abs(position - other) < diameter_px for lv, other in placed):
            level += 1
        placed.append((level, position))
        levels.append(level)
    return levels


def render(minutes, standalone, font, heading):
    words = copy_for(minutes, standalone)
    fig = plt.figure(figsize=SIZE, dpi=DPI, facecolor=PAPER)
    left, right, bottom, top = AXES
    ax = fig.add_axes((left, bottom, right - left, top - bottom), facecolor=PAPER)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xscale("log")
    ax.set_xlim(X_MIN, X_MAX)
    width_px = (right - left) * SIZE[0] * DPI
    diameter_px = (DOT_AREA ** 0.5) * DPI / 72 + 3
    levels = swarm(minutes, width_px, diameter_px)
    step = 0.085
    ys = [0.13 + level * step for level in levels]
    ax.set_ylim(0, 1)
    ax.axhline(0.035, xmin=0, xmax=1, color=INK, lw=2, zorder=1)
    dots = ax.scatter(minutes, ys, s=DOT_AREA, facecolor=MARK, edgecolor=INK, linewidth=2, zorder=3)
    mid = median(minutes)
    ceiling = max(ys) + 0.075
    marker = ax.plot([mid, mid], [0.035, ceiling], color=INK, lw=1.6, linestyle=(0, (4, 3)), zorder=2)[0]
    label = ax.text(mid, ceiling + 0.02, words["median"], color=INK, fontsize=25, fontproperties=font, ha="center", va="bottom")
    ax.set_xticks(TICKS, [str(t) for t in TICKS])
    ax.minorticks_off()
    ax.set_yticks([])
    ax.tick_params(axis="x", length=0, colors=INK, pad=14)
    ax.set_xlabel(words["axis"], color=INK, fontproperties=font, fontsize=25, labelpad=18)
    for tick in ax.get_xticklabels():
        tick.set_fontproperties(font)
        tick.set_fontsize(25)
    title = fig.text(0.056, 0.945, words["title"], va="top", color=INK, fontsize=44, fontproperties=heading)
    subtitle = fig.text(0.056, 0.725, words["subtitle"], va="top", color=INK, fontsize=26, fontproperties=font)
    return fig, {"axes": ax, "dots": dots, "ys": ys, "marker": marker, "label": label, "title": title,
                 "subtitle": subtitle, "words": words}


def luminance(color):
    rgb = np.array(matplotlib.colors.to_rgb(color))
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return float(linear @ [0.2126, 0.7152, 0.0722])


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def check(fig, parts, minutes, standalone):
    """Data, copy and geometry checks that do not depend on rasterizer bytes."""
    np.testing.assert_allclose(parts["dots"].get_offsets()[:, 0], minutes, rtol=0, atol=1e-12)
    if len(minutes) != standalone["targets"] or len(set(map(tuple, parts["dots"].get_offsets()))) != len(minutes):
        raise ValueError("Each paired burn needs exactly one distinct dot")
    if min(minutes) < X_MIN or max(minutes) > X_MAX:
        raise ValueError("A lag lies outside the axis")
    np.testing.assert_allclose(parts["marker"].get_xdata(), [median(minutes)] * 2)
    copy = parts["words"]
    title_numbers = [int(n) for n in re.findall(r"\d+", copy["title"])]
    if title_numbers != [round(min(minutes)), round(max(minutes))]:
        raise ValueError("Title range differs from the plotted lags")
    if f"{median(minutes):.1f}" not in copy["median"] or f"{standalone['unique_matches']} of {standalone['targets']}" not in copy["subtitle"]:
        raise ValueError("Subtitle or median label differs from the verifier report")
    if copy["median"] != parts["label"].get_text():
        raise ValueError("Median label is not drawn")
    count = sum(len(re.findall(r"\b[\w.’]+(?:[–-][\w.]+)*", text)) for text in copy.values())
    if count > WORD_LIMIT:
        raise ValueError(f"Card uses {count} words")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width, height = fig.canvas.get_width_height()
    texts = [artist for artist in fig.findobj(matplotlib.text.Text) if artist.get_visible() and artist.get_text().strip()]
    boxes = []
    for artist in texts:
        box = artist.get_window_extent(renderer)
        if not (0 <= box.x0 < box.x1 <= width and 0 <= box.y0 < box.y1 <= height):
            raise ValueError(f"Clipped text: {artist.get_text()}")
        if any(box.overlaps(other) for other in boxes):
            raise ValueError(f"Overlapping text: {artist.get_text()}")
        boxes.append(box)
    # Dots may not touch text or one another.
    marks = parts["axes"].transData.transform(np.column_stack([parts["dots"].get_offsets()[:, 0], parts["ys"]]))
    radius = (DOT_AREA ** 0.5) * DPI / 72 / 2
    for (x, y), index in zip(marks, range(len(marks))):
        if not (0 <= x - radius and x + radius <= width and 0 <= y - radius and y + radius <= height):
            raise ValueError("A dot is clipped")
        for box in boxes:
            if box.x0 - radius < x < box.x1 + radius and box.y0 - radius < y < box.y1 + radius:
                raise ValueError("A dot overlaps text")
        others = np.delete(marks, index, axis=0)
        if len(others) and np.min(np.hypot(*(others - [x, y]).T)) < 2 * radius:
            raise ValueError("Dots overlap")
    ratio = contrast(PAPER, INK)
    if ratio < 4.5:
        raise ValueError("Insufficient contrast")
    print(f"Verified {len(minutes)} plotted lags, title, subtitle and median label against the report, text bounds, "
          f"{count} words, {ratio:.2f}:1 text contrast")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--font-dir", type=Path, default=FONT_DIR)
    parser.add_argument("--check", action="store_true", help="check plotted data, copy and layout")
    args = parser.parse_args()
    for name, expected in FONT_HASHES.items():
        if hashlib.sha256((args.font_dir / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Font fingerprint differs: {name}")
    font = FontProperties(fname=args.font_dir / "IBMPlexSans-Regular.ttf")
    with TemporaryDirectory() as directory:
        heading_path = Path(directory) / "Archivo-850.ttf"
        with TTFont(args.font_dir / "Archivo-VF.ttf") as variable:
            instantiateVariableFont(variable, {"wght": 850}, inplace=True).save(heading_path)
        heading = FontProperties(fname=heading_path)
        minutes, standalone = lags_minutes()
        fig, parts = render(minutes, standalone, font, heading)
        if args.check:
            check(fig, parts, minutes, standalone)
        fig.savefig(args.output, facecolor=PAPER, metadata={"Description": "Proofline v1.0.0"})
        plt.close(fig)


if __name__ == "__main__":
    main()
