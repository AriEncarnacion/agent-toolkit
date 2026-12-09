#!/usr/bin/env python3
"""Apple-style motion helpers. Standard library only.

  motion.py spring <duration> <bounce> [--velocity V] [--points N]
      Apple duration/bounce -> mass/stiffness/damping, settle time, CSS linear().
      --velocity is initial velocity in units of total distance per second.
  motion.py scale <width> [inset]      Press scale for a constant edge inset (default 3pt).
  motion.py rubber <x> <dimension> [c] Rubber-band offset for drag x past a limit (c=0.55).
"""
import math
import sys


def spring_params(duration, bounce):
    k = (2 * math.pi / duration) ** 2
    zeta = 1 - bounce if bounce >= 0 else 1 / (1 + bounce)
    c = 4 * math.pi * zeta / duration
    return 1.0, k, c, zeta


def position(t, k, zeta, v0=0.0):
    """Progress 0 -> 1 for a unit-mass spring starting at 0 with velocity v0."""
    w0 = math.sqrt(k)
    u0 = -1.0
    if abs(zeta - 1) < 1e-9:
        u = math.exp(-w0 * t) * (u0 + (v0 + w0 * u0) * t)
    elif zeta < 1:
        wd = w0 * math.sqrt(1 - zeta ** 2)
        u = math.exp(-zeta * w0 * t) * (
            u0 * math.cos(wd * t) + (v0 + zeta * w0 * u0) / wd * math.sin(wd * t))
    else:
        s = math.sqrt(zeta ** 2 - 1)
        r1, r2 = -w0 * (zeta - s), -w0 * (zeta + s)
        c2 = (v0 - r1 * u0) / (r2 - r1)
        c1 = u0 - c2
        u = c1 * math.exp(r1 * t) + c2 * math.exp(r2 * t)
    return 1 + u


def settle_time(k, zeta, v0=0.0, eps=0.001, step=0.001, limit=10.0):
    last_out = 0.0
    t = 0.0
    while t < limit:
        if abs(position(t, k, zeta, v0) - 1) > eps:
            last_out = t
        t += step
    return last_out + step


def css_linear(k, zeta, v0, total, points):
    vals = []
    for i in range(points + 1):
        p = position(total * i / points, k, zeta, v0)
        vals.append(f"{p:.4f}".rstrip("0").rstrip(".") or "0")
    vals[-1] = "1"
    return "linear(" + ", ".join(vals) + ")"


def cmd_spring(args):
    duration, bounce = float(args[0]), float(args[1])
    v0 = float(args[args.index("--velocity") + 1]) if "--velocity" in args else 0.0
    points = int(args[args.index("--points") + 1]) if "--points" in args else 40
    m, k, c, zeta = spring_params(duration, bounce)
    total = settle_time(k, zeta, v0)
    peak = max(position(total * i / 400, k, zeta, v0) for i in range(401))
    print(f"duration {duration}s  bounce {bounce}")
    print(f"mass {m:g}  stiffness {k:.1f}  damping {c:.2f}  dampingRatio {zeta:.3f}")
    print(f"settles (0.1%) in {total * 1000:.0f}ms  overshoot {max(0.0, peak - 1) * 100:.1f}%")
    print(f"motion: {{ type: \"spring\", mass: 1, stiffness: {k:.1f}, damping: {c:.2f} }}")
    print(f"react-spring: {{ mass: 1, tension: {k:.1f}, friction: {c:.2f} }}")
    print(f"css: {total * 1000:.0f}ms {css_linear(k, zeta, v0, total, points)}")


def cmd_scale(args):
    w = float(args[0])
    inset = float(args[1]) if len(args) > 1 else 3.0
    s = min(0.98, max(0.90, (w - 2 * inset) / w))
    print(f"{s:.3f}")


def cmd_rubber(args):
    x, d = float(args[0]), float(args[1])
    c = float(args[2]) if len(args) > 2 else 0.55
    off = (1 - 1 / (abs(x) * c / d + 1)) * d
    print(f"{math.copysign(off, x):.2f}")


if __name__ == "__main__":
    cmds = {"spring": cmd_spring, "scale": cmd_scale, "rubber": cmd_rubber}
    if len(sys.argv) < 3 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    cmds[sys.argv[1]](sys.argv[2:])
