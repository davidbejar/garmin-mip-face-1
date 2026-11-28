import Toybox.Complications;
import Toybox.Lang;

//! Long press (touch and hold) on the face opens the matching watch screen
//! (design/spec.md §12). Exactly three targets, each its drawn box: the
//! heart-rate box, the date block and the side panel. Anywhere else the
//! press is not handled, as before.
module LongPress {

    //! The complication a press at (x, y) opens, or null for none.
    //! Each rect is [x, y, w, h, ...] in screen pixels, as drawn, so the hit
    //! area is the box's full rectangle (the 7-8 px rounded corners included).
    function target(x as Number, y as Number, heart as Array<Number>, date as Array<Number>,
                    side as Array<Number>) as Complications.Type? {
        if (inside(x, y, heart)) {
            return Complications.COMPLICATION_TYPE_HEART_RATE;
        }
        if (inside(x, y, date)) {
            return Complications.COMPLICATION_TYPE_CALENDAR_EVENTS;
        }
        if (inside(x, y, side)) {
            return Complications.COMPLICATION_TYPE_BATTERY;
        }
        return null;
    }

    function inside(x as Number, y as Number, rect as Array<Number>) as Boolean {
        return x >= rect[0] && x < rect[0] + rect[2] && y >= rect[1] && y < rect[1] + rect[3];
    }
}
