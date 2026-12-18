"""Side section of the coupling hub height for step 10 (to scale, from PST-A-0001 v3, read 2026-12-16).
z in mm: gearbox face 60.0, shaft d8 to 81.5, hub d25.4 67.0-83.0, carrier top 84.0 (bore d78.4 from 79.5, d58.15 71-78)."""
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
out = sys.argv[1] if len(sys.argv) > 1 else "step09c.png"
fig, ax = plt.subplots(figsize=(4.6, 4.2), dpi=200)
G, S, H, C = "#9aa3ab", "#c0c0c0", "#2b2b2b", "#d9d9d9"
# carrier section (both sides), simplified bore profile
for sgn in (-1, 1):
    pts = [(13, 58), (13, 63), (26.5, 63), (26.5, 71), (29.1, 71), (29.1, 78), (29.5, 78), (29.5, 79.5), (39.2, 79.5), (39.2, 84), (45, 84), (45, 58)]
    ax.fill([sgn * x for x, _ in pts], [z for _, z in pts], color=C, ec="#888", lw=0.8)
ax.text(36, 70, "carrier", ha="center", fontsize=7, color="#666")
ax.add_patch(Rectangle((-21, 50), 42, 8, color=G))                 # gearbox body
ax.add_patch(Rectangle((-12.5, 58), 25, 2, color=G))               # pilot
ax.text(0, 53, "gearbox", ha="center", fontsize=7, color="white")
ax.add_patch(Rectangle((-4, 60), 8, 21.5, color=S, ec="#777", lw=0.6))  # shaft
ax.add_patch(Rectangle((-12.7, 67), 25.4, 11.35, color=H, alpha=1))
ax.add_patch(Rectangle((-12.7, 78.35), 5.95, 4.65, color=H, alpha=1))
ax.add_patch(Rectangle((6.75, 78.35), 5.95, 4.65, color=H, alpha=1))
ax.add_patch(Rectangle((-4, 67), 8, 14.5, color=S, ec="#777", lw=0.6))
ax.text(0, 74, "hub", ha="center", fontsize=7, color="white")
def tiny(x, z1, z2, tag, col):
    """Small dimension: outside arrows pointing in, letter beside."""
    for z, d in ((z1, -1), (z2, 1)):
        ax.annotate("", (x, z), (x, z + 2.2 * d), arrowprops=dict(arrowstyle="->", color=col, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(x + 1.5, z2 + 2.6, tag, color=col, fontsize=11, fontweight="bold", ha="center", va="bottom")
def big(x, z1, z2, tag, col):
    ax.annotate("", (x, z1), (x, z2), arrowprops=dict(arrowstyle="<->", color=col, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(x + 1.4, (z1 + z2) / 2, tag, color=col, fontsize=11, fontweight="bold", ha="left", va="center")
R, B, K = "#c0392b", "#1f5fa8", "#555"
ax.plot([-4, -19], [81.5, 81.5], color=R, lw=0.7, ls=":")
ax.plot([-12.7, -19], [83, 83], color=R, lw=0.7, ls=":")
tiny(-18, 81.5, 83, "A", R)
ax.plot([12.7, 49], [83, 83], color=B, lw=0.7, ls=":")
ax.plot([45, 49], [84, 84], color=B, lw=0.7, ls=":")
tiny(48, 83, 84, "B", B)
ax.plot([12.7, 18], [67, 67], color=K, lw=0.7, ls=":")
ax.plot([12.5, 18], [60, 60], color=K, lw=0.7, ls=":")
big(17, 60, 67, "C", K)
ax.text(5, 46.5, "A  1.5 mm: shaft end below the hub's top face (set this)", color=R, fontsize=8.5, ha="center", fontweight="bold")
ax.text(5, 42.0, "B  1.0 mm: hub top below the carrier's top face (reference)", color=B, fontsize=8.5, ha="center", fontweight="bold")
ax.text(5, 37.5, "C  7.0 mm: gearbox face to the hub's underside (reference)", color=K, fontsize=8.5, ha="center", fontweight="bold")
ax.set_xlim(-48, 58); ax.set_ylim(36, 90); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(out, bbox_inches="tight", facecolor="white"); print(out)
