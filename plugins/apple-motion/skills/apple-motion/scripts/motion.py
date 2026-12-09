#!/usr/bin/env python3
"""Apple-style motion helpers. Standard library only.

  motion.py spring <duration> <bounce> [--velocity V] [--points N]
      Apple duration/bounce -> mass/stiffness/damping, settle time, CSS linear().
      duration > 0, -1 < bounce < 1.
      --velocity is initial velocity in units of total distance per second.
  motion.py scale <width> [inset]      Press scale for a constant edge inset (default 3pt).
  motion.py rubber <x> <dimension> [c] Rubber-band offset for drag x past a limit (c=0.55).
"""
import math
import sys


class UsageError(Exception):
    """Raised for arguments the commands cannot use; the message says which and why."""


def spring_params(duration, bounce):
    """Convert Apple's duration/bounce to (mass, stiffness, damping, damping ratio) for mass 1."""
    if duration <= 0:
        raise UsageError(f"duration must be > 0, got {duration:g}")
    if not -1 < bounce < 1:
        raise UsageError(f"bounce must be between -1 and 1 (exclusive), got {bounce:g}")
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
    """Seconds until the spring stays within eps of its target, capped at limit."""
    last_out = 0.0
    t = 0.0
    while t < limit:
        if abs(position(t, k, zeta, v0) - 1) > eps:
            last_out = t
        t += step
    return last_out + step


def css_number(p):
    """Format a curve sample for CSS: four decimals, no trailing zeros, never -0."""
    text = f"{p:.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def css_linear(k, zeta, v0, total, points):
    """Sample the spring into a CSS linear() easing of points + 1 stops ending at 1."""
    vals = [css_number(position(total * i / points, k, zeta, v0)) for i in range(points + 1)]
    vals[-1] = "1"
    return "linear(" + ", ".join(vals) + ")"


def option(args, name, cast, default):
    """Read a `--name value` option from args, or return default."""
    if name not in args:
        return default
    i = args.index(name)
    if i + 1 >= len(args):
        raise UsageError(f"{name} needs a value")
    return cast(args[i + 1])


def cmd_spring(args):
    """Print spring parameters, settle time, framework configs and a CSS curve."""
    if len(args) < 2:
        raise UsageError("spring needs <duration> <bounce>")
    duration, bounce = float(args[0]), float(args[1])
    v0 = option(args, "--velocity", float, 0.0)
    points = option(args, "--points", int, 40)
    if points < 1:
        raise UsageError(f"--points must be >= 1, got {points}")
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
    """Print the press scale that insets each edge by a constant amount, clamped to 0.90-0.98."""
    w = float(args[0])
    inset = float(args[1]) if len(args) > 1 else 3.0
    if w <= 0:
        raise UsageError(f"width must be > 0, got {w:g}")
    s = min(0.98, max(0.90, (w - 2 * inset) / w))
    print(f"{s:.3f}")


def cmd_rubber(args):
    """Print the rubber-banded offset for a raw drag x past a limit, keeping x's sign."""
    if len(args) < 2:
        raise UsageError("rubber needs <x> <dimension>")
    x, d = float(args[0]), float(args[1])
    c = float(args[2]) if len(args) > 2 else 0.55
    if d <= 0:
        raise UsageError(f"dimension must be > 0, got {d:g}")
    if c <= 0:
        raise UsageError(f"c must be > 0, got {c:g}")
    off = (1 - 1 / (abs(x) * c / d + 1)) * d
    print(f"{math.copysign(off, x):.2f}")


def main(argv):
    """Dispatch to a command; print usage and return 1 on bad input."""
    cmds = {"spring": cmd_spring, "scale": cmd_scale, "rubber": cmd_rubber}
    if len(argv) < 2 or argv[0] not in cmds:
        print(__doc__, file=sys.stderr)
        return 1
    try:
        cmds[argv[0]](argv[1:])
    except (UsageError, ValueError) as err:
        print(f"error: {err}\n{__doc__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
