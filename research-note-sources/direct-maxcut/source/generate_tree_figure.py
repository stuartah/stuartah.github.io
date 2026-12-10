"""Exact s=2, m=2 example of a monomial traversal and a depth-one slice."""
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
BLUE = "#17617d"
ORANGE = "#b96813"
GRAY = "#d0d4d7"

fig, ax = plt.subplots(figsize=(7.2, 2.8))
root = (0.0, 2.1)
children = [(-3 + 2 * j, 1.18) for j in range(4)]
leaves = [(x + dx, 0.26) for x, _ in children for dx in (-0.48, -0.16, 0.16, 0.48)]
selected_children = {0, 2}
selected_leaves = {0, 2, 8, 10}

def edge(a, b, color, width=1.0, **kw):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=width, zorder=1, **kw)

for j, child in enumerate(children):
    edge(root, child, BLUE if j in selected_children else GRAY,
         2.0 if j in selected_children else 1.0)
    for k in range(4):
        i = 4 * j + k
        edge(child, leaves[i], BLUE if i in selected_leaves else GRAY,
             2.0 if i in selected_leaves else 1.0)

ax.scatter(*zip(root), s=52, color=BLUE, zorder=3)
for j, (x, y) in enumerate(children):
    ax.scatter(x, y, s=52, color=BLUE if j in selected_children else "#6d747a", zorder=3)
    if j in {0, 1}:
        ax.scatter(x, y, s=180, facecolors="none", edgecolors=ORANGE, linewidths=2, zorder=4)
    ax.text(x, y - 0.23, rf"$v_{{{j // 2 + 1},{j % 2}}}$", ha="center", va="top", fontsize=10,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})

for i, (x, y) in enumerate(leaves):
    ax.scatter(x, y, s=25, color=BLUE if i in selected_leaves else GRAY, zorder=3)

for a, b, label in [(-3, -1, "first child pair"), (1, 3, "second child pair")]:
    ax.plot([a, a, b, b], [1.51, 1.57, 1.57, 1.51], color="#72777b", lw=0.9)
    ax.text((a+b)/2, 1.65, label, ha="center", fontsize=9, color="#4d5357")

ax.text(0, 2.28, "root", ha="center", fontsize=10)
ax.text(-3.6, 0.26, "leaves", ha="right", va="center", fontsize=9, color="#4d5357")
legend = [
    Line2D([0], [0], color=BLUE, lw=2, marker="o", markersize=4,
           label="monomial traversal: one child from each pair"),
    Line2D([0], [0], color="none", marker="o", markeredgecolor=ORANGE,
           markerfacecolor="none", markeredgewidth=1.7, markersize=8,
           label="slice D: both children of the first pair"),
]
ax.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, -0.19),
          frameon=False, fontsize=9, ncol=1, handlelength=1.8)
ax.set_xlim(-4.65, 4.1)
ax.set_ylim(-0.15, 2.5)
ax.axis("off")
fig.subplots_adjust(left=0.03, right=0.99, bottom=0.20, top=0.99)
fixed_date = datetime(2026, 10, 28, tzinfo=timezone.utc)
fig.savefig(ROOT / "fig/tree_traversal.pdf", bbox_inches="tight",
            metadata={"Title": "Complementary tree traversals", "Author": "Stuart Hadfield",
                      "CreationDate": fixed_date, "ModDate": fixed_date})
plt.close(fig)
