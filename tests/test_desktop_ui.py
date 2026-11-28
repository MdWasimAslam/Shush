"""Regression tests for shüsh Quiet Cut / Carbon UI widgets and window integration."""

from pathlib import Path
import tempfile

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from voxlock.desktop import ShushWindow
from voxlock.desktop_ui import ChoiceCard, HeroBars, ModernDropdown, SegmentedControl, StepBars, Toast, ToggleSwitch
from voxlock.desktop_windows import parse_vbcable_zip_url, running_call_app

_APP = QApplication.instance() or QApplication([])


def test_modern_dropdown_selection_and_search():
    dd = ModernDropdown("mic")
    for i in range(8):
        dd.addItem(f"Microphone Device {i}", i)
    dd.setCurrentIndex(3)
    assert dd.currentData() == 3
    assert dd.findData(6) == 6

    dd.showPopup()
    assert dd._popup.isVisible()
    assert dd._popup.search.isVisible()
    dd._popup.search.setText("Device 6")
    assert dd._popup._model.rowCount() == 1
    assert dd._popup._indices == [6]

    QTest.keyClick(dd._popup.search, Qt.Key.Key_Escape)
    assert not dd._popup.isVisible()


def test_modern_dropdown_keyboard_navigation():
    dd = ModernDropdown("mic")
    for i in range(4):
        dd.addItem(f"Mic {i}", i)
    dd.setCurrentIndex(0)
    dd.showPopup()
    QTest.keyClick(dd._popup.list, Qt.Key.Key_Down)
    QTest.keyClick(dd._popup.list, Qt.Key.Key_Down)
    QTest.keyClick(dd._popup.list, Qt.Key.Key_Return)
    assert not dd._popup.isVisible()
    assert dd.currentData() == 2


def test_toggle_switch_and_segmented():
    sw = ToggleSwitch("Noise")
    events = []
    sw.toggled.connect(events.append)
    sw.click()
    assert sw.isChecked() is True
    assert events == [True]

    seg = SegmentedControl((("a", "Alpha", None), ("b", "Beta", None), ("c", "Gamma", None)))
    seg.resize(360, 36)
    seg.set_current("a", animate=False)
    old_x = seg._pill_x
    QTest.keyClick(seg, Qt.Key.Key_Right)
    assert seg.current_key() == "b"
    QTest.qWait(240)
    assert seg._pill_x > old_x + 40
    seg.set_item_visible("c", False)
    QTest.keyClick(seg, Qt.Key.Key_Right)
    assert seg.current_key() == "a"


def test_choice_bars_and_window_integration():
    c = ChoiceCard("Auto", "Desc", "Recommended")
    c.setChecked(True)
    assert c.isChecked()
    hb = HeroBars(16)
    hb.setValue(-20)
    assert hb.value() == -20
    sb = StepBars(6)
    sb.set_step(3)

    with tempfile.TemporaryDirectory() as tmp:
        w = ShushWindow(Path(tmp))
        assert w.width() == 416 and w.height() == 744
        w.show()
        assert w.pages.currentWidget() is w.page_by_name["Setup"]
        assert w.nav_wrap.isVisible() is False
        assert w.wizard_step == 0
        w.move_wizard(1)
        assert w.wizard_step == 1
        w.move_wizard(2)
        assert w.wizard_step == 2
        w.complete_setup()
        assert w.pages.currentWidget() is w.page_by_name["Home"]
        assert w.nav_wrap.isVisible() is True

        w.show_toast("Test notification")
        assert w.toast.isVisible()

        w.tray_noise.setChecked(True)
        assert w.noise.isChecked() is True
        w.isolate_pref.setChecked(False)
        assert w.tray_isolate.isChecked() is False

        w.change_theme("dark")
        assert w.dark is True
        w.change_theme("light")
        assert w.dark is False
        w.change_theme("system")
        assert w.theme_preference == "system"
        w.show_page("Settings")
        w.auto_call.setChecked(True)
        assert w.call_apps_row.isVisible() is True
        assert w.settings.value("auto_start_calls", False, type=bool) is True
        assert w.hotkey_pref.isChecked() is True
        assert w.hotkey_row.isVisible() is True
        copied = {}
        class _DummyClipboard:
            def setText(self, text):
                copied["text"] = text
        orig_clipboard = QApplication.clipboard
        QApplication.clipboard = staticmethod(lambda: _DummyClipboard())
        try:
            w.copy_diagnostics()
        finally:
            QApplication.clipboard = orig_clipboard
        assert "Mode:" in copied["text"]
        assert w.tray_relock is not None
        assert not w._tray_badge_icon("active").isNull()
        assert not w._tray_badge_icon("listening").isNull()

        w.closing = True
        w.close()
        w2 = ShushWindow(Path(tmp))
        assert w2.pages.currentWidget() is w2.page_by_name["Home"]
        w2.closing = True
        w2.close()


def test_windows_helpers():
    res = running_call_app()
    assert res is None or isinstance(res, str)
    html = '<a href="https://download.vb-audio.com/Download_CABLE/VBCABLE_Driver_Pack46.zip">Download</a>'
    assert parse_vbcable_zip_url(html) == "https://download.vb-audio.com/Download_CABLE/VBCABLE_Driver_Pack46.zip"
    assert parse_vbcable_zip_url("no match").endswith(".zip")
