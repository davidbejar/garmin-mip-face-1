# Watch face design spec: Instrument panel V4a

Target: Garmin fēnix 8 Solar 47mm. Round 260 × 260 px memory-in-pixel (MIP) screen, 64 colours, always on.

Design source: Claude Design canvas, page "Instrument panel v4", frame "V4a · Three tiles"
https://claude.ai/artifact/568ZMQVgjau2dtufr7cgr7

Mockups in this folder (export them from the canvas as PNG):
- `v4a-normal.png`: frame "V4a · Three tiles"
- `v4a-targets-met.png`: frame "State · Targets met"
- `v4a-running-low.png`: frame "State · Running low"

## 1. Coordinates

All numbers below are pixels on a 260 × 260 canvas, origin top-left. In code, multiply by
`dc.getWidth() / 260.0` so the layout scales to other screen sizes. Never hard-code pixels.

The visible area is a circle of radius 130 centred at (130, 130). Nothing may be drawn outside it.

## 2. Layout

| # | Element | x | y | w | h | Content |
|---|---------|---|---|---|---|---------|
| 1 | Sun times row | centred | 15 | auto | 15 | Sunrise icon + time, 10 px gap, sunset icon + time |
| 2 | Moon box | 40 | 39 | 54 | 36 | Outlined box. Moon-phase icon + percent lit; phase label below |
| 3 | Date block | 98 | 37 | 64 | 40 | Filled box. Line 1 weekday + day ("MON 16"); line 2 month ("NOVEMBER") |
| 4 | Body Battery box | 166 | 39 | 54 | 36 | Outlined box. Bolt icon + value; label "BODY BAT" below |
| 5 | Time | 16 | 84 | auto | 62 | HH:MM. Digit tops at y ≈ 96, baseline at y ≈ 141 |
| 6 | Week number | 3 px right of time | 94 | auto | 11 | "WK 47". Its top lines up with the tops of the time digits |
| 7 | Seconds | 3 px right of time | 126 | auto | 16 | Two digits. Shares the time's baseline (y ≈ 141) |
| 8 | Side panel | 176 | 84 | 68 | 62 | Outlined box. Battery icon + days ("11d"); bar 48 × 4 below; sun icon + solar percent below that |
| 9 | Heart-rate box | 28 | 154 | 204 | 44 | Outlined box, padding 6 top/bottom and 8 left/right. Left: heart icon + current heart rate, label "REST 52" below. Right: bar graph |
| 10 | Tile row | 52 | 202 | 156 | ~40 | Three equal columns of 52. Each: icon on top, value below |

Tile row columns, left to right:
1. Calories: flame icon, value (for example "1,847").
2. Steps: steps icon, value (for example "8,412"), then a 40 × 4 progress bar under the value.
3. Distance: pin icon, value with one decimal (for example "6.1") followed by a small "KM".

Steps must stay in the middle column. The screen narrows at the bottom, and a bar under a side column would be cut off by the round edge.

Boxes: outline 2 px on the device (1.5 px in the mockup), corner radius 7 (boxes 2 and 4) or 8 (boxes 8 and 9). The date block is filled, radius 7.

## 3. Type

The mockup uses stand-in fonts: Barlow Condensed for numbers and Barlow for small labels (both SIL Open Font License).
On the watch, start with Garmin system fonts and compare against the mockups. If the match is poor, convert the stand-ins to
bitmap fonts (digits and the few letters needed only, to save memory).

| Use | Mockup size (px) | Weight |
|-----|------------------|--------|
| Time | 64 | Semi-bold, condensed |
| Current heart rate | 20 | Bold, condensed |
| Battery days | 19 | Bold, condensed |
| Date line 1, Body Battery value | 18 | Bold, condensed |
| Seconds, moon percent, tile values | 16 | Bold, condensed |
| Sun times, solar percent | 14 | Bold, condensed |
| Week number | 11 | Semi-bold, normal width |
| Date line 2 (month) | 9 | Bold, letter-spaced |
| Box labels, "REST 52", "KM" | 8.5 | Bold |

Week number (changed 2026-11-16): drawn in the same hard-edged 7 px label font as the month and box labels, in the text
colour. At 11 px it is 30-31 px wide and runs into the side panel at wide times such as 04:44.

The 8.5 px labels are at the limit of legibility on this screen. Check them in the simulator and on the watch.
If they are hard to read, use the smallest system font, or drop the labels and rely on the icons.

## 4. Icons

Ten icons, 12–14 px: sunrise, sunset, moon phase, bolt (Body Battery), battery, sun (solar), heart, flame (calories),
steps, pin (distance). Several change colour (section 6), so build them as an icon font or draw them in code, so the
colour can be set at draw time. Do not use pre-coloured bitmaps.

The moon icon shows the current phase: a circle outline in the text colour, with the unlit part filled.

## 5. Colours

Use only the 64 MIP colours: each of red, green and blue is 00, 55, AA or FF.

