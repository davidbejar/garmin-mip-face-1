import Toybox.Complications;
import Toybox.Lang;
import Toybox.Math;
import Toybox.Test;

//! Unit tests (Run No Evil). Built only with `./build.sh test` (monkeyc
//! --unit-test); the :test annotation strips this module from debug and
//! release builds, so it costs no memory on the watch.
(:test)
module UnitTests {

    //! year, month, day, ISO weekday (1 = Monday), expected ISO week.
    //! Generated with Python's datetime.isocalendar(): 28 Dec - 4 Jan for
    //! 2015/16 to 2032/33, plus leap days and century years.
    const WEEK_CASES = [
        2015, 12, 28, 1, 53, 2015, 12, 29, 2, 53, 2015, 12, 30, 3, 53, 2015, 12, 31, 4, 53,
        2016, 1, 1, 5, 53, 2016, 1, 2, 6, 53, 2016, 1, 3, 7, 53, 2016, 1, 4, 1, 1,
        2016, 12, 28, 3, 52, 2016, 12, 29, 4, 52, 2016, 12, 30, 5, 52, 2016, 12, 31, 6, 52,
        2017, 1, 1, 7, 52, 2017, 1, 2, 1, 1, 2017, 1, 3, 2, 1, 2017, 1, 4, 3, 1,
        2017, 12, 28, 4, 52, 2017, 12, 29, 5, 52, 2017, 12, 30, 6, 52, 2017, 12, 31, 7, 52,
        2018, 1, 1, 1, 1, 2018, 1, 2, 2, 1, 2018, 1, 3, 3, 1, 2018, 1, 4, 4, 1,
        2018, 12, 28, 5, 52, 2018, 12, 29, 6, 52, 2018, 12, 30, 7, 52, 2018, 12, 31, 1, 1,
        2019, 1, 1, 2, 1, 2019, 1, 2, 3, 1, 2019, 1, 3, 4, 1, 2019, 1, 4, 5, 1,
        2019, 12, 28, 6, 52, 2019, 12, 29, 7, 52, 2019, 12, 30, 1, 1, 2019, 12, 31, 2, 1,
        2020, 1, 1, 3, 1, 2020, 1, 2, 4, 1, 2020, 1, 3, 5, 1, 2020, 1, 4, 6, 1,
        2020, 12, 28, 1, 53, 2020, 12, 29, 2, 53, 2020, 12, 30, 3, 53, 2020, 12, 31, 4, 53,
        2021, 1, 1, 5, 53, 2021, 1, 2, 6, 53, 2021, 1, 3, 7, 53, 2021, 1, 4, 1, 1,
        2021, 12, 28, 2, 52, 2021, 12, 29, 3, 52, 2021, 12, 30, 4, 52, 2021, 12, 31, 5, 52,
        2022, 1, 1, 6, 52, 2022, 1, 2, 7, 52, 2022, 1, 3, 1, 1, 2022, 1, 4, 2, 1,
        2022, 12, 28, 3, 52, 2022, 12, 29, 4, 52, 2022, 12, 30, 5, 52, 2022, 12, 31, 6, 52,
        2023, 1, 1, 7, 52, 2023, 1, 2, 1, 1, 2023, 1, 3, 2, 1, 2023, 1, 4, 3, 1,
        2023, 12, 28, 4, 52, 2023, 12, 29, 5, 52, 2023, 12, 30, 6, 52, 2023, 12, 31, 7, 52,
        2024, 1, 1, 1, 1, 2024, 1, 2, 2, 1, 2024, 1, 3, 3, 1, 2024, 1, 4, 4, 1,
        2024, 12, 28, 6, 52, 2024, 12, 29, 7, 52, 2024, 12, 30, 1, 1, 2024, 12, 31, 2, 1,
        2025, 1, 1, 3, 1, 2025, 1, 2, 4, 1, 2025, 1, 3, 5, 1, 2025, 1, 4, 6, 1,
        2025, 12, 28, 7, 52, 2025, 12, 29, 1, 1, 2025, 12, 30, 2, 1, 2025, 12, 31, 3, 1,
        2026, 1, 1, 4, 1, 2026, 1, 2, 5, 1, 2026, 1, 3, 6, 1, 2026, 1, 4, 7, 1,
        2026, 12, 28, 1, 53, 2026, 12, 29, 2, 53, 2026, 12, 30, 3, 53, 2026, 12, 31, 4, 53,
        2027, 1, 1, 5, 53, 2027, 1, 2, 6, 53, 2027, 1, 3, 7, 53, 2027, 1, 4, 1, 1,
        2027, 12, 28, 2, 52, 2027, 12, 29, 3, 52, 2027, 12, 30, 4, 52, 2027, 12, 31, 5, 52,
        2028, 1, 1, 6, 52, 2028, 1, 2, 7, 52, 2028, 1, 3, 1, 1, 2028, 1, 4, 2, 1,
        2028, 12, 28, 4, 52, 2028, 12, 29, 5, 52, 2028, 12, 30, 6, 52, 2028, 12, 31, 7, 52,
        2029, 1, 1, 1, 1, 2029, 1, 2, 2, 1, 2029, 1, 3, 3, 1, 2029, 1, 4, 4, 1,
        2029, 12, 28, 5, 52, 2029, 12, 29, 6, 52, 2029, 12, 30, 7, 52, 2029, 12, 31, 1, 1,
        2030, 1, 1, 2, 1, 2030, 1, 2, 3, 1, 2030, 1, 3, 4, 1, 2030, 1, 4, 5, 1,
        2030, 12, 28, 6, 52, 2030, 12, 29, 7, 52, 2030, 12, 30, 1, 1, 2030, 12, 31, 2, 1,
        2031, 1, 1, 3, 1, 2031, 1, 2, 4, 1, 2031, 1, 3, 5, 1, 2031, 1, 4, 6, 1,
        2031, 12, 28, 7, 52, 2031, 12, 29, 1, 1, 2031, 12, 30, 2, 1, 2031, 12, 31, 3, 1,
        2032, 1, 1, 4, 1, 2032, 1, 2, 5, 1, 2032, 1, 3, 6, 1, 2032, 1, 4, 7, 1,
        2032, 12, 28, 2, 53, 2032, 12, 29, 3, 53, 2032, 12, 30, 4, 53, 2032, 12, 31, 5, 53,
        2033, 1, 1, 6, 53, 2033, 1, 2, 7, 53, 2033, 1, 3, 1, 1, 2033, 1, 4, 2, 1,
        2024, 2, 29, 4, 9, 2024, 3, 1, 5, 9, 2026, 11, 28, 6, 48, 2025, 3, 1, 6, 9,
        2000, 12, 31, 7, 52, 2100, 3, 1, 1, 9,
    ] as Array<Number>;

