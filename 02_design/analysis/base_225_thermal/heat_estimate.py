"""Hand estimate of heat inside the 225 mm base (2026-12-09). Plain physics, no CFD.
Run: python heat_estimate.py   Prints the internal air rise for a few operating points."""
import math
g, Tamb, rho, cp = 9.81, 296.0, 1.2, 1005.0
# sources, W: (idle, tower held, Pi busy)
src = {
    "stepper 17HS08-1004S, 1.0 A limit, 3.5 ohm/phase (microstep: Ipk^2 R)": (3.5, 3.5, 3.5),
    "stepper at 0.5 A hold limit (option)": (0.9, 0.9, 0.9),
    "Raspberry Pi 5 (board, no USB loads)": (3.0, 3.0, 8.0),
    "SD-15A-5 converter loss (about 80 % efficient)": (0.8, 0.8, 2.0),
    "Tic T825 driver (DRV8825, about 0.45 ohm per bridge)": (0.5, 0.5, 0.5),
}
cases = {"idle, motor at 1 A": [0, 2, 3, 4], "Pi busy, motor at 1 A": [0, 2, 3, 4], "idle, motor at 0.5 A": [1, 2, 3, 4]}
# enclosure walls: shell side, deck top, half the floor (sits on the frame)
A_wall = math.pi * 0.225 * 0.080 + math.pi * 0.1125**2 + 0.5 * 0.232**2
U = 1 / (1 / 10.0 + 1 / 5.0)          # outside 10 W/m2K (convection + radiation), inside 5 W/m2K
UA = U * A_wall
# vents: 16 vertical slots 4 x 30 mm, all at one height: two-way exchange through each slot
Cd, w, h, n = 0.6, 0.004, 0.030, 16
def vent_W(dT):
    q = n * Cd / 3 * w * h**1.5 * math.sqrt(g * dT / Tamb)
    return rho * cp * q * dT
def rise(P):
    lo, hi = 0.0, 100.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if UA * m + vent_W(m) < P else (lo, m)
    return m
keys = list(src)
print("walls UA %.2f W/K (area %.3f m2)" % (UA, A_wall))
for name, idx in cases.items():
    col = 2 if "busy" in name else 0
    P = sum(src[keys[i]][col] for i in idx)
    dT = rise(P)
    print("%-24s %5.1f W  air rise %4.1f K  (walls %4.1f W, vents %3.1f W)" % (name, P, dT, UA * dT, vent_W(dT)))
# a small 40 mm fan exhausting through the slots, 0.002 m3/s (about 4 CFM)
for P in (8.0, 14.0):
    print("fan 0.002 m3/s, %4.1f W: air rise %.1f K" % (P, P / (UA + rho * cp * 0.002)))