| Role | Value |
|------|-------|
| Background | #FFFFFF |
| Text colour (setting) | default #000000; options #000000 (black), #000055 (navy), #550055 (dark purple) |
| Accent (setting) | default #FF5500; options #FF5500 (orange), #AA00AA (magenta), #FFAA00 (amber) |
| Small labels | #555555 (except the REST / MAX heart-rate label: text colour, changed 2026-11-21 because grey was too light on the watch) |
| Bar track (unfilled part) | #AAAAAA |
| Date block text | #FFFFFF |
| Red: icons and bars | #FF0000 |
| Red: numbers | #AA0000 |
| Green: icons and bars | #00AA00 |
| Green: numbers | #005500 |
| Lowest heart-rate bar | #0055FF |

Default colouring: all text, outlines, the date block fill, and the battery, bolt, steps, pin and moon icons use the
text colour. The heart, flame and sun icons use the accent.

Sunrise and sunset icons (changed 2026-11-16, not in the mockups): a solid half-sun in the accent colour on a horizon line,
with a triangle above it (up for sunrise, down for sunset). Triangle and horizon use the text colour. The steps bar fill uses the accent. The battery bar fill uses the text colour.

## 6. Colour rules

| Field | Condition | Effect |
|-------|-----------|--------|
| Heart-rate bars | value ≥ 100 bpm | Bar in accent |
| Heart-rate bars | the lowest bar in the graph (first one if tied), if below 100 | Bar in #0055FF |
| Watch battery | days remaining < 4 | Icon and bar #FF0000, number #AA0000 |
| Solar | intensity > 75 | Icon #00AA00, number #005500 |
| Body Battery | value > 70 | Icon #00AA00, number #005500 |
| Body Battery | value < 15 | Icon #FF0000, number #AA0000 |
| Steps bar | steps ≥ step goal | Bar fill #00AA00 |

Otherwise each field uses its default colouring from section 5.

## 7. Data

API names marked (check) are from memory. Confirm each against the Connect IQ API docs before using it.

| Field | Source | Format | When there is no data |
|-------|--------|--------|------------------------|
| Time | `System.getClockTime()`; always 24-hour, whatever the device setting (decided 2026-11-16) | HH:MM | n/a |
| Seconds | `System.getClockTime().sec` | two digits | hidden in low power |
| Date | `Time.Gregorian.info()` (check) | "MON 16" / "NOVEMBER" | n/a |
| Week number | computed: ISO 8601 week | "WK 47" | n/a |
| Sunrise, sunset | Complications `SUNRISE` and `SUNSET`, or `Weather.getSunrise` / `getSunset` with last known position (check) | HH:MM | "--:--" |
| Moon phase | computed from the date: the Moon's elongation from its mean elongation plus the six largest periodic terms (Meeus ch. 48), within about an hour (1.2.0; was the mean synodic month, up to a day off) | percent lit + label | n/a |
| Body Battery | Complication `BODY_BATTERY`, or latest sample from `SensorHistory.getBodyBatteryHistory` | 0–100 | "--" |
| Battery days | `System.getSystemStats().batteryInDays` | whole days + "d" | fall back to `battery` percent + "%" |
| Battery bar | `System.getSystemStats().battery` | fill = percent / 100 | empty bar |
| Solar intensity | `System.getSystemStats().solarIntensity` (0–100; null without solar; negative when not charging) | percent; show 0% when negative | "--" |
| Current heart rate | `Activity.getActivityInfo().currentHeartRate` (check), else latest `SensorHistory` sample | bpm | "--" |
| Resting heart rate | `UserProfile.getProfile().averageRestingHeartRate` (7-day average); fall back to `restingHeartRate` | "REST 52" | "REST --" |
| Heart-rate graph | `SensorHistory.getHeartRateHistory`, last 4 hours | 24 bars, see below | bar omitted |
| Calories | `ActivityMonitor.getInfo().calories` | thousands separator | "--" |
| Steps | `ActivityMonitor.getInfo().steps` and `.stepGoal` | thousands separator; bar = steps / goal, capped at 1 | "--", empty bar |
| Distance | `ActivityMonitor.getInfo().distance` (check the unit) | km with one decimal; follow the device distance-unit setting (KM or MI) | "--" |

Moon labels: NEW, WAX CRES, 1ST QTR, WAX GIB, FULL, WAN GIB, LAST QTR, WAN CRES.

### Heart-rate graph

- 24 bars, oldest on the left. Each bar covers 10 minutes; use the highest sample in that window.
- On the device: bar 3 px wide, 2 px gap (118 px total), bottom-aligned, right-aligned inside the box.
- Height = 3 + (bpm − 50) / 80 × 25, clamped to 3–28 px.
- The amount of history is device dependent. Check in the simulator how far back the data goes. If it is less than 4 hours,
  shorten the window and keep 24 bars.
- Rebuild the bar data at most once a minute, and not inside `onUpdate()` if it allocates.

## 8. Low power