    (:test)
    function isoWeekMatchesReference(logger as Logger) as Boolean {
        var ok = true;
        for (var i = 0; i < WEEK_CASES.size(); i += 5) {
            var y = WEEK_CASES[i];
            var m = WEEK_CASES[i + 1];
            var d = WEEK_CASES[i + 2];
            var got = DateUtil.isoWeek(y, m, d, WEEK_CASES[i + 3]);
            if (got != WEEK_CASES[i + 4]) {
                logger.error(Lang.format("$1$-$2$-$3$: week $4$, expected $5$", [y, m, d, got, WEEK_CASES[i + 4]]));
                ok = false;
            }
        }
        return ok;
    }

    (:test)
    function isoDayOfWeekMapsSundayToSeven(logger as Logger) as Boolean {
        // Gregorian.Info.day_of_week: 1 = Sunday ... 7 = Saturday.
        var expected = [7, 1, 2, 3, 4, 5, 6] as Array<Number>;
        for (var g = 1; g <= 7; g++) {
            Test.assertEqual(DateUtil.isoDayOfWeek(g), expected[g - 1]);
        }
        return true;
    }

    (:test)
    function leapYearsAndWeeksInYear(logger as Logger) as Boolean {
        Test.assert(DateUtil.isLeapYear(2000));
        Test.assert(DateUtil.isLeapYear(2024));
        Test.assert(!DateUtil.isLeapYear(1900));
        Test.assert(!DateUtil.isLeapYear(2100));
        Test.assert(!DateUtil.isLeapYear(2026));
        Test.assertEqual(DateUtil.dayOfYear(2024, 3, 1), 61);
        Test.assertEqual(DateUtil.dayOfYear(2026, 3, 1), 60);
        Test.assertEqual(DateUtil.dayOfYear(2026, 12, 31), 365);
        // 53-week years: 2015, 2020, 2026, 2032 (Python isocalendar).
        Test.assertEqual(DateUtil.weeksInYear(2015), 53);
        Test.assertEqual(DateUtil.weeksInYear(2020), 53);
        Test.assertEqual(DateUtil.weeksInYear(2026), 53);
        Test.assertEqual(DateUtil.weeksInYear(2032), 53);
        Test.assertEqual(DateUtil.weeksInYear(2021), 52);
        Test.assertEqual(DateUtil.weeksInYear(2025), 52);
        return true;
    }

