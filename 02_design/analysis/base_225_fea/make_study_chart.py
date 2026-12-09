"""Ribs vs standoffs study: chart of seat sag split into whole-box drop and deck bending.
Reads run_plot_<tag>/result_plot_<tag>.txt and split_plot_<tag>.txt. Writes study_sag_split.png
and study_results.csv."""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
C = [("r0s0_m1", "A  Old layout: no ribs, no standoffs"), ("r1s0_m1", "B  Old layout: 50 mm ribs"),
     ("r0s1_m1", "C  Old layout: 3 standoffs"), ("r1s1_m1", "D  Old layout: 50 mm ribs + 3 standoffs"),
     ("v2s0_m1", "E  Current layout: no ribs, no standoffs"), ("v2s1_m1", "F  Current layout: 3 standoffs on pads"), ("v2rs0_m1", "G  Current layout: full-span ribs"), ("v2rs1_m1", "H  Current layout: full-span ribs + 3 standoffs"),
     ("v2gs0_m1", "I  Current layout: full-span ribs + hub ring"), ("v2gs1_m1", "J  Current layout: ribs + hub ring + 3 standoffs")]
rows = []
for tag, name in C:
    d = "run_plot_" + tag
    r = [l.split() for l in open(os.path.join(d, "result_plot_%s.txt" % tag)) if l.strip()]
    sp = open(os.path.join(d, "split_plot_%s.txt" % tag)).read().split()
    seat, shell, kf = -float(sp[0]), -float(sp[1]), float(sp[2])
    f = [abs(float(x)) * kf for x in r[2]]
    sdeck, sshell, sfloor = (float(x) * kf for x in r[1][:3])
    rows.append((name, seat, shell, seat - shell, sum(f) / 196.2, sdeck, sshell, sfloor))
with open("study_results.csv", "w", newline="\n") as o:
    o.write("case,seat_sag_mm,shell_top_mean_drop_mm,deck_bending_mm,share_in_standoffs,stress_deck_mpa,stress_shell_mpa,stress_floor_mpa\n")
    for r in rows: o.write('"%s",%.3f,%.3f,%.3f,%.2f,%.1f,%.1f,%.1f\n' % r)
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#e6e6e6"
fig, ax = plt.subplots(figsize=(10, 6.6), dpi=160)
ys = list(range(len(rows)))[::-1]
for y, r in zip(ys, rows):
    ax.barh(y, r[2], color=BLUE, height=0.55, edgecolor="white", linewidth=2)
    ax.barh(y, r[3], left=r[2], color=ORANGE, height=0.55, edgecolor="white", linewidth=2)
    lab = "%.2f mm" % r[1] + ("   (standoffs carry %d %%)" % round(r[4] * 100) if r[4] > 0.01 else "")
    ax.text(r[1] + 0.01, y, lab, va="center", fontsize=9, color=INK)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows], fontsize=9, color=INK)
ax.axhline(5.5, color=INK2, lw=0.8, ls=(0, (3, 3)))
ax.set_xlim(0, 0.8); ax.set_xlabel("Sag at the turntable seat, 20 kg centred (mm)", color=INK2, fontsize=9)
ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=INK2, length=0)
ax.set_title("Where the sag comes from: the deck bends, the box barely drops", loc="left", fontsize=12, color=INK, pad=28)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="Whole box drops (mean of the shell top)"),
                   Patch(color=ORANGE, label="Deck bends between the wall and the seat")],
          loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9)
fig.text(0.01, 0.01, "Linear static FEA, PETG E = 2000 MPa assumed, held at the four M6 frame holes. Ansys MAPDL, full mesh.",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("study_sag_split.png")
for r in rows: print("%-50s seat %.2f box %.2f deck %.2f share %.2f  floor %.1f MPa" % (r[0], r[1], r[2], r[3], r[4], r[7]))
# deck profile along the radius (deck top over the back rib), from the probes
P = [("v2s0_m1", "E  no ribs", "#6b6b6b", "-"), ("v2rs0_m1", "G  full-span ribs", BLUE, "-"),
     ("v2gs0_m1", "I  full-span ribs + hub ring", ORANGE, "-"), ("v2s1_m1", "F  3 standoffs (no ribs)", "#00b894", "--")]
fig, ax = plt.subplots(figsize=(10, 5), dpi=160)
for tag, name, col, ls in P:
    d = [l.split() for l in open("run_plot_%s/probe_plot_%s.txt" % (tag, tag)) if l.strip()]
    r = [float(x[0]) for x in d]; w = [-float(x[2]) for x in d]
    ax.plot(r, w, color=col, lw=2, ls=ls, marker="o", ms=4, label=name)
ax.axvspan(30, 45, color="#f2f2f2", zorder=0); ax.text(37.5, 0.03, "under the\ncarrier", ha="center", va="top", fontsize=8, color=INK2)
ax.legend(loc="lower right", frameon=False, fontsize=9); ax.set_xlim(28, 110); ax.set_ylim(0.6, 0); ax.set_xlabel("Distance from the centre (mm)", color=INK2, fontsize=9)
ax.set_ylabel("Deck sag (mm)", color=INK2, fontsize=9)
ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for s in ("left", "bottom"): ax.spines[s].set_color(GRID)
ax.tick_params(colors=INK2, length=0)
ax.set_title("Deck profile, centre to wall: the ribs only work once a hub ring ties their roots together", loc="left", fontsize=11, color=INK)
fig.text(0.01, 0.01, "Deck top along the back rib (x = 0, y = -r), 20 kg centred. Probes in MAPDL; F was probed every 10 mm from r 50; it has no rib under it.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("study_deck_profile.png")
