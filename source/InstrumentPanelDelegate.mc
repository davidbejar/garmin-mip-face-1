import Toybox.Complications;
import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

//! Long press opens the watch screen for the pressed box (design/spec.md §12),
//! and the always-on seconds turn off if onPartialUpdate() exceeds the
//! device's power budget (§8).
class InstrumentPanelDelegate extends WatchUi.WatchFaceDelegate {

    private var _view as InstrumentPanelView;

    function initialize(view as InstrumentPanelView) {
        WatchFaceDelegate.initialize();
        _view = view;
    }

    function onPowerBudgetExceeded(powerInfo as WatchUi.WatchFacePowerInfo) as Void {
        _view.disablePartialUpdates();
    }

    //! Touch and hold (WatchFaceDelegate.onPress, API 4.2.0). Returns true
    //! only when a box was pressed and its screen opened; otherwise false, so
    //! the system handles the press as it did before.
    function onPress(clickEvent as WatchUi.ClickEvent) as Boolean {
        var xy = clickEvent.getCoordinates();
        var type = _view.pressTarget(xy[0], xy[1]);
        logPress(xy[0], xy[1], type);
        if (type == null) {
            return false;
        }
        try {
            // Complications.exitTo (API 4.2.0) throws InvalidValueException
            // if no app is associated with the complication.
            Complications.exitTo(new Complications.Id(type));
        } catch (e) {
            return false;
        }
        return true;
    }

    (:debug)
    private function logPress(x as Number, y as Number, type as Complications.Type?) as Void {
        System.println("press x=" + x + " y=" + y + " target=" + type);
    }

    (:release)
    private function logPress(x as Number, y as Number, type as Complications.Type?) as Void {
    }
}