    const INK = 0x000000;
    const ACCENT = 0xFF5500;

    //! Runs graphBarColours and compares with the expected colours.
    function checkBars(logger as Logger, bpm as Array<Number>, expected as Array<Number>) as Boolean {
        var out = new Array<Number>[bpm.size()];
        ColourRules.graphBarColours(bpm, out, INK, ACCENT);
        for (var i = 0; i < bpm.size(); i++) {
            if (out[i] != expected[i]) {
                logger.error(Lang.format("bar $1$ ($2$ bpm): colour $3$, expected $4$",
                    [i, bpm[i], out[i].format("%06X"), expected[i].format("%06X")]));
                return false;
            }
        }
        return true;
    }

    (:test)
    function graphBarsHighInAccentLowestInBlue(logger as Logger) as Boolean {
        var blue = Palette.HR_LOWEST;
        // >= 100 in the accent, lowest below 100 in blue, the rest in ink.
        return checkBars(logger, [72, 99, 100, 140, 61, 80] as Array<Number>,
                         [INK, INK, ACCENT, ACCENT, blue, INK] as Array<Number>);
    }

    (:test)
    function graphBarsTiedLowestTakesFirst(logger as Logger) as Boolean {
        var blue = Palette.HR_LOWEST;
        return checkBars(logger, [70, 55, 90, 55] as Array<Number>,
                         [INK, blue, INK, INK] as Array<Number>);
    }

    (:test)
    function graphBarsIgnoreMissingSamples(logger as Logger) as Boolean {
        var blue = Palette.HR_LOWEST;
        // bpm 0 = no data: never the lowest bar.
        var ok = checkBars(logger, [0, 64, 0, 70] as Array<Number>,
                           [INK, blue, INK, INK] as Array<Number>);
        return ok && checkBars(logger, [0, 0, 0] as Array<Number>,
                               [INK, INK, INK] as Array<Number>);
    }

    (:test)
    function graphBarsNoBlueWhenAllHigh(logger as Logger) as Boolean {
        return checkBars(logger, [100, 120, 110] as Array<Number>,
                         [ACCENT, ACCENT, ACCENT] as Array<Number>);
    }

    //! True principal phases from PyEphem (tools/moon_check.py): Unix
    //! seconds and the phase (0 new, 0.25 first quarter, 0.5 full, 0.75 last
    //! quarter). Includes 2001 and 2037 to check Float precision far from J2000.
    const MOON_CASES = [
        1793564902, 0.75,   // 2026-11-01 20:28 UTC
        1794207723, 0.0,    // 2026-11-09 07:02
        1794916065, 0.25,   // 2026-11-17 11:47
        1795532009, 0.5,    // 2026-11-24 14:53
        1796105315, 0.75,   // 2026-12-01 06:08
        1796777507, 0.0,    // 2026-12-09 00:51
        1797486156, 0.25,   // 2026-12-17 05:42
        1798075689, 0.5,    // 2026-12-24 01:28
        2127854930, 0.75,   // 2037-06-05 22:48
        2128525800, 0.0,    // 2037-06-13 17:10
        978474694, 0.25,    // 2001-01-02 22:31
        979071865, 0.5      // 2001-01-09 20:24
    ] as Array<Numeric>;

    //! Each computed phase must be within an hour of the true instant, and
    //! the label and percent must match the principal phase.
    (:test)
    function moonPhaseWithinAnHour(logger as Logger) as Boolean {
        var ok = true;
        var hoursPerCycle = 29.530588 * 24;
        for (var i = 0; i < MOON_CASES.size(); i += 2) {
            var unix = MOON_CASES[i] as Number;
            var target = MOON_CASES[i + 1] as Float;
            var p = MoonPhase.phase(unix);
            var diff = p - target;
            if (diff > 0.5) { diff -= 1; }
            if (diff < -0.5) { diff += 1; }
            var hours = diff * hoursPerCycle;
            var label = MoonPhase.label(p);
            var percent = MoonPhase.percentLit(p);
            var expectedPercent = (target == 0.0) ? 0 : (target == 0.5 ? 100 : 50);
            logger.debug(Lang.format("$1$: phase $2$, $3$ h, $4$%, $5$",
                [unix, p.format("%.4f"), hours.format("%+.2f"), percent, MoonPhase.LABELS[label]]));
            if (hours.abs() > 1.0 || label != (target * 8).toNumber()
                    || (percent - expectedPercent).abs() > 1) {
                logger.error("outside tolerance");
                ok = false;
            }
        }
        return ok;
    }

