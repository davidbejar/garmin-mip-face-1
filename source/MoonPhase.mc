import Toybox.Lang;
import Toybox.Math;

//! Moon phase computed from the date (design/spec.md §7): the Moon's
//! elongation from the Sun, from its mean elongation D plus the six largest
//! periodic terms (Meeus, Astronomical Algorithms, ch. 48). Checked against
//! PyEphem with tools/moon_check.py: principal phases 2000-2037 within 0.82 h
//! (the old mean-month method was up to 23 h off), percent lit within 1 point.
module MoonPhase {

    //! 2000-01-01 12:00 UTC (J2000.0) in Unix seconds. TT - UTC (about a
    //! minute) is ignored.
    const J2000 = 946728000;

    const SECONDS_PER_DAY = 86400;

    const RAD_PER_DEG = 0.017453292;

    //! Mean elongation D, Sun's mean anomaly M and Moon's mean anomaly M',
    //! in degrees at J2000 and degrees per day. Each daily rate is split into
    //! whole degrees (exact Number maths, reduced mod 360) and the rest, so
    //! the Float products stay small enough for 32-bit precision until 2038.
    const D_BASE = 297.8501921;
    const D_RATE_WHOLE = 12;
    const D_RATE_REST = 0.19074912;
    const M_BASE = 357.5291092;
    const M_RATE_REST = 0.98560028;
    const MP_BASE = 134.9633964;
    const MP_RATE_WHOLE = 13;
    const MP_RATE_REST = 0.06499295;

    //! Indexed by label(): eight phases centred on the principal phases.
    const LABELS = [
        "NEW", "WAX CRES", "1ST QTR", "WAX GIB",
        "FULL", "WAN GIB", "LAST QTR", "WAN CRES"
    ] as Array<String>;

    //! Position in the cycle: 0 = new, 0.25 = first quarter, 0.5 = full,
    //! 0.75 = last quarter. Number and Float maths only, so it allocates
    //! nothing (it runs once a minute from onUpdate()).
    function phase(unixSeconds as Number) as Float {
        var secs = unixSeconds - J2000;
        var days = secs / SECONDS_PER_DAY;          // whole days (floors: secs >= 0 after 2000)
        var frac = (secs - days * SECONDS_PER_DAY).toFloat() / SECONDS_PER_DAY;
        var d = angle(D_BASE, D_RATE_WHOLE, D_RATE_REST, days, frac);
        var m = angle(M_BASE, 0, M_RATE_REST, days, frac);
        var mp = angle(MP_BASE, MP_RATE_WHOLE, MP_RATE_REST, days, frac);
        var elongation = d
            + 6.289 * Math.sin(mp * RAD_PER_DEG)
            - 2.100 * Math.sin(m * RAD_PER_DEG)
            + 1.274 * Math.sin((2 * d - mp) * RAD_PER_DEG)
            + 0.658 * Math.sin(2 * d * RAD_PER_DEG)
            + 0.214 * Math.sin(2 * mp * RAD_PER_DEG)
            + 0.110 * Math.sin(d * RAD_PER_DEG);
        var cycles = elongation / 360.0;
        return (cycles - Math.floor(cycles)).toFloat();
    }

    //! base + rate * (days + frac) in degrees, with rate = whole + rest.
    function angle(base as Float, whole as Number, rest as Float, days as Number, frac as Float) as Float {
        return ((whole * days) % 360) + rest * days + (whole + rest) * frac + base;
    }

    //! Percent of the disc that is lit, 0-100.
    function percentLit(phase as Float) as Number {
        var lit = (1 - Math.cos(phase * 2 * Math.PI)) / 2;
        return (lit * 100 + 0.5).toNumber();
    }

    //! Index into LABELS.
    function label(phase as Float) as Number {
        return (phase * 8 + 0.5).toNumber() % 8;
    }
}
