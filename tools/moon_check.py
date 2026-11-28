"""Measure the watch's moon-phase maths against an ephemeris.

Ports source/MoonPhase.mc to Python twice: the original mean-month method
("mean") and the corrected method ("meeus"), the latter in 32-bit floats
exactly as the watch does it. Both are compared with PyEphem:

- timing: for every new moon, first quarter, full moon and last quarter
  2000-2037, how far (in hours) the method's phase is from the true phase;
- percent lit: hourly samples, method vs ephem's illuminated fraction.

It also prints reference instants for the unit tests (source/test/).

Setup (any venv):  pip install ephem numpy
Run:               python tools/moon_check.py
"""

import datetime as dt
import math

import ephem
import numpy as np

SYNODIC_DAYS = 29.530588
REFERENCE_NEW_MOON = 947182440        # 2000-01-06 18:14 UTC
J2000_UNIX = 946728000                # 2000-01-01 12:00 UTC (TT - UTC ignored, about a minute)
SECONDS_PER_DAY = 86400
F = np.float32


def mean_phase(unix):
    days = (unix - REFERENCE_NEW_MOON) / 86400.0
    cycles = days / SYNODIC_DAYS
    return cycles - math.floor(cycles)


def meeus_phase(unix):
    """Mirror of MoonPhase.phase() in float32 (Monkey C Float)."""
    secs = unix - J2000_UNIX
    whole = secs // SECONDS_PER_DAY                      # Number (integer) days
    frac = F(secs - whole * SECONDS_PER_DAY) / F(SECONDS_PER_DAY)
    # Each rate is split into a whole-degree part (exact Number maths, reduced
    # mod 360) and a fraction, so the float products stay small.
    def angle(base, rate_int, rate_frac):
        deg = F((rate_int * whole) % 360) + F(rate_frac) * F(whole) + (F(rate_int) + F(rate_frac)) * frac + F(base)
        return F(deg) * F(math.pi / 180)
    d = angle(297.8501921, 12, 0.19074912)               # mean elongation
    m = angle(357.5291092, 0, 0.98560028)                # Sun's mean anomaly
    mp = angle(134.9633964, 13, 0.06499295)              # Moon's mean anomaly
    s = np.sin
    elong = (d * F(180 / math.pi)
             + F(6.289) * s(mp) - F(2.100) * s(m) + F(1.274) * s(F(2) * d - mp)
             + F(0.658) * s(F(2) * d) + F(0.214) * s(F(2) * mp) + F(0.110) * s(d))
    cycles = F(elong) / F(360)
    return float(cycles - np.floor(cycles))


def percent_lit(phase):
    return int((1 - math.cos(phase * 2 * math.pi)) / 2 * 100 + 0.5)


def unix_of(d):
    return int(round((ephem.Date(d).datetime().replace(tzinfo=dt.timezone.utc)).timestamp()))


def true_phases(start, end):
    finders = [(0.0, ephem.next_new_moon), (0.25, ephem.next_first_quarter_moon),
               (0.5, ephem.next_full_moon), (0.75, ephem.next_last_quarter_moon)]
    out = []
    for target, find in finders:
        d = ephem.Date(start)
        while True:
            d = find(d)
            if d > ephem.Date(end):
                break
            out.append((unix_of(d), target))
            d = ephem.Date(d + 1)
    return sorted(out)


def timing_errors(method, phases):
    errs = []
    for unix, target in phases:
        diff = method(unix) - target
        diff = (diff + 0.5) % 1.0 - 0.5                  # wrap to -0.5..0.5
        errs.append(diff * SYNODIC_DAYS * 24)            # hours
    return np.array(errs)


def main():
    phases = true_phases("2000/01/01", "2037/12/31")
    print(f"{len(phases)} principal phases 2000-2037 (PyEphem {ephem.__version__})\n")
    print("Timing error, hours (method phase at the true instant, as time):")
    for name, method in (("mean", mean_phase), ("meeus", meeus_phase)):
        e = timing_errors(method, phases)
        print(f"  {name:6s} max |err| {np.abs(e).max():6.2f} h   95% {np.percentile(np.abs(e), 95):5.2f} h"
              f"   mean {e.mean():+5.2f} h")

    moon = ephem.Moon()
    start = unix_of("2020/01/01")
    worst = {"mean": 0, "meeus": 0}
    for k in range(0, 24 * 366 * 6, 7):                  # every 7 h for 6 years
        u = start + k * 3600
        moon.compute(ephem.Date(dt.datetime.fromtimestamp(u, dt.timezone.utc).replace(tzinfo=None)))
        truth = moon.moon_phase * 100
        for name, method in (("mean", mean_phase), ("meeus", meeus_phase)):
            worst[name] = max(worst[name], abs(percent_lit(method(u)) - truth))
    print("\nPercent lit, max |err| (percentage points), 2020-2025 every 7 h:")
    for name in worst:
        print(f"  {name:6s} {worst[name]:5.2f}")

    print("\nReference instants for the unit tests (unix, target phase, UTC):")
    picks = [p for p in phases if p[0] >= unix_of("2026/11/01")][:8]
    picks += [p for p in phases if p[0] >= unix_of("2037/06/01")][:2]
    picks += [p for p in phases if p[0] >= unix_of("2001/01/01")][:2]
    for unix, target in picks:
        when = dt.datetime.fromtimestamp(unix, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
        print(f"  {unix}, {target}  // {when}  meeus err {timing_errors(meeus_phase, [(unix, target)])[0]:+.2f} h")


if __name__ == "__main__":
    main()