    //! Long-press hit areas at the 260 px spec scale (design/spec.md §2):
    //! heart-rate box 28,154 204x44; date block 98,37 64x40; side panel
    //! 176,84 68x62. Exactly the drawn boxes: the gaps between them do nothing.
    (:test)
    function longPressTargets(logger as Logger) as Boolean {
        var heart = [28, 154, 204, 44, 8] as Array<Number>;
        var date = [98, 37, 64, 40] as Array<Number>;
        var side = [176, 84, 68, 62, 8] as Array<Number>;
        var hr = Complications.COMPLICATION_TYPE_HEART_RATE;
        var cal = Complications.COMPLICATION_TYPE_CALENDAR_EVENTS;
        var bat = Complications.COMPLICATION_TYPE_BATTERY;
        // x, y, expected (-1 = nothing)
        var cases = [
            28, 154, hr,    231, 197, hr,    130, 175, hr,     // heart-rate box corners and middle
            27, 170, -1,    232, 170, -1,    130, 153, -1,    130, 198, -1,
            98, 37, cal,    161, 76, cal,    130, 55, cal,     // date block
            97, 55, -1,     162, 55, -1,     130, 36, -1,     130, 77, -1,
            95, 55, -1,     164, 55, -1,                       // 4 px gaps to moon and Body Battery
            176, 84, bat,   243, 145, bat,   210, 115, bat,    // side panel
            175, 115, -1,   244, 115, -1,    210, 83, -1,     210, 146, -1,
            210, 150, -1,                                      // gap between side panel and heart box
            60, 55, -1,     190, 55, -1,                       // moon and Body Battery boxes
            70, 115, -1,    130, 220, -1,    130, 20, -1       // time, tiles, sun times
        ] as Array<Number>;
        var ok = true;
        for (var i = 0; i < cases.size(); i += 3) {
            var got = LongPress.target(cases[i], cases[i + 1], heart, date, side);
            var expected = cases[i + 2];
            var gotNumber = (got == null) ? -1 : got as Number;
            if (gotNumber != expected) {
                logger.error(Lang.format("($1$, $2$): target $3$, expected $4$", [cases[i], cases[i + 1], gotNumber, expected]));
                ok = false;
            }
        }
        return ok;
    }

    //! MoonPhase.phase() runs from onUpdate(), so it must stay in Float
    //! (a Double would be a heap object). Math.sin and Math.floor are
    //! documented as returning Decimal/Numeric; check they keep Float.
    (:test)
    function moonMathStaysFloat(logger as Logger) as Boolean {
        Test.assert(Math.sin(0.5) instanceof Lang.Float);
        Test.assert(Math.floor(1.5) instanceof Lang.Float);
        var elongation = 12.5 + 6.289 * Math.sin(0.5);
        Test.assert(elongation instanceof Lang.Float);
        Test.assert(MoonPhase.angle(297.8501921, 12, 0.19074912, 9800, 0.5) instanceof Lang.Float);
        return true;
    }

    (:test)
    function moonPercentAndLabels(logger as Logger) as Boolean {
        Test.assertEqual(MoonPhase.percentLit(0.0), 0);
        Test.assertEqual(MoonPhase.percentLit(0.25), 50);
        Test.assertEqual(MoonPhase.percentLit(0.5), 100);
        Test.assertEqual(MoonPhase.percentLit(0.75), 50);
        // Eight labels centred on the principal phases: boundaries at 1/16.
        Test.assertEqual(MoonPhase.label(0.0), 0);      // NEW
        Test.assertEqual(MoonPhase.label(0.06), 0);
        Test.assertEqual(MoonPhase.label(0.07), 1);     // WAX CRES
        Test.assertEqual(MoonPhase.label(0.25), 2);     // 1ST QTR
        Test.assertEqual(MoonPhase.label(0.5), 4);      // FULL
        Test.assertEqual(MoonPhase.label(0.75), 6);     // LAST QTR
        Test.assertEqual(MoonPhase.label(0.93), 7);     // WAN CRES
        Test.assertEqual(MoonPhase.label(0.95), 0);     // NEW again
        return true;
    }
}
