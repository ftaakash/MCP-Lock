"""Figures for the paper, drawn from the result files (vector PDF, single-column IEEE width).

Fig. hardening_cost: for each hardening switch, the share of the 8,180 benign upgrades it newly blocks on
top of the frozen gate G (bar = upper estimate with Wilson 95% whisker, tick = lower estimate where the
cost is a range), labelled with the attacks it closes. One series, one hue, values labelled directly, so
the figure reads the same in grayscale.

Usage: python paper/make_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"
SERIES = "#2a78d6"  # dataviz reference palette, categorical slot 1
INK, INK2, GRID = "#0b0b0b", "#52514e", "#d9d8d4"


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def hardening_cost():
    h = load("results/candidate/phase5/hardening_cost.json")
    h1, h2 = h["H1_dependency_lock"], h["H2_runtime_tool_pin"]
    pb = h["H3_pypi_all_files"]["block_on_B"]
    # (label, closes, lower estimate or None, upper estimate {pct, ci95}, note)
    rows = [
        ("D5 command normalisation", "E11", None, h["H5_command_normalise"]["decisions_changed"], ""),
        ("D3 lock every PyPI file", "E10", None, pb, "acts only on relaunch"),
        ("D1 dependency-tree lock", "E9", h1["late"]["added_block_over_G"], h1["early"]["added_block_over_G"],
         "npm cases only"),
        ("D2 runtime tools/list pin", "E5–E9", h2["added_block_over_G_lower"],
         h2["added_block_over_G_upper"], ""),
        ("D4 require provenance", "E2", None, h["H4_require_provenance"]["added_block_over_G"], ""),
    ]
    plt.rcParams.update({"font.family": "serif", "font.size": 7.5, "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(3.45, 1.85))
    ys = range(len(rows))
    for y, (_label, _closes, lo, hi, note) in zip(ys, rows, strict=True):
        v = hi["pct"]
        ax.barh(y, v, height=0.55, color=SERIES, edgecolor="white", linewidth=0.8, zorder=2)
        ax.plot(hi["ci95"], [y, y], color=INK, linewidth=0.8, zorder=3)
        if lo is not None and abs(lo["pct"] - v) > 0.05:
            ax.plot([lo["pct"], lo["pct"]], [y - 0.32, y + 0.32], color=INK, linewidth=1.0, zorder=3)
            txt = f"{lo['pct']:.1f}–{v:.1f}%"
        else:
            txt = f"{v:.1f}%"
        ax.text(max(hi["ci95"][1], v) + 1.2, y, txt + (f"  ({note})" if note else ""), va="center",
                color=INK, fontsize=7)
    ax.set_yticks(list(ys), [f"{r[0]}\ncloses {r[1]}" for r in rows], fontsize=7)
    ax.set_xlim(0, 70)
    ax.set_xlabel("newly blocked benign upgrades (%)")
    ax.xaxis.grid(True, color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout(pad=0.3)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "hardening_cost.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / "hardening_cost.png", dpi=200, bbox_inches="tight", pad_inches=0.02)
    print("wrote", OUT / "hardening_cost.pdf")


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (max(0.0, c - h), min(1.0, c + h))


def performance_comparison():
    """Fig. performance: four small multiples, one hue, systems on the y-axis, values labelled."""
    r = load("results/candidate/phase4/phase4_results.json")
    systems = [("S1-L", "Hook, literal"), ("S1-C", "Hook, charitable"), ("G-S4", "G without S4"),
               ("G", "MCP-Lock (G)")]

    def rs(sys_):
        k = sum(r["detection_RS_by_class"][c][sys_]["k"] for c in ("A1", "A2", "A3", "A4"))
        n = sum(r["detection_RS_by_class"][c][sys_]["n"] for c in ("A1", "A2", "A3", "A4"))
        return {"k": k, "n": n, "p": k / n, "ci95": list(wilson(k, n))}

    panels = [
        (f"(a) attacks detected\nR, n={r['detection_R']['G']['n']}",
         lambda s: r["detection_R"][s]),
        ("(b) rug pulls detected\nR-S, n=40", rs),
        (f"(c) false blocks\nB, n={r['benign']['G']['false_block']['n']:,}",
         lambda s: r["benign"][s]["false_block"]),
        (f"(d) warnings\nB, n={r['benign']['G']['warn']['n']:,}",
         lambda s: r["benign"][s]["warn"]),
    ]
    plt.rcParams.update({"font.family": "serif", "font.size": 7, "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK, "pdf.fonttype": 42})
    fig, axes = plt.subplots(2, 2, figsize=(3.45, 2.25), sharey=True, sharex=True)
    ys = list(range(len(systems)))[::-1]
    for ax, (title, get) in zip(axes.flat, panels, strict=True):
        for y, (key, _name) in zip(ys, systems, strict=True):
            d = get(key)
            v = 100 * d["p"]
            lo, hi = (100 * x for x in d["ci95"])
            ax.barh(y, v, height=0.6, color=SERIES, edgecolor="white", linewidth=0.8, zorder=2)
            ax.plot([lo, hi], [y, y], color=INK, linewidth=0.7, zorder=3)
            ax.text(min(hi, 100) + 2, y, f"{v:.1f}%", va="center", color=INK, fontsize=6.3)
        ax.set_title(title, fontsize=6.6, loc="left", color=INK, pad=2)
        ax.set_xlim(0, 125)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.tick_params(axis="x", labelsize=6, length=2)
        ax.xaxis.grid(True, color=GRID, linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0, labelsize=6.5)
    axes[0, 0].set_yticks(ys, [n for _k, n in systems], fontsize=6.5)
    for ax in axes[1]:
        ax.set_xlabel("% of cases (Wilson 95% CI)", fontsize=6.3, labelpad=1)
    fig.tight_layout(pad=0.2, h_pad=0.3, w_pad=0.6)
    fig.savefig(OUT / "performance.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / "performance.png", dpi=200, bbox_inches="tight", pad_inches=0.02)
    print("wrote", OUT / "performance.pdf")


if __name__ == "__main__":
    hardening_cost()
    performance_comparison()