- The screen stays on. Redraw the full face once a minute.
- Seconds are always on (changed 2026-11-16 at the owner's request; replaces "hide the seconds in low power"):
  draw them with `onPartialUpdate`, clipped to the seconds area only. If `onPowerBudgetExceeded` is called,
  stop partial updates and hide the seconds in low power.

## 9. Settings

- Text colour and accent colour (options in section 5). Changed 2026-11-16: the option lists avoid the colour-rule
  colours (red, green, blue) so warnings and targets always stand out. The earlier lists included dark green, dark
  red, blue, red and green, which made some rules invisible.
- Heart-rate label (added 2026-11-16): "REST nn" (7-day average resting heart rate, default) or "MAX nn" (highest
  reading in the graph's 4-hour window, i.e. the tallest bar). "MAX --" when the graph has no data.
- Time font (added 2026-11-20; picked from previews rendered by `tools/preview`). Hours and minutes only; the
  seconds and week number keep their fonts. Every option fits the classic time's box (digits at most 47 px, widest
  time at most 127 px, baseline 141), and the week number's top follows the digit tops.
  - Classic (default): Barlow Condensed SemiBold, 47 px digits.
  - Bold: Saira Condensed ExtraBold, 41 px digits.
  - LCD: Casio-style 7-segment digits drawn in code, 47 px, slanted, hard edges.
  - Dot matrix: 5×7 grid of round anti-aliased dots drawn in code, 45 px. The zero is slashed and the 1 has a wide
    foot (after the BRAZEN "GHOSTLINE" face).
  - Handwritten: Kalam Bold, 44 px digits, glyphs narrowed to 83.8 % so the widest time still fits (changed 2026-11-21;
    was 35 px at full width, which looked short next to the other styles).
- Rubber duck mode (added 2026-11-20): Off (default) or On. When on, every 2 in the hours and minutes (nothing
  else) is drawn as a rubber duck in the 2's own box: yellow body (0xFFFF00), orange beak (0xFF5500, fixed, not the
  accent), outlined in the text colour. The duck is as tall as the digits and no wider than the 2. It has a round
  head, a tall body and a thin neck only where the digits are taller than head plus body. In the LCD font it slants
  with the digits.
- Snowman mode (added 2026-11-26; option S4, picked from previews rendered by `tools/preview/snowman.py`): Off
  (default) or On, independent of rubber duck mode. When on, every 8 in the hours and minutes (nothing else) is drawn
  as a snowman in the 8's own box: two balls in ice blue (0xAAFFFF), a top hat in the text colour with a red band
  (0xFF0000), an orange carrot nose (0xFF5500), and two eyes and three buttons in the text colour. The balls, hat
  and nose are outlined 2 px in the text colour; the band sits on two whole pixel rows so it stays red. The snowman, outline included, is as tall as the digits and no wider than the 8; a short
  cell (Bold) first lowers the hat, then shrinks the head. In the LCD font it slants with the digits and its buttons
  are 2 px dots. The red band is an explicit exception, by the owner, to keeping the colour-rule red out of the
  settings' colours: it is part of the drawing, not a status cue.
- Available on the watch (system Watch Face menu, via `getSettingsView`), in the simulator's settings editor, and in
  Garmin Connect for store installs.
- Prefer on-device settings so they can be tested by sideloading. Supporting the fēnix 8 native watch face editor is a later step.

## 10. Permissions (check each)

Sensor history, user profile, and complications (subscriber) are likely needed. Positioning is needed only if sunrise and
sunset are computed from location instead of read from complications.

## 11. Done when

- [ ] Simulator screenshot matches `v4a-normal.png` in layout and proportions.
- [ ] All colour rules in section 6 work (test with simulated data).
- [ ] Every field shows its fallback when its data is null.
- [ ] Nothing is clipped by the round edge.
- [ ] Low power hides the seconds and redraws once a minute.
- [ ] Builds for `fenix8solar47mm` with no warnings. (Confirm the exact device ID in `manifest.xml`.)

## 12. Long press

Added 2026-11-28 for 1.2.0, decided by the owner on 2026-11-26 and 2026-11-28.

Touch and hold on the face opens the matching watch screen. There are exactly three targets:

| Area | Hit area (260 px spec) | Opens |
|------|------------------------|-------|
| Heart-rate box | 28, 154, 204 × 44 | Complication `HEART_RATE` |
| Date block | 98, 37, 64 × 40 | Complication `CALENDAR_EVENTS` |
| Side panel | 176, 84, 68 × 62 | Complication `BATTERY` |

- **Hit area:** exactly the drawn box, as its full rectangle, rounded corners included. There is no margin, and the
  4 px gaps between boxes do nothing.
- **Everywhere else:** the press isn't handled (`onPress` returns false), as before 1.2.0.
- **Setting:** none; long press is always on.
- **APIs:** `WatchFaceDelegate.onPress` (API 4.2.0), `ClickEvent.getCoordinates`, and `Complications.exitTo` with
  `new Complications.Id(type)` (API 4.2.0). All are confirmed for the fēnix 8 Solar 47mm. `exitTo` throws
  `InvalidValueException` when no app is associated with the complication. The face catches it and returns false.
- **What each screen is** depends on the watch firmware. In the simulator they are "Heart Rate", "Next Event Time"
  and "Battery".
- **Checked on the watch** by the owner on 2026-11-30 with the 1.2.0 store release: the real screens, long press
  in low power, and with touch turned off in the watch settings. All work as intended.
