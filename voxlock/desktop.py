"""shüsh — Quiet Cut / Carbon native Windows desktop application."""

from __future__ import annotations

import ctypes
from functools import partial
from io import BytesIO
from pathlib import Path
import sys
from threading import Event, Thread
import time

import numpy as np
from PySide6.QtCore import QIODevice, QSaveFile, QSettings, QSignalBlocker, QStandardPaths, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QFont, QGuiApplication, QIcon, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QHBoxLayout, QLabel, QMenu, QMessageBox,
    QProgressBar, QPushButton, QScrollArea, QSlider, QStackedWidget, QSystemTrayIcon, QVBoxLayout, QWidget,
)
import sounddevice as audio
import soundfile

from .core import SR, fit_sample, load_audio
from .desktop_model import cached_model, download_model, verify_model
from .desktop_theme import (
    app_icon, apply_windows_titlebar, build_stylesheet, load_app_font, logo_pixmap,
    svg_icon, svg_pixmap, tokens,
)
from .desktop_ui import (
    ChoiceCard, HelpItem, HeroBars, ModernDropdown, OnboardingHero, PowerButton, SegmentedControl,
    StepBars, ThemeCard, Toast, ToggleSwitch, Waveform, button, icon_button,
    label as text_label, panel as card,
)
from .desktop_windows import (
    DesktopInstance, GlobalHotkey, HOTKEY_PRESETS, auto_start_enabled, install_vbcable, running_call_app, set_auto_start,
)
from .realtime import preload
from .live_mic import (
    LiveStatus, PlaybackCursor, capture_audio, compare_recording, local_model_dir,
    play_comparison, play_tracks, record_reference, run_live, verify_route,
)


def is_virtual_cable(name: str) -> bool:
    return any(term in name.casefold() for term in ("vb-audio", "virtual cable", "cable input", "cable output"))


def application_data() -> Path:
    return Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))


def _switch_row(icon_name: str, title: str, subtitle: str, control: QWidget):
    row = QWidget()
    lay = QHBoxLayout(row)
    lay.setContentsMargins(0, 2, 0, 2)
    lay.setSpacing(9)
    icon_lbl = QLabel()
    icon_lbl.setFixedSize(18, 18)
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lay.addWidget(icon_lbl)
    copy = QVBoxLayout()
    copy.setSpacing(1)
    copy.addWidget(text_label(title, "rowTitle"))
    copy.addWidget(text_label(subtitle, "muted"))
    lay.addLayout(copy, 1)
    lay.addWidget(control)
    return row, icon_lbl


class AudioWorker(QThread):
    status = Signal(object)
    failed = Signal(str)
    result = Signal(object)

    def __init__(self, task, parent):
        super().__init__(parent)
        self.task = task
        self.stop = Event()

    def run(self):
        initialized = False
        try:
            ole32 = ctypes.windll.ole32
            result = ole32.CoInitializeEx(None, 0)  # COINIT_MULTITHREADED
            initialized = result >= 0
            if not initialized and (result & 0xFFFFFFFF) != 0x80010106:  # RPC_E_CHANGED_MODE
                raise ctypes.WinError(result)
            value = self.task(stop=self.stop, report=self.status.emit)
            if value is not None and not self.stop.is_set():
                self.result.emit(value)
        except Exception as error:
            if not self.stop.is_set():
                self.failed.emit(str(error))
        finally:
            if initialized:
                ole32.CoUninitialize()


class ShushWindow(QWidget):
    def __init__(self, data_dir: Path | None = None):
        super().__init__()
        self.worker = None
        self.recording = False
        self.testing = False
        self.downloading = False
        self.installing_cable = False
        self.test_result = None
        self.tracks = None
        self.cursor = PlaybackCursor()
        self.playing = None
        self.checking = False
        self.verifying_route = False
        self.route_verified = False
        self.candidate = None
        self.diagnostics_text = ""
        self.audio_initialized = True
        self.closing = False
        self.tray = None
        self.failed = False
        self.dark = False
        self._call_auto_started = False
        self._call_last_seen = 0.0
        self._relock_pending = False
        self._themed_icons: list[tuple[QLabel, str, int]] = []

        if data_dir is None:
            data_dir = application_data()
        self.data_dir = data_dir
        self.profile = data_dir / "voice_reference.wav"
        self.settings = QSettings(str(data_dir / "settings.ini"), QSettings.Format.IniFormat)
        self.project_sample = Path("voice_sample.wav").resolve()
        self.wizard_step = min(2, max(0, self.settings.value("setup_step", 0, type=int)))
        self.font_family = load_app_font()
        self.setObjectName("shush")
        self.setWindowTitle("shüsh")

        self.build_ui()
        self.toast = Toast(self)
        self.build_tray()
        self.call_timer = QTimer(self)
        self.call_timer.setInterval(5000)
        self.call_timer.timeout.connect(self._check_call_app)
        if self.auto_call.isChecked():
            self.call_timer.start()
        self._hotkey = GlobalHotkey(self._on_global_hotkey)
        self._hotkey_installed = False

        QApplication.instance().styleHints().colorSchemeChanged.connect(self.system_theme_changed)

        mode = self.settings.value("voice_mode", "voice" if self.sample_path.is_file() else "auto")
        self._set_voice_mode("voice" if mode == "voice" else "auto", emit=False)
        self.latency.set_current(self.settings.value("chunk_ms", 40, type=int))
        self.restore_option(self.startup, "pass_until_lock", False)
        self.restore_option(self.precision, "precision", "int8")
        self.restore_option(self.call_apps_filter, "call_apps_filter", "all")
        self.restore_option(self.hotkey_preset, "hotkey_preset", "ctrl+shift+m")
        self.call_apps_row.setVisible(self.auto_call.isChecked())
        self.hotkey_row.setVisible(self.hotkey_pref.isChecked())
        self.update_sample()

        try:
            self.load_devices()
        except Exception as error:
            self.set_status("Audio unavailable", str(error), "error")
        for selector, key in ((self.input_selector, "input_name"), (self.output_selector, "output_name")):
            selector.currentIndexChanged.connect(partial(self.device_changed, selector, key))
        self.latency.changed.connect(self.settings_changed)
        self.startup.currentIndexChanged.connect(self.settings_changed)
        self.precision.currentIndexChanged.connect(self.settings_changed)
        self.call_apps_filter.currentIndexChanged.connect(self.settings_changed)
        self.hotkey_preset.currentIndexChanged.connect(self.settings_changed)

        self.update_controls()
        self._sync_hotkey()
        if self.model_dir() is not None:
            Thread(target=self._prewarm_model, daemon=True).start()
        setup_done = self.settings.value("setup_complete", False, type=bool)
        self.show_page("Home" if setup_done else "Setup")

    def build_ui(self):
        self.setMinimumSize(380, 620)
        self.resize(416, 744)
        self.brand_icon = app_icon()
        self.setWindowIcon(self.brand_icon)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Compact app header
        apphead = QWidget()
        ah = QHBoxLayout(apphead)
        ah.setContentsMargins(16, 10, 16, 8)
        ah.setSpacing(7)
        self.logo_lbl = QLabel()
        self.logo_lbl.setFixedSize(114, 31)
        ah.addWidget(self.logo_lbl)
        ah.addStretch()
        self.header_pill = text_label("Ready", "pillOk")
        ah.addWidget(self.header_pill)
        self.header_settings_btn = icon_button("settings", partial(self.show_page, "Settings"), "Settings", 30)
        ah.addWidget(self.header_settings_btn)
        root.addWidget(apphead)

        # 4-tab segmented nav
        self.nav_wrap = QWidget()
        nl = QVBoxLayout(self.nav_wrap)
        nl.setContentsMargins(16, 0, 16, 8)
        self.nav = SegmentedControl((
            ("Home", "Live", "activity"),
            ("Mic Test", "Mic test", "mic"),
            ("Voice Profile", "Voice", "user"),
            ("Settings", "Settings", "settings"),
        ))
        self.nav.changed.connect(self.show_page)
        nl.addWidget(self.nav)
        root.addWidget(self.nav_wrap)

        # Pages
        self.pages = QStackedWidget()
        self.page_by_name = {}
        for title, build in (
            ("Home", self.build_home),
            ("Mic Test", self.build_test),
            ("Voice Profile", self.build_profile),
            ("Settings", self.build_settings),
            ("Setup", self.build_wizard),
            ("Help", self.build_help),
        ):
            view = QWidget()
            view.setObjectName("page")
            content = QVBoxLayout(view)
            content.setContentsMargins(16, 0, 16, 6)
            content.setSpacing(6)
            build(content)
            content.addStretch()
            scroll = QScrollArea()
            scroll.viewport().setObjectName("viewport")
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setWidget(view)
            self.pages.addWidget(scroll)
            self.page_by_name[title] = scroll
        root.addWidget(self.pages, 1)

        # Compact footer
        footer = QFrame()
        footer.setObjectName("footer")
        footer.setFixedHeight(33)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(14, 0, 10, 0)
        fl.setSpacing(6)
        self.foot_dot = QLabel("●")
        self.foot_dot.setStyleSheet("font-size: 9px;")
        fl.addWidget(self.foot_dot)
        self.foot_status = text_label("Protection off", "muted")
        fl.addWidget(self.foot_status, 1)
        self.foot_help = button("Help", partial(self.show_page, "Help"), "ghost", "help")
        self.foot_help.setStyleSheet("font-size: 10.5px; min-height: 22px; padding: 2px 6px;")
        fl.addWidget(self.foot_help)
        root.addWidget(footer)

        self.play_timer = QTimer(self)
        self.play_timer.setInterval(50)
        self.play_timer.timeout.connect(self.update_playhead)

        self.theme_preference = self.settings.value(
            "theme", "dark" if self.settings.value("dark_mode", False, type=bool) else "light", type=str
        )
        self._select_theme_card(self.theme_preference)
        self.apply_theme(self.theme_preference)

    def build_tray(self):
        self._tray_icons: dict[str, QIcon] = {}
        self.tray = QSystemTrayIcon(self.brand_icon, self)
        menu = QMenu(self)
        menu.addAction("Open shüsh", self.restore_window)
        self.tray_toggle = menu.addAction("Start mic", self.toggle)
        self.tray_relock = menu.addAction("Re-lock speaker", self.relock_speaker)
        menu.addSeparator()
        self.tray_isolate = menu.addAction("Background voices")
        self.tray_isolate.setCheckable(True)
        self.tray_isolate.setChecked(self.isolate_pref.isChecked())
        self.tray_isolate.toggled.connect(self.isolate_pref.setChecked)
        self.tray_noise = menu.addAction("Background noise")
        self.tray_noise.setCheckable(True)
        self.tray_noise.setChecked(self.noise.isChecked())
        self.tray_noise.toggled.connect(self.noise.setChecked)
        menu.addSeparator()
        menu.addAction("Quit shüsh", self.request_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_activated)
        self.tray.messageClicked.connect(self.restore_window)
        self.tray.show()
        self.update_tray()

    def _tray_badge_icon(self, state: str) -> QIcon:
        if state == "off":
            return self.brand_icon
        if state not in self._tray_icons:
            pm = self.brand_icon.pixmap(32, 32)
            p = QPainter(pm)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(QColor("#182B24"), 1.5))
            p.setBrush(QColor("#D97706" if state == "listening" else "#B7E35D"))
            p.drawEllipse(19, 19, 11, 11)
            p.end()
            self._tray_icons[state] = QIcon(pm)
        return self._tray_icons[state]

    @property
    def live_session(self) -> bool:
        return self.worker is not None and not (
            self.recording or self.testing or self.downloading or self.checking
            or self.playing or self.verifying_route or self.installing_cable
        )

    def update_tray(self):
        if self.tray is None:
            return
        running = self.worker is not None
        self.tray_toggle.setText("Stop mic" if self.live_session else "Start mic")
        self.tray_toggle.setEnabled((self.live_session and not self.worker.stop.is_set()) or (not running and self.action.isEnabled()))
        self.tray_relock.setEnabled(
            self.live_session and self.isolate_pref.isChecked()
            and self._voice_mode() == "auto" and not self.worker.stop.is_set()
        )
        self.tray_isolate.setEnabled(not running)
        self.tray_noise.setEnabled(not running)
        with QSignalBlocker(self.tray_isolate):
            self.tray_isolate.setChecked(self.isolate_pref.isChecked())
        with QSignalBlocker(self.tray_noise):
            self.tray_noise.setChecked(self.noise.isChecked())
        status = self.status.text() if self.live_session else "Off"
        state = "off" if not self.live_session else ("listening" if status == "Finding your voice" else "active")
        self.tray.setIcon(self._tray_badge_icon(state))
        tooltip = f"shüsh · {status}"
        if self.tray.toolTip() != tooltip:
            self.tray.setToolTip(tooltip)

    def show_toast(self, text: str):
        if hasattr(self, "toast"):
            self.toast.dark = self.dark
            self.toast.show_message(text)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "toast") and self.toast.isVisible():
            self.toast.reposition()

    def tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            self.restore_window()

    def restore_window(self):
        if self.closing:
            return
        self.showNormal() if self.isMinimized() else self.show()
        self.raise_()
        self.activateWindow()

    def request_quit(self):
        self.closing = True
        self.close()

    # ------------------------------------------------------------------ Live
    def build_home(self, layout):
        hero, hl = card(role="hero", margins=(13, 10, 13, 10), spacing=6)
        top = QHBoxLayout()
        top.addWidget(text_label("VOICE PROTECTION", "heroSection"))
        top.addStretch()
        self.relock_btn = button("Re-lock", self.relock_speaker, "heroLink")
        self.relock_btn.hide()
        top.addWidget(self.relock_btn)
        self.live_badge = text_label("Off", "heroPill")
        top.addWidget(self.live_badge)
        hl.addLayout(top)

        body = QHBoxLayout()
        body.setContentsMargins(2, 4, 2, 6)
        body.setSpacing(14)
        self.action = PowerButton(self.toggle)
        body.addWidget(self.action)

        copy = QVBoxLayout()
        copy.setSpacing(3)
        self.status = text_label("Ready when you are.", "heroTitle")
        self.detail = text_label("Keep your voice. Cut out the rest.", "heroMuted")
        self.hero_link = button("Hear the difference ↗", partial(self.show_page, "Mic Test"), "heroLink")
        copy.addWidget(self.status)
        copy.addWidget(self.detail)
        copy.addWidget(self.hero_link, alignment=Qt.AlignmentFlag.AlignLeft)
        body.addLayout(copy, 1)
        hl.addLayout(body)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #435348;")
        hl.addWidget(sep)

        meters = QHBoxLayout()
        meters.setSpacing(14)
        for attr_lbl, attr_bar, title in (("input_db", "input_bars", "Input"), ("output_db", "output_bars", "Processed")):
            col = QVBoxLayout()
            col.setSpacing(4)
            hdr = QHBoxLayout()
            t_lbl = text_label(title, "heroMuted")
            t_lbl.setStyleSheet("font-size: 10px;")
            db_lbl = text_label("—", "heroMuted")
            db_lbl.setStyleSheet("font-size: 10px;")
            hdr.addWidget(t_lbl)
            hdr.addStretch()
            hdr.addWidget(db_lbl)
            col.addLayout(hdr)
            bars = HeroBars(16)
            col.addWidget(bars)
            setattr(self, attr_lbl, db_lbl)
            setattr(self, attr_bar, bars)
            meters.addLayout(col, 1)
        hl.addLayout(meters)
        layout.addWidget(hero)

        # Filters panel
        filters, fl = card(margins=(11, 9, 11, 9), spacing=7)
        fh = QHBoxLayout()
        fh.addWidget(text_label("FILTERS", "section"))
        fh.addStretch()
        fi = QLabel()
        self._themed_icons.append((fi, "sliders", 14))
        fh.addWidget(fi)
        fl.addLayout(fh)

        self.isolate_pref = ToggleSwitch("Background voices")
        self.isolate_pref.setChecked(self.settings.value("isolate_voice", True, type=bool))
        self.isolate_pref.toggled.connect(self.settings_changed)
        rv, iv = _switch_row("users", "Background voices", "Keep the selected speaker", self.isolate_pref)
        self._themed_icons.append((iv, "users", 16))
        fl.addWidget(rv)

        self.noise = ToggleSwitch("Background noise")
        self.noise.setChecked(self.settings.value("suppress_noise", False, type=bool))
        self.noise.toggled.connect(self.settings_changed)
        rn, ino = _switch_row("wind", "Background noise", "Fans, typing and steady sounds", self.noise)
        self._themed_icons.append((ino, "wind", 16))
        fl.addWidget(rn)

        prow = QHBoxLayout()
        prow.addWidget(text_label("Performance", "rowTitle"))
        prow.addStretch()
        self.latency = SegmentedControl(((40, "Balanced", None), (20, "Low delay", None)), compact=True)
        prow.addWidget(self.latency)
        fl.addLayout(prow)
        layout.addWidget(filters)

        # Audio devices panel
        devs, dl = card(margins=(11, 8, 11, 8), spacing=5)
        dh = QHBoxLayout()
        dh.addWidget(text_label("AUDIO DEVICES", "section"))
        dh.addStretch()
        self.refresh = icon_button("refresh", self.refresh_devices, "Refresh devices", 24)
        dh.addWidget(self.refresh)
        dl.addLayout(dh)

        dl.addWidget(text_label("Your microphone", "muted"))
        self.input_selector = ModernDropdown("mic")
        self.input_selector.setAccessibleName("Your microphone")
        dl.addWidget(self.input_selector)

        dl.addWidget(text_label("Send clean audio to", "muted"))
        self.output_selector = ModernDropdown("link")
        self.output_selector.setAccessibleName("Send clean audio to")
        dl.addWidget(self.output_selector)

        rrow = QHBoxLayout()
        rrow.setSpacing(6)
        self.meeting_name = text_label("", "muted")
        rrow.addWidget(self.meeting_name, 1)
        self.setup_arrow = icon_button("arrow", partial(self.show_page, "Setup"), "Open setup", 24)
        rrow.addWidget(self.setup_arrow)
        dl.addLayout(rrow)
        layout.addWidget(devs)

        # Compact prerequisite bar (only shown when model or cable is missing)
        self.setup_bar, sl = card(QHBoxLayout, margins=(10, 6, 10, 6), spacing=6)
        self.setup_text = text_label("", "muted")
        sl.addWidget(self.setup_text, 1)
        self.download_btn = button("Download", self.toggle_download, "primary")
        self.cable_btn = button("Install cable", self.start_install_cable)
        for b in (self.download_btn, self.cable_btn):
            b.setStyleSheet("min-height: 26px; padding: 3px 9px; font-size: 11px;")
            sl.addWidget(b)
        layout.addWidget(self.setup_bar)

    # ------------------------------------------------------------------ Mic Test
    def build_test(self, layout):
        layout.addWidget(text_label("Mic test", "heading"))
        layout.addWidget(text_label("Record once. Compare the same clip.", "body"))

        src, sl = card()
        sl.addWidget(text_label("Test microphone", "muted"))
        self.test_input = ModernDropdown("mic")
        self.test_input.setAccessibleName("Test microphone")
        self.test_input.currentIndexChanged.connect(self.select_wizard_input)
        sl.addWidget(self.test_input)
        layout.addWidget(src)

        rec, rl = card(margins=(12, 14, 12, 14), spacing=6)
        self.test_button = button("", self.toggle_test, "primary", "mic")
        self.test_button.setFixedSize(50, 50)
        self.test_button.setStyleSheet("border-radius: 25px; min-height: 50px; padding: 0;")
        rl.addWidget(self.test_button, alignment=Qt.AlignmentFlag.AlignCenter)
        self.test_title = text_label("Record a 7-second clip", "rowTitle")
        self.test_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.test_status = text_label("Speak naturally, with some background sound.", "muted")
        self.test_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rl.addWidget(self.test_title)
        rl.addWidget(self.test_status)
        layout.addWidget(rec)

        self.compare_panel, cl = card()
        ch = QHBoxLayout()
        ch.addWidget(text_label("Listen back", "rowTitle"), 1)
        self.preview_seg = SegmentedControl(((False, "Original", None), (True, "Processed", None)), compact=True)
        self.preview_seg.set_current(True)
        self.preview_seg.changed.connect(self.select_preview)
        ch.addWidget(self.preview_seg)
        cl.addLayout(ch)

        self.wave = Waveform()
        cl.addWidget(self.wave)

        playline = QHBoxLayout()
        playline.setSpacing(8)
        self.play = icon_button("play", self.toggle_playback, "Play recording", 32)
        self.timeline = QSlider(Qt.Orientation.Horizontal)
        self.timeline.setAccessibleName("Playback position")
        self.timeline.valueChanged.connect(self.seek)
        self.timecode = text_label("0:00 / 0:07", "muted")
        playline.addWidget(self.play)
        playline.addWidget(self.timeline, 1)
        playline.addWidget(self.timecode)
        cl.addLayout(playline)
        self.compare_state = text_label("Record a clip above to compare Original vs Processed.", "muted")
        cl.addWidget(self.compare_state)
        layout.addWidget(self.compare_panel)

        opts, ol = card()
        self.preview_voice = ToggleSwitch("Voice isolation")
        self.preview_voice.setChecked(True)
        self.preview_voice.toggled.connect(lambda _: self.select_preview(True))
        r1 = QHBoxLayout()
        r1.addWidget(text_label("Voice isolation", "rowTitle"), 1)
        r1.addWidget(self.preview_voice)
        ol.addLayout(r1)

        self.preview_noise = ToggleSwitch("Noise reduction")
        self.preview_noise.toggled.connect(lambda _: self.select_preview(True))
        r2 = QHBoxLayout()
        r2.addWidget(text_label("Noise reduction", "rowTitle"), 1)
        r2.addWidget(self.preview_noise)
        ol.addLayout(r2)

        ol.addWidget(text_label("Playback device (preview)", "muted"))
        self.listen_device = ModernDropdown("headphones")
        self.listen_device.setAccessibleName("Playback device")
        self.listen_device.currentIndexChanged.connect(self.update_controls)
        ol.addWidget(self.listen_device)
        layout.addWidget(opts)

        arow = QHBoxLayout()
        arow.setSpacing(7)
        self.save_clip = button("Save recording", self.export_clip)
        self.apply_clip = button("Apply filters", self.apply_preview, "primary")
        arow.addWidget(self.save_clip, 1)
        arow.addWidget(self.apply_clip, 1)
        layout.addLayout(arow)

        self.return_to_setup = button("Continue setup →", self.return_from_test, "primary")
        self.return_to_setup.hide()
        layout.addWidget(self.return_to_setup)

    # ------------------------------------------------------------------ Voice Profile
    def build_profile(self, layout):
        layout.addWidget(text_label("Your voice", "heading"))
        layout.addWidget(text_label("Choose how shüsh knows who to keep.", "body"))

        self.auto_choice = ChoiceCard(
            "Automatic",
            "Identify the speaker during the first seconds of speech. No sample required.",
            "Recommended",
        )
        self.voice_choice = ChoiceCard(
            "Personal voice sample",
            "Use a recording of your voice for a more deliberate target.",
        )
        self.auto_choice.clicked.connect(lambda: self._set_voice_mode("auto"))
        self.voice_choice.clicked.connect(lambda: self._set_voice_mode("voice"))
        layout.addWidget(self.auto_choice)
        layout.addWidget(self.voice_choice)

        sample_card, scl = card()
        sh = QHBoxLayout()
        sh.setSpacing(9)
        uicon = QLabel()
        self._themed_icons.append((uicon, "user", 17))
        sh.addWidget(uicon)
        sc_copy = QVBoxLayout()
        sc_copy.setSpacing(1)
        self.sample_name = text_label("No saved sample", "rowTitle")
        self.sample_sub = text_label("At least 3 seconds of clear speech", "muted")
        sc_copy.addWidget(self.sample_name)
        sc_copy.addWidget(self.sample_sub)
        sh.addLayout(sc_copy, 1)
        self.sample_badge = text_label("Empty", "pill")
        sh.addWidget(self.sample_badge)
        scl.addLayout(sh)

        r1 = QHBoxLayout()
        r1.setSpacing(7)
        self.record_button = button("Record", self.toggle_recording, "primary", "mic")
        self.sample_button = button("Import", self.choose_sample, icon_name="upload")
        r1.addWidget(self.record_button, 1)
        r1.addWidget(self.sample_button, 1)
        scl.addLayout(r1)

        self.settings_review = self.add_voice_review(scl)

        r2 = QHBoxLayout()
        r2.setSpacing(7)
        self.delete_button = button("Delete", self.delete_profile, "danger")
        r2.addWidget(self.delete_button)
        r2.addStretch()
        scl.addLayout(r2)

        self.settings_status = text_label("", "muted")
        scl.addWidget(self.settings_status)
        layout.addWidget(sample_card)

        lock_card, lcl = card()
        lcl.addWidget(text_label("While finding the speaker", "muted"))
        self.startup = ModernDropdown("sliders")
        self.startup.setAccessibleName("While finding the speaker")
        self.startup.addItem("Mute until ready", False)
        self.startup.addItem("Pass through until ready", True)
        lcl.addWidget(self.startup)
        layout.addWidget(lock_card)

    def _set_voice_mode(self, mode: str, *, emit: bool = True):
        self.auto_choice.setChecked(mode == "auto")
        self.voice_choice.setChecked(mode == "voice")
        if emit:
            self.settings_changed()

    def _voice_mode(self) -> str:
        return "voice" if self.voice_choice.isChecked() else "auto"

    # ------------------------------------------------------------------ Settings
    def build_settings(self, layout):
        layout.addWidget(text_label("Settings", "heading"))
        layout.addWidget(text_label("Make shüsh work the way you do.", "body"))

        app_card, al = card()
        al.addWidget(text_label("Appearance", "rowTitle"))
        trow = QHBoxLayout()
        trow.setSpacing(6)
        self.theme_cards: dict[str, ThemeCard] = {}
        for key, title in (("light", "Light"), ("dark", "Dark"), ("system", "System")):
            tc = ThemeCard(key, title)
            tc.clicked.connect(partial(self.change_theme, key))
            self.theme_cards[key] = tc
            trow.addWidget(tc, 1)
        al.addLayout(trow)
        layout.addWidget(app_card)

        gen_card, gl = card()
        gl.addWidget(text_label("GENERAL", "section"))
        self.start_on_login = ToggleSwitch("Start at sign-in")
        try:
            self.start_on_login.setChecked(auto_start_enabled())
        except OSError:
            self.start_on_login.setEnabled(False)
            self.start_on_login.setToolTip("Windows startup settings are unavailable in this session.")
        self.start_on_login.toggled.connect(self.set_start_on_login)
        r1, i1 = _switch_row("power", "Start at sign-in", "Open in the system tray on Windows login", self.start_on_login)
        self._themed_icons.append((i1, "power", 16))

        self.keep_in_tray = ToggleSwitch("Keep running in tray")
        self.keep_in_tray.setChecked(self.settings.value("keep_in_tray", True, type=bool))
        self.keep_in_tray.toggled.connect(self.settings_changed)
        r2, i2 = _switch_row("square", "Keep running in tray", "Minimise to tray when closing the window", self.keep_in_tray)
        self._themed_icons.append((i2, "square", 16))

        self.auto_call = ToggleSwitch("Auto-start for calls")
        self.auto_call.setChecked(self.settings.value("auto_start_calls", False, type=bool))
        self.auto_call.toggled.connect(self.settings_changed)
        r3, i3 = _switch_row("activity", "Auto-start for calls", "Activate when a calling app opens", self.auto_call)
        self._themed_icons.append((i3, "activity", 16))

        self.call_apps_row = QWidget()
        cal = QVBoxLayout(self.call_apps_row)
        cal.setContentsMargins(24, 0, 0, 2)
        cal.setSpacing(4)
        cal.addWidget(text_label("Trigger for", "muted"))
        self.call_apps_filter = ModernDropdown("activity")
        self.call_apps_filter.setAccessibleName("Trigger for")
        self.call_apps_filter.addItem("All call apps (Zoom, Teams, Discord, Slack, Webex)", "all")
        self.call_apps_filter.addItem("Zoom only", "Zoom")
        self.call_apps_filter.addItem("Microsoft Teams only", "Microsoft Teams")
        self.call_apps_filter.addItem("Discord only", "Discord")
        self.call_apps_filter.addItem("Slack only", "Slack")
        self.call_apps_filter.addItem("Webex only", "Webex")
        cal.addWidget(self.call_apps_filter)

        self.hotkey_pref = ToggleSwitch("Global shortcut")
        self.hotkey_pref.setChecked(self.settings.value("global_hotkey", True, type=bool))
        self.hotkey_pref.toggled.connect(self.settings_changed)
        r4, i4 = _switch_row("sliders", "Global shortcut", "Toggle voice protection from any app", self.hotkey_pref)
        self._themed_icons.append((i4, "sliders", 16))

        self.hotkey_row = QWidget()
        hkl = QVBoxLayout(self.hotkey_row)
        hkl.setContentsMargins(24, 0, 0, 2)
        hkl.setSpacing(4)
        hkl.addWidget(text_label("Shortcut", "muted"))
        self.hotkey_preset = ModernDropdown("sliders")
        self.hotkey_preset.setAccessibleName("Global shortcut preset")
        for key, (label_text, _mod, _vk) in HOTKEY_PRESETS.items():
            self.hotkey_preset.addItem(label_text, key)
        hkl.addWidget(self.hotkey_preset)

        for r in (r1, r2, r3, self.call_apps_row, r4, self.hotkey_row):
            gl.addWidget(r)
        layout.addWidget(gen_card)

        mod_card, ml = card()
        ml.addWidget(text_label("MODEL & AUDIO", "section"))
        ml.addWidget(text_label("Model precision", "muted"))
        self.precision = ModernDropdown("sliders")
        self.precision.setAccessibleName("Model precision")
        self.precision.addItem("INT8 · Recommended (74 MB)", "int8")
        self.precision.addItem("FP32 · Full precision (94 MB)", "fp32")
        ml.addWidget(self.precision)

        mrow = QHBoxLayout()
        mcopy = QVBoxLayout()
        mcopy.setSpacing(1)
        mcopy.addWidget(text_label("Model files", "rowTitle"))
        self.model_status = text_label("", "muted")
        mcopy.addWidget(self.model_status)
        mrow.addLayout(mcopy, 1)
        self.model_manage = button("Manage", self.toggle_download)
        mrow.addWidget(self.model_manage)
        ml.addLayout(mrow)

        drow = QHBoxLayout()
        drow.addWidget(text_label("Audio diagnostics", "rowTitle"), 1)
        self.copy_diag_btn = button("Copy", self.copy_diagnostics, "ghost")
        diag_btn = button("View →", lambda: None, "ghost")
        diag_btn.setCheckable(True)
        drow.addWidget(self.copy_diag_btn)
        drow.addWidget(diag_btn)
        ml.addLayout(drow)
        self.diagnostics = text_label("Start protection to inspect audio timing and device warnings.", "muted")
        self.diagnostics.hide()
        diag_btn.toggled.connect(self.diagnostics.setVisible)
        ml.addWidget(self.diagnostics)
        layout.addWidget(mod_card)

        links, ll = card()
        for title, btn_text, slot, role in (
            ("Guided setup", "Open →", partial(self.show_page, "Setup"), "ghost"),
            ("Help & about", "Open →", partial(self.show_page, "Help"), "ghost"),
            ("Reset preferences", "Reset", self.reset_preferences, "danger"),
        ):
            r = QHBoxLayout()
            r.addWidget(text_label(title, "rowTitle"), 1)
            b = button(btn_text, slot, role)
            if title == "Reset preferences":
                self.reset_button = b
            r.addWidget(b)
            ll.addLayout(r)
        layout.addWidget(links)

    def open_model_step(self):
        self.wizard_step = 0
        self.show_page("Setup")

    # ------------------------------------------------------------------ Setup (3 steps)
    def build_wizard(self, layout):
        top = QHBoxLayout()
        top.addWidget(text_label("GETTING STARTED", "section"))
        top.addStretch()
        self.wizard_progress = text_label("1 / 3", "muted")
        top.addWidget(self.wizard_progress)
        layout.addLayout(top)

        self.step_bars = StepBars(3)
        layout.addWidget(self.step_bars)

        self.wiz_hero = OnboardingHero(3)
        layout.addWidget(self.wiz_hero)

        self.wizard_title = text_label("", "heading")
        self.wizard_detail = text_label("", "body")
        layout.addWidget(self.wizard_title)
        layout.addWidget(self.wizard_detail)

        self.steps = QStackedWidget()
        for _ in range(3):
            v = QWidget()
            cl = QVBoxLayout(v)
            cl.setContentsMargins(0, 4, 0, 4)
            cl.setSpacing(8)
            self.steps.addWidget(v)
        layout.addWidget(self.steps)

        # 1: Welcome, Microphone & Model
        s0 = self.steps.widget(0).layout()
        p1, p1l = card()
        p1l.addWidget(text_label("Microphone", "muted"))
        self.wizard_input = ModernDropdown("mic")
        self.wizard_input.currentIndexChanged.connect(self.select_wizard_input)
        p1l.addWidget(self.wizard_input)
        r1 = QHBoxLayout()
        self.check_mic = button("Check mic", self.toggle_mic_check)
        self.mic_refresh = button("Refresh", self.refresh_devices, icon_name="refresh")
        r1.addWidget(self.check_mic, 1)
        r1.addWidget(self.mic_refresh)
        p1l.addLayout(r1)
        self.wizard_meter = HeroBars(20)
        p1l.addWidget(self.wizard_meter)
        s0.addWidget(p1)

        p2, p2l = card()
        mh = QHBoxLayout()
        mh.addWidget(text_label("Voice model", "rowTitle"), 1)
        self.wizard_model_badge = text_label("", "pill")
        mh.addWidget(self.wizard_model_badge)
        p2l.addLayout(mh)
        self.wizard_model = text_label("", "muted")
        p2l.addWidget(self.wizard_model)
        self.dl_bar = QProgressBar()
        self.dl_bar.setRange(0, 100)
        self.dl_bar.setFixedHeight(6)
        self.dl_bar.setTextVisible(False)
        p2l.addWidget(self.dl_bar)
        self.wizard_download = button("Download model", self.toggle_download, "primary", "download")
        p2l.addWidget(self.wizard_download)
        s0.addWidget(p2)

        # 2: Calling apps & virtual cable
        s1 = self.steps.widget(1).layout()
        p5, p5l = card()
        p5l.addWidget(text_label("Virtual cable input", "muted"))
        self.wizard_output = ModernDropdown("link")
        self.wizard_output.currentIndexChanged.connect(self.select_wizard_output)
        p5l.addWidget(self.wizard_output)
        self.wizard_route = text_label("", "rowTitle")
        p5l.addWidget(self.wizard_route)
        r5 = QHBoxLayout()
        self.wizard_cable_help = button("Install VB-CABLE", self.start_install_cable, "primary", "download")
        self.route_check = button("Verify route", self.start_route_check)
        self.copy_meeting = button("Copy", self.copy_meeting_name, icon_name="copy")
        for c in (self.wizard_cable_help, self.route_check, self.copy_meeting):
            r5.addWidget(c)
        p5l.addLayout(r5)
        self.route_feedback = text_label("In your call app, pick the virtual cable's recording device.", "muted")
        p5l.addWidget(self.route_feedback)
        s1.addWidget(p5)
        s1.addWidget(button("Connection instructions", partial(self.show_page, "Help")))

        # 3: Voice mode & optional mic test
        s2 = self.steps.widget(2).layout()
        p3, p3l = card()
        self.wizard_profile = text_label("", "body")
        p3l.addWidget(self.wizard_profile)
        r3 = QHBoxLayout()
        self.wizard_record = button("Record voice (5s)", self.toggle_recording, "primary", "mic")
        r3.addWidget(self.wizard_record, 1)
        r3.addWidget(button("Use Automatic", self.skip_profile))
        p3l.addLayout(r3)
        self.wizard_review = self.add_voice_review(p3l)
        s2.addWidget(p3)

        self.wizard_test = button("Test my mic", self.open_test_from_setup)
        s2.addWidget(self.wizard_test)
        self.hear_note = text_label("Optional: record a short clip to compare Original vs Processed audio.", "muted")
        s2.addWidget(self.hear_note)

        self.wizard_status = text_label("", "muted")
        layout.addWidget(self.wizard_status)

        foot = QHBoxLayout()
        self.wizard_back = button("Back", partial(self.move_wizard, -1), "ghost")
        foot.addWidget(self.wizard_back)
        foot.addWidget(button("Finish later", self.complete_setup, "ghost"))
        foot.addStretch()
        self.wizard_next = button("Continue →", partial(self.move_wizard, 1), "primary")
        foot.addWidget(self.wizard_next)
        layout.addLayout(foot)

    # ------------------------------------------------------------------ Help
    def build_help(self, layout):
        layout.addWidget(text_label("Help & connection", "heading"))
        layout.addWidget(text_label("Use shüsh with your calling apps.", "body"))

        apps, al = card()
        al.addWidget(text_label("Connect your microphone", "rowTitle"))
        al.addWidget(text_label("Choose the virtual cable's recording endpoint, not your physical mic.", "muted"))
        for app_name, path_txt in (
            ("Microsoft Teams", "Settings → Devices → Microphone"),
            ("Zoom", "Settings → Audio → Microphone (set built-in noise suppression to Low)"),
            ("Discord", "User Settings → Voice & Video → Input Device"),
            ("Google Meet", "Settings → Audio → Microphone"),
        ):
            al.addWidget(HelpItem(app_name, path_txt))
        layout.addWidget(apps)

        tr, tl = card()
        tl.addWidget(text_label("Troubleshooting", "rowTitle"))
        tl.addWidget(HelpItem(
            "Microphone not found",
            "Allow desktop apps to access your microphone in Windows Privacy settings, then refresh devices.",
            button("Open Windows microphone settings", self.open_microphone_privacy),
        ))
        tl.addWidget(HelpItem(
            "No virtual cable",
            "Install VB-CABLE to route cleaned audio to calling apps. Devices refresh automatically afterwards.",
            button("Install VB-CABLE", self.start_install_cable, "primary", "download"),
        ))
        tl.addWidget(HelpItem(
            "Model unavailable",
            "Verify or re-download the local ONNX model files in Setup or Settings.",
            button("Manage model", self.open_model_step),
        ))
        layout.addWidget(tr)

        about, abl = card()
        ar = QHBoxLayout()
        ac = QVBoxLayout()
        ac.addWidget(text_label("shüsh / Quiet Cut", "rowTitle"))
        ac.addWidget(text_label("VoxLock local voice isolation · v1.3.1", "muted"))
        ar.addLayout(ac, 1)
        ar.addWidget(text_label("Local ONNX", "pillOk"))
        abl.addLayout(ar)
        layout.addWidget(about)

        layout.addWidget(button("Back to live", partial(self.show_page, "Home")))

    def add_voice_review(self, layout):
        view = QWidget()
        row = QHBoxLayout(view)
        row.setContentsMargins(0, 0, 0, 0)
        listen = button("Listen", self.play_candidate, icon_name="play")
        accept = button("Use sample", self.accept_candidate, "primary", "check")
        row.addWidget(listen, 1)
        row.addWidget(accept, 1)
        layout.addWidget(view)
        view.hide()
        return view, listen, accept

    def complete_setup(self):
        self.settings.setValue("setup_complete", True)
        self.settings.remove("setup_step")
        self.settings.sync()
        self.wizard_step = 0
        self.show_page("Home")

    def show_page(self, name: str):
        if name != "Setup" and not self.settings.value("setup_complete", False, type=bool) and not self.return_to_setup.isVisible():
            self.settings.setValue("setup_complete", True)
            self.settings.remove("setup_step")
            self.settings.sync()
        self.logo_lbl.setVisible(name != "Setup")
        self.nav_wrap.setVisible(name != "Setup")
        self.pages.setCurrentWidget(self.page_by_name[name])
        if name == "Setup":
            self.update_wizard()
        if name in ("Home", "Mic Test", "Voice Profile", "Settings"):
            self.nav.set_current(name, animate=True)

    def _select_theme_card(self, key: str):
        for k, card_btn in self.theme_cards.items():
            card_btn.setChecked(k == key)

    def apply_theme(self, preference: str):
        dark = preference == "dark" or (
            preference == "system"
            and QApplication.instance().styleHints().colorScheme() == Qt.ColorScheme.Dark
        )
        self.dark = dark
        self.setStyleSheet(build_stylesheet(dark, self.font_family))
        apply_windows_titlebar(self, dark)

        t = tokens(dark)
        self.logo_lbl.setPixmap(logo_pixmap(t["ink"], 114, 31, self.devicePixelRatioF()))
        self.nav.dark = dark
        self.nav.update()
        self.latency.dark = dark
        self.latency.update()
        self.preview_seg.dark = dark
        self.preview_seg.update()
        self.action.dark = dark
        self.action.update()
        self.step_bars.dark = dark
        self.step_bars.update()
        self.wizard_meter.dark = dark
        self.wizard_meter.update()
        self.input_bars.dark = dark
        self.input_bars.update()
        self.output_bars.dark = dark
        self.output_bars.update()
        for sw in self.findChildren(ToggleSwitch):
            sw.dark = dark
            sw.update()
        for dd in self.findChildren(ModernDropdown):
            dd.dark = dark
            dd.update()
        for cc in (self.auto_choice, self.voice_choice):
            cc.dark = dark
            cc.update()
        for tc in self.theme_cards.values():
            tc.dark = dark
            tc.update()
        for lbl, icon_name, sz in self._themed_icons:
            lbl.setPixmap(svg_pixmap(icon_name, t["muted"], size=sz, dpr=self.devicePixelRatioF()))
        self.wiz_hero.dark = dark
        self.wiz_hero.update()
        for btn in self.findChildren(QPushButton):
            iname = btn.property("iconName")
            if iname:
                col = t["on"] if btn.objectName() == "primary" else (t["danger"] if btn.objectName() == "danger" else t["ink"])
                btn.setIcon(svg_icon(iname, col, size=15))
        self.wave.dark = dark
        self.wave.update()

    def change_theme(self, key: str | None = None):
        if key:
            self.theme_preference = key
            self._select_theme_card(key)
        self.apply_theme(self.theme_preference)
        self.settings.setValue("theme", self.theme_preference)
        self.settings.sync()

    def system_theme_changed(self):
        if self.theme_preference == "system":
            self.apply_theme("system")

    def move_wizard(self, direction: int):
        if self.worker is not None:
            return
        if self.wizard_step == 2 and direction > 0:
            self.complete_setup()
            return
        self.wizard_step = max(0, min(2, self.wizard_step + direction))
        self.settings.setValue("setup_step", self.wizard_step)
        self.settings.sync()
        self.update_wizard()

    def update_wizard(self):
        step = self.wizard_step
        meta = (
            ("mark", "Quick setup", "Pick your microphone and download the local AI model once."),
            ("link", "Connect to your calls", "Route clean audio through VB-CABLE, then pick its mic in your call app."),
            ("user", "Choose your voice mode", "Automatic works right away. A personal sample or mic test is optional."),
        )
        ic, title, detail = meta[step]
        self.wiz_hero.set_step(step, ic)
        self.step_bars.set_step(step)
        self.wizard_progress.setText(f"{step + 1} / 3")
        self.wizard_title.setText(title)
        self.wizard_detail.setText(detail)
        self.steps.setCurrentIndex(step)
        self.wizard_back.setEnabled(step > 0 and self.worker is None)
        self.wizard_next.setText("Finish & Start" if step == 2 else "Continue →")
        has_mic = self.input_selector.currentData() is not None
        has_model = self.model_dir() is not None
        can_next = step != 0 or (has_mic and has_model)
        self.wizard_next.setEnabled(self.worker is None and can_next)

    def select_wizard_input(self, index: int):
        self.input_selector.setCurrentIndex(index)

    def select_wizard_output(self, index: int):
        self.output_selector.setCurrentIndex(index)

    def sync_device_views(self):
        for source, target in (
            (self.input_selector, self.wizard_input),
            (self.input_selector, self.test_input),
            (self.output_selector, self.wizard_output),
        ):
            with QSignalBlocker(target):
                target.clear()
                for index in range(source.count()):
                    target.addItem(source.itemText(index), source.itemData(index))
                target.setCurrentIndex(source.currentIndex())
        current = self.listen_device.currentText()
        with QSignalBlocker(self.listen_device):
            self.listen_device.clear()
            self.listen_device.addItem("Choose headphones or speakers", None)
            preferred = 0
            for index in range(1, self.output_selector.count()):
                name = self.output_selector.itemText(index)
                if not is_virtual_cable(name):
                    self.listen_device.addItem(name, self.output_selector.itemData(index))
                    if not preferred or "headphone" in name.casefold() or "headset" in name.casefold():
                        preferred = self.listen_device.count() - 1
            old = self.listen_device.findText(current)
            self.listen_device.setCurrentIndex(old if old > 0 else preferred)

    def meeting_device(self) -> str:
        output = self.output_selector.currentText()
        if self.output_selector.currentData() is None or not is_virtual_cable(output):
            return ""
        proposed = output.casefold().replace("input", "output")
        for index in range(1, self.input_selector.count()):
            name = self.input_selector.itemText(index)
            key = name.casefold()
            if key == proposed or ("vidar internal" in output.casefold() and "vidar ai microphone" in key):
                return name
        return ""

    def start_route_check(self):
        if self.verifying_route:
            self.stop()
            return
        index = self.input_selector.findText(self.meeting_device())
        if index < 1:
            return
        self.verifying_route = True
        self.route_verified = False
        self.route_feedback.setText("Sending a short tone and listening on the virtual mic…")
        self.start_worker(partial(verify_route, audio, self.input_selector.itemData(index), self.output_selector.currentData()))

    def copy_meeting_name(self):
        QGuiApplication.clipboard().setText(self.meeting_device())
        self.show_toast("Microphone name copied")

    @staticmethod
    def open_cable_help():
        QDesktopServices.openUrl(QUrl("https://vb-audio.com/Cable/"))

    def start_install_cable(self):
        if self.worker is not None:
            self.stop()
            return
        self.installing_cable = True
        self.set_status("Installing VB-CABLE", "Downloading official VB-Audio Virtual Cable driver…")
        self.show_toast("Downloading VB-CABLE driver…")
        self.start_worker(self._install_cable_task)

    @staticmethod
    def _install_cable_task(*, stop, report):
        return install_vbcable(stop=stop, report=lambda pct: report(LiveStatus("downloading", progress=pct)))

    @staticmethod
    def open_microphone_privacy():
        QDesktopServices.openUrl(QUrl("ms-settings:privacy-microphone"))

    def set_start_on_login(self, enabled: bool):
        try:
            set_auto_start(enabled)
        except OSError as error:
            with QSignalBlocker(self.start_on_login):
                self.start_on_login.setChecked(not enabled)
            QMessageBox.warning(self, "Could not update startup", str(error))

    def reset_preferences(self):
        if QMessageBox.question(
            self, "Reset preferences?",
            "Restore default audio and appearance settings? Your saved voice sample is kept.",
        ) != QMessageBox.StandardButton.Yes:
            return
        if self.start_on_login.isChecked():
            self.start_on_login.setChecked(False)
            if self.start_on_login.isChecked():
                return
        self.settings.clear()
        with QSignalBlocker(self.precision):
            self.precision.setCurrentIndex(self.precision.findData("int8"))
        self.latency.set_current(40)
        with QSignalBlocker(self.startup):
            self.startup.setCurrentIndex(0)
        self._set_voice_mode("voice" if self.sample_path.is_file() else "auto", emit=False)
        for control, value in (
            (self.isolate_pref, True), (self.noise, False), (self.keep_in_tray, True),
            (self.auto_call, False), (self.hotkey_pref, True),
        ):
            with QSignalBlocker(control):
                control.setChecked(value)
        with QSignalBlocker(self.call_apps_filter):
            self.call_apps_filter.setCurrentIndex(0)
        with QSignalBlocker(self.hotkey_preset):
            self.hotkey_preset.setCurrentIndex(0)
        self.change_theme("light")
        self.wizard_step = 0
        self.refresh_devices(preserve=False)
        self.settings_changed()
        self.show_page("Setup")
        self.show_toast("Preferences reset")

    def skip_profile(self):
        self._set_voice_mode("auto")
        self.move_wizard(1)

    def open_test_from_setup(self):
        self.return_to_setup.show()
        self.show_page("Mic Test")

    def return_from_test(self):
        if self.worker is None:
            self.return_to_setup.hide()
            self.show_page("Setup")

    def select_preview(self, processed: bool):
        self.preview_seg.set_current(processed, animate=False)
        self.update_preview()

    def update_preview(self):
        index = 0
        if self.preview_seg.current_key():
            index = int(self.preview_voice.isChecked()) + 2 * int(self.preview_noise.isChecked())
        self.cursor.track = index
        if self.tracks is not None:
            self.wave.set_audio(self.tracks[index], float(np.max(np.abs(self.tracks[0]))))
        self.update_clip_controls()

    def seek(self, position: int):
        self.cursor.jump(position)
        self.update_playhead()

    def update_playhead(self):
        if self.tracks is None:
            return
        position = self.cursor.position
        duration = len(self.tracks[0])
        with QSignalBlocker(self.timeline):
            self.timeline.setValue(position)
        self.timecode.setText(f"0:{position // SR:02d} / 0:{duration // SR:02d}")
        self.wave.progress = position / duration
        self.wave.update()

    def update_clip_controls(self):
        ready = self.tracks is not None
        playing_clip = self.playing == "clip"
        running = self.worker is not None
        for control in (self.preview_seg, self.timeline, self.preview_voice, self.preview_noise):
            control.setEnabled(ready)
        self.listen_device.setEnabled(not running)
        self.play.setProperty("iconName", "pause" if playing_clip else "play")
        t = tokens(self.dark)
        self.play.setIcon(svg_icon("pause" if playing_clip else "play", t["ink"], 15))
        self.play.setEnabled(
            ready and self.listen_device.currentData() is not None
            and (not running or (playing_clip and not self.worker.stop.is_set()))
        )
        self.apply_clip.setEnabled(ready and bool(self.preview_seg.current_key()) and not running)
        self.save_clip.setEnabled(ready and not running)

    def toggle_playback(self):
        if self.playing == "clip":
            self.stop()
            return
        position = self.cursor.position
        if position >= len(self.tracks[0]) - 1:
            position = 0
        self.cursor.jump(position)
        self.playing = "clip"
        self.start_worker(partial(play_tracks, audio, self.listen_device.currentData(), self.tracks, self.cursor))
        self.play_timer.start()

    def export_clip(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save recording", "shush-mic-test.wav", "WAV audio (*.wav)")
        if path:
            try:
                soundfile.write(path, self.tracks[self.cursor.track], SR, format="WAV", subtype="PCM_16")
                self.show_toast("Recording saved")
            except Exception as error:
                self.compare_state.setText(f"Could not save recording: {error}")

    def apply_preview(self):
        self.isolate_pref.setChecked(self.preview_voice.isChecked())
        self.noise.setChecked(self.preview_noise.isChecked())
        self.show_toast("Filter preferences applied")

    def toggle_mic_check(self):
        if self.worker is not None:
            self.stop()
            return
        self.checking = True
        self.check_peak = -60
        self.set_status("Checking microphone", "Speak normally so you can see the meter move.")
        self.start_worker(partial(capture_audio, audio, self.input_selector.currentData(), seconds=4))

    def play_candidate(self):
        if self.playing == "profile":
            self.stop()
            return
        self.playing = "profile"
        self.start_worker(partial(play_comparison, audio, self.listen_device.currentData(), self.candidate))

    def accept_candidate(self):
        try:
            self.save_profile(self.candidate)
            self.candidate = None
            self.show_toast("Voice sample saved")
            self.update_controls()
        except Exception as error:
            self.set_status("Could not save voice sample", str(error), "error")

    def capture_and_compare(self, device, sample, model_dir, passthrough, precision, *, stop, report):
        verify_model(model_dir, precision=precision, stop=stop)
        if stop.is_set():
            return None
        raw = capture_audio(audio, device, seconds=7, stop=stop, report=report)
        if raw is not None:
            return compare_recording(
                raw, sample, model_dir=model_dir, stop=stop, report=report,
                pass_until_lock=passthrough, precision=precision,
            )

    @property
    def sample_path(self) -> Path:
        if self.profile.is_file() or not self.settings.value("use_project_sample", True, type=bool):
            return self.profile
        return self.project_sample

    def model_dir(self):
        precision = self.precision.currentData() or "int8"
        local = None if getattr(sys, "frozen", False) else local_model_dir(precision)
        return cached_model(self.data_dir, precision) or local

    def restore_option(self, combo: ModernDropdown, key: str, default):
        index = combo.findData(self.settings.value(key, default, type=type(default)))
        if index >= 0:
            combo.setCurrentIndex(index)

    def load_devices(self):
        self.input_selector.addItem("Choose a microphone", None)
        self.output_selector.addItem("Choose a playback device", None)
        for host_id, host in enumerate(audio.query_hostapis()):
            if host["name"] == "Windows WASAPI":
                break
        else:
            raise RuntimeError("Windows audio devices are unavailable. Check your microphone connection and refresh.")

        mic_default = -1
        output_cable = -1
        for index, device in enumerate(audio.query_devices()):
            if device["hostapi"] != host_id:
                continue
            name = device["name"]
            cable = is_virtual_cable(name)
            if device["max_input_channels"]:
                self.input_selector.addItem(name, index)
                if not cable and (mic_default < 0 or index == host["default_input_device"]):
                    mic_default = index
            if device["max_output_channels"]:
                self.output_selector.addItem(name, index)
                if cable and output_cable < 0:
                    output_cable = index
        if mic_default >= 0:
            self.input_selector.setCurrentIndex(self.input_selector.findData(mic_default))
        if output_cable >= 0:
            self.output_selector.setCurrentIndex(self.output_selector.findData(output_cable))
        for selector, key in ((self.input_selector, "input_name"), (self.output_selector, "output_name")):
            name = self.settings.value(key, type=str)
            if self.settings.contains(key):
                selector.setCurrentIndex(max(0, selector.findText(name or "")))
        self.sync_device_views()
        self.selection_changed()

    def refresh_devices(self, checked=False, *, preserve: bool = True):
        self.route_verified = False
        self.route_feedback.setText("In your call app, pick the virtual cable's recording device.")
        for selector, key in ((self.input_selector, "input_name"), (self.output_selector, "output_name")):
            if preserve and selector.currentData() is not None:
                self.settings.setValue(key, selector.currentText())
        try:
            if self.audio_initialized:
                audio._terminate()
                self.audio_initialized = False
            audio._initialize()
            self.audio_initialized = True
            with QSignalBlocker(self.input_selector), QSignalBlocker(self.output_selector):
                self.input_selector.clear()
                self.output_selector.clear()
                self.load_devices()
        except Exception as error:
            with QSignalBlocker(self.input_selector), QSignalBlocker(self.output_selector):
                self.input_selector.clear()
                self.output_selector.clear()
            self.sync_device_views()
            self.update_controls()
            self.set_status("Could not refresh audio", str(error), "error")

    def update_sample(self):
        sample = self.sample_path
        has_file = sample.is_file()
        if sample == self.profile and has_file:
            self.sample_name.setText("Voice sample saved")
            self.sample_badge.setText("Ready")
        elif has_file:
            self.sample_name.setText(sample.name)
            self.sample_badge.setText("Ready")
        else:
            self.sample_name.setText("No saved sample")
            self.sample_badge.setText("Empty")
        self.wizard_profile.setText("Personal sample ready." if has_file else "No personal sample saved yet.")

    def choose_sample(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Import voice sample", str(self.project_sample.parent),
            "Audio (*.wav *.flac *.ogg *.mp3 *.aiff *.aif)",
        )
        if path:
            self.recording = True
            self.settings_status.setText("Reading audio…")
            self.start_worker(partial(self.read_profile, path))

    @staticmethod
    def read_profile(path: str, *, stop, report):
        return fit_sample(load_audio(path, max_seconds=30))

    def delete_profile(self):
        if QMessageBox.question(
            self, "Delete voice sample?",
            "shüsh will return to automatic voice detection.",
        ) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.profile.unlink(missing_ok=True)
        except OSError as error:
            self.set_status("Could not delete voice sample", str(error), "error")
            return
        self.candidate = None
        self.settings.setValue("use_project_sample", False)
        self._set_voice_mode("auto", emit=False)
        self.update_sample()
        self.settings_changed()
        self.show_toast("Voice sample deleted")

    def save_profile(self, samples):
        samples = fit_sample(samples)
        if not np.isfinite(samples).all() or not (abs(samples) > 0.001).any():
            raise ValueError("The sample is too quiet. Speak close to the microphone and try again.")
        self.profile.parent.mkdir(parents=True, exist_ok=True)
        wav = BytesIO()
        soundfile.write(wav, samples, SR, format="WAV", subtype="PCM_16")
        payload = wav.getvalue()
        destination = QSaveFile(str(self.profile))
        if not destination.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(destination.errorString())
        if destination.write(payload) != len(payload) or not destination.commit():
            raise OSError(destination.errorString())
        self._set_voice_mode("voice", emit=False)
        self.update_sample()
        self.settings_changed()

    def device_changed(self, selector, key: str, index: int):
        if selector is self.input_selector:
            with QSignalBlocker(self.wizard_input), QSignalBlocker(self.test_input):
                self.wizard_input.setCurrentIndex(index)
                self.test_input.setCurrentIndex(index)
        else:
            with QSignalBlocker(self.wizard_output):
                self.wizard_output.setCurrentIndex(index)
        if selector.currentData() is not None:
            self.settings.setValue(key, selector.currentText())
        self.selection_changed()

    def settings_changed(self, *_args):
        self.settings.setValue("voice_mode", self._voice_mode())
        self.settings.setValue("chunk_ms", self.latency.current_key())
        self.settings.setValue("pass_until_lock", bool(self.startup.currentData()))
        self.settings.setValue("precision", self.precision.currentData())
        self.settings.setValue("isolate_voice", self.isolate_pref.isChecked())
        self.settings.setValue("suppress_noise", self.noise.isChecked())
        self.settings.setValue("keep_in_tray", self.keep_in_tray.isChecked())
        self.settings.setValue("auto_start_calls", self.auto_call.isChecked())
        self.settings.setValue("call_apps_filter", self.call_apps_filter.currentData() or "all")
        self.settings.setValue("global_hotkey", self.hotkey_pref.isChecked())
        self.settings.setValue("hotkey_preset", self.hotkey_preset.currentData() or "ctrl+shift+m")
        self.call_apps_row.setVisible(self.auto_call.isChecked())
        self.hotkey_row.setVisible(self.hotkey_pref.isChecked())
        if hasattr(self, "call_timer"):
            if self.auto_call.isChecked():
                self.call_timer.start()
            else:
                self.call_timer.stop()
                self._call_auto_started = False
        self._sync_hotkey(notify_conflict=True)
        self.settings.sync()
        self.selection_changed()

    def set_status(self, status: str, detail: str, style: str = "idle"):
        self.status.setText(status)
        self.detail.setText(detail)
        self.foot_status.setText(status)
        t = tokens(self.dark)
        self.foot_dot.setStyleSheet(f"color: {t['green'] if self.action.live else t['muted']}; font-size: 9px;")
        badge_text = "Listening" if status == "Finding your voice" else ("Locked" if self.action.live else "Off")
        badge_role = "heroPillActive" if self.action.live else "heroPill"
        self.live_badge.setText(badge_text)
        if self.live_badge.objectName() != badge_role:
            self.live_badge.setObjectName(badge_role)
            self.live_badge.style().unpolish(self.live_badge)
            self.live_badge.style().polish(self.live_badge)
        self.update_tray()

        description = f"{status}. {detail}" if detail else status
        self.wizard_status.setText(description if self.worker is not None or style == "error" else "")
        self.settings_status.setText(description if self.recording or style == "error" else "")
        if self.downloading:
            self.model_status.setText(description)
        if self.verifying_route and style == "error":
            self.route_feedback.setText(description)
        if self.testing or (style == "error" and self.pages.currentWidget() is self.page_by_name["Mic Test"]):
            self.test_status.setText(description)
        elif self.playing and style == "error":
            self.compare_state.setText(description)

    def selection_changed(self):
        self.update_controls()
        if self.worker is not None:
            return
        if self.input_selector.currentData() is None or self.output_selector.currentData() is None:
            self.set_status("Set up audio", "Choose a microphone and a virtual cable endpoint.")
        elif self.isolate_pref.isChecked() and self._voice_mode() == "voice" and not self.sample_path.is_file():
            self.set_status("Voice sample needed", "Record a sample in Voice or switch to Automatic.")
        elif self.isolate_pref.isChecked() and self.model_dir() is None:
            self.set_status("Model required", "Download the VoxLock model to start protection.")
        else:
            self.set_status("Ready when you are.", "Keep your voice. Cut out the rest.")

    def update_controls(self):
        running = self.worker is not None
        self.update_tray()

        automatic = self._voice_mode() == "auto"
        for control in (
            self.input_selector, self.output_selector, self.sample_button, self.auto_choice, self.voice_choice,
            self.latency, self.refresh, self.noise, self.isolate_pref, self.wizard_input, self.mic_refresh,
            self.wizard_output, self.test_input, self.precision, self.reset_button,
        ):
            control.setEnabled(not running)
        self.startup.setEnabled(not running and automatic)
        self.delete_button.setEnabled(not running and self.profile.is_file())
        self.relock_btn.setVisible(self.live_session and self.isolate_pref.isChecked() and automatic)
        self.relock_btn.setEnabled(not running or not self.worker.stop.is_set())

        has_input = self.input_selector.currentData() is not None
        has_voice = automatic or self.sample_path.is_file()
        has_model = self.model_dir() is not None
        needs_isolation = self.isolate_pref.isChecked()
        has_cable = any(
            is_virtual_cable(self.output_selector.itemText(i))
            for i in range(1, self.output_selector.count())
        )

        self.header_pill.setText("Local · Ready" if has_model else "Model needed")
        self.header_pill.setObjectName("pillOk" if has_model else "pill")
        self.header_pill.style().unpolish(self.header_pill)
        self.header_pill.style().polish(self.header_pill)

        self.setup_bar.setVisible(not has_model or not has_cable or self.downloading or self.installing_cable)
        self.download_btn.setVisible(not has_model or self.downloading)
        self.download_btn.setText("Cancel" if self.downloading else "Download")
        self.download_btn.setEnabled(not running or (self.downloading and not self.worker.stop.is_set()))
        self.cable_btn.setVisible(not has_cable or self.installing_cable)
        self.cable_btn.setEnabled(not running)

        self.wizard_cable_help.setVisible(not has_cable or self.installing_cable)
        self.wizard_cable_help.setEnabled(not running)
        self.wizard_download.setText("Cancel" if self.downloading else ("Verify model" if has_model else "Download model"))
        self.wizard_download.setEnabled(not running or (self.downloading and not self.worker.stop.is_set()))
        self.model_manage.setText("Cancel" if self.downloading else ("Verify" if has_model else "Download"))
        self.model_manage.setEnabled(not running or (self.downloading and not self.worker.stop.is_set()))
        if not self.downloading and not self.failed:
            self.model_status.setText("Verified locally." if has_model else "Not downloaded yet.")
        size = 74 if self.precision.currentData() == "int8" else 94
        self.wizard_model_badge.setText("Ready" if has_model else "Not installed")
        self.wizard_model.setText("Model files verified locally." if has_model else f"One-time {size} MB download.")
        self.dl_bar.setValue(100 if has_model and not self.downloading else self.dl_bar.value())

        self.wizard_test.setEnabled(not running and has_input and has_voice and has_model)
        recording = self.recording and not self.worker.stop.is_set() if running else False
        self.wizard_record.setText("Cancel" if self.recording else "Record voice (5s)")
        self.wizard_record.setEnabled((not running and has_input) or recording)
        self.check_mic.setText("Stop" if self.checking else "Check mic")
        self.check_mic.setEnabled((not running and has_input) or (self.checking and not self.worker.stop.is_set()))
        self.return_to_setup.setEnabled(not running)

        meeting = self.meeting_device()
        self.route_check.setText("Cancel" if self.verifying_route else "Verify route")
        self.route_check.setEnabled((not running and bool(meeting)) or (self.verifying_route and not self.worker.stop.is_set()))
        self.copy_meeting.setEnabled(bool(meeting) and not running)
        self.wizard_route.setText(meeting or ("Virtual cable detected." if has_cable else "No virtual cable detected."))
        self.meeting_name.setText(f"In your call app, choose {meeting}." if meeting else "In your call app, choose the cable’s recording input.")

        for view, listen, accept in (self.wizard_review, self.settings_review):
            view.setVisible(self.candidate is not None)
            listen.setText("Stop" if self.playing == "profile" else "Listen")
            listen.setEnabled(
                self.listen_device.currentData() is not None
                and (not running or (self.playing == "profile" and not self.worker.stop.is_set()))
            )
            accept.setEnabled(not running)

        tasks = []
        if not has_model:
            tasks.append(f"{size} MB AI model required.")
        if not has_cable:
            tasks.append("Virtual cable needed for calls.")
        self.setup_text.setText(" ".join(tasks) or "Preparing…")

        if running:
            stopping = self.worker.stop.is_set()
            self.test_button.setEnabled(self.testing and not stopping)
            self.record_button.setText("Cancel" if self.recording and not stopping else "Record")
            if self.recording or self.testing or self.downloading or self.checking or self.playing or self.verifying_route or self.installing_cable:
                self.record_button.setEnabled(self.recording and not stopping)
                self.action.setEnabled(False)
            else:
                self.record_button.setEnabled(False)
                self.action.setEnabled(not stopping)
        else:
            self.test_button.setEnabled(has_input and has_voice and has_model)
            self.record_button.setText("Record")
            self.record_button.setEnabled(has_input)
            self.action.setEnabled(
                has_input and (not needs_isolation or (has_voice and has_model))
                and self.output_selector.currentData() is not None
            )
        self.update_wizard()
        self.update_clip_controls()

    def toggle(self):
        if self.worker is not None:
            self.stop()
            return
        sample = self.sample_path if self._voice_mode() == "voice" else None
        task = partial(
            self.start_live,
            self.input_selector.currentData(),
            self.output_selector.currentData(),
            sample,
            self.model_dir(),
            self.precision.currentData(),
            self.latency.current_key(),
            bool(self.startup.currentData()),
            self.noise.isChecked(),
            self.isolate_pref.isChecked(),
        )
        self.settings.setValue("input_name", self.input_selector.currentText())
        self.settings.setValue("output_name", self.output_selector.currentText())
        self.set_status("Starting…", "Connecting your audio devices.")
        self.start_worker(task)

    @staticmethod
    def start_live(input_id, output_id, sample, folder, precision, chunk, passthrough, noise, isolate, *, stop, report):
        if isolate:
            report(LiveStatus("verifying"))
            verify_model(folder, precision=precision, stop=stop)
        if not stop.is_set():
            run_live(
                audio, input_id, output_id, sample, model_dir=folder, precision=precision, threads=2,
                chunk_ms=chunk, pass_until_lock=passthrough, suppress_noise=noise, isolate_voice=isolate,
                stop=stop, report=report,
            )

    def _prewarm_model(self):
        folder = self.model_dir()
        if folder is None:
            return
        try:
            preload(model_dir=folder, threads=2, precision=self.precision.currentData())
        except Exception:
            pass

    def copy_diagnostics(self):
        lines = [
            f"Status: {self.status.text()}",
            f"Mic: {self.input_selector.currentText()}",
            f"Output: {self.output_selector.currentText()}",
            f"Mode: {self._voice_mode()} | Precision: {self.precision.currentData()} | Chunk: {self.latency.current_key()} ms",
            f"Diagnostics: {self.diagnostics_text or self.diagnostics.text()}",
        ]
        QApplication.clipboard().setText("\n".join(lines))
        self.show_toast("Diagnostics copied")

    def _sync_hotkey(self, notify_conflict: bool = False):
        app = QApplication.instance()
        if app is None or not hasattr(self, "_hotkey"):
            return
        if self.hotkey_pref.isChecked():
            if not self._hotkey_installed:
                app.installNativeEventFilter(self._hotkey)
                self._hotkey_installed = True
            preset = self.hotkey_preset.currentData() or "ctrl+shift+m"
            ok = self._hotkey.register(int(self.winId()), preset)
            if not ok and notify_conflict and sys.platform == "win32":
                self.show_toast("Shortcut already in use — try another preset")
        else:
            self._hotkey.unregister()
            if self._hotkey_installed:
                app.removeNativeEventFilter(self._hotkey)
                self._hotkey_installed = False

    def _on_global_hotkey(self):
        if self.action.isEnabled():
            was_live = self.live_session
            self.toggle()
            self.show_toast("Protection stopped" if was_live else "Protection started")

    def relock_speaker(self):
        if self.live_session and not self.worker.stop.is_set():
            self._relock_pending = True
            self.stop()

    def _check_call_app(self):
        selected = self.call_apps_filter.currentData() or "all"
        allowed = None if selected == "all" else {selected}
        app_name = running_call_app(allowed)
        now = time.monotonic()
        if app_name is None:
            if self._call_auto_started and now - self._call_last_seen >= 6.0:
                self._call_auto_started = False
                if self.live_session and not self.worker.stop.is_set():
                    self.stop()
                    self.show_toast("Call ended — protection stopped")
            return
        self._call_last_seen = now
        if not self._call_auto_started and self.worker is None and self.action.isEnabled():
            self._call_auto_started = True
            self.toggle()
            self.show_toast(f"{app_name} detected — protection started")

    def toggle_test(self):
        if self.worker is not None:
            self.stop()
            return
        self.testing = True
        sample = self.sample_path if self._voice_mode() == "voice" else None
        task = partial(
            self.capture_and_compare,
            self.input_selector.currentData(),
            sample,
            self.model_dir(),
            bool(self.startup.currentData()),
            self.precision.currentData(),
        )
        self.test_title.setText("Preparing…")
        self.test_status.setText("Recording 7 seconds for local comparison.")
        self.start_worker(task)

    def toggle_download(self):
        if self.worker is not None:
            self.stop()
            return
        self.downloading = True
        self.dl_bar.setValue(0)
        self.set_status("Downloading model", "Connecting to Hugging Face.")
        self.start_worker(partial(self.download_task, self.precision.currentData()))

    def download_task(self, precision: str, *, stop, report):
        download_model(
            self.data_dir, stop=stop, precision=precision,
            progress=lambda percent: report(LiveStatus("downloading", progress=percent)),
        )

    def toggle_recording(self):
        if self.worker is not None:
            self.stop()
            return
        self.recording = True
        self.set_status("Opening microphone", "Speak naturally for 5 seconds.")
        self.start_worker(partial(self.record_with_countdown, self.input_selector.currentData()))

    @staticmethod
    def record_with_countdown(device, *, stop, report):
        for second in (3, 2, 1):
            report(LiveStatus("countdown", remaining=second))
            if stop.wait(1):
                return None
        return record_reference(audio, device, stop=stop, report=report)

    def start_worker(self, task):
        self.failed = False
        self.worker = AudioWorker(task, self)
        self.worker.status.connect(self.show_live_status)
        self.worker.failed.connect(self.show_error)
        self.worker.result.connect(self.capture_finished)
        self.worker.finished.connect(self.session_finished)
        self.update_controls()
        self.worker.start()

    def capture_finished(self, samples):
        if self.worker.stop.is_set():
            return
        if self.testing:
            self.test_result = samples
        elif self.recording:
            self.candidate = samples
        elif self.verifying_route:
            self.route_verified = bool(samples)

    def show_live_status(self, status: LiveStatus):
        if self.worker is None or self.worker.stop.is_set():
            return
        in_v = max(round(status.input_db), self.input_bars.value() - 8)
        out_v = max(round(status.output_db), self.output_bars.value() - 8)
        self.input_bars.setValue(in_v)
        self.output_bars.setValue(out_v)
        self.input_db.setText(f"{in_v} dB" if in_v > -60 else "—")
        self.output_db.setText(f"{out_v} dB" if out_v > -60 else "—")
        if self.live_session:
            self.action.set_live(status.mode in ("listening", "isolating", "gaps", "live"), listening=(status.mode == "listening"))
        if self.checking:
            self.check_peak = max(self.check_peak, status.input_db)
            self.wizard_meter.setValue(status.input_db)

        if status.mode == "countdown":
            if self.testing:
                self.test_title.setText(f"Get ready… {int(status.remaining)}")
            self.set_status("Get ready", f"Recording starts in {int(status.remaining)}.")
        elif status.mode == "recording":
            if self.testing:
                self.test_title.setText(f"Recording… {status.remaining:.1f}s")
            self.set_status("Recording", f"{status.remaining:.1f} s remaining", "active")
        elif status.mode == "processing":
            if self.testing:
                self.test_title.setText("Processing…")
            self.set_status("Processing clip", "Applying VoxLock comparison.")
        elif status.mode == "downloading":
            if self.installing_cable:
                msg = "Approve the Windows prompt to install VB-CABLE." if status.progress >= 100 else f"{status.progress}% downloaded"
                self.set_status("Installing VB-CABLE", msg)
            else:
                self.dl_bar.setValue(status.progress)
                self.wizard_model_badge.setText(f"{status.progress}%")
                self.model_status.setText(f"Verifying / downloading… {status.progress}%")
                self.set_status("Downloading model", f"{status.progress}% downloaded")
        elif status.mode == "verifying":
            self.set_status("Verifying model", "Checking SHA-256 integrity.")
        elif status.mode == "loading":
            self.set_status("Loading model", "Preparing VoxLock.")
        elif status.mode == "opening":
            self.set_status("Opening audio", "Connecting microphone and virtual cable.")
        elif status.mode == "reconnecting":
            self.set_status("Reconnecting audio…", "Waiting for microphone or virtual cable.", "warning")
        elif status.mode == "starting":
            self.set_status("Starting…", "Warming up voice isolation.")
        elif status.mode == "listening":
            detail = "Passing audio while listening for your voice." if self.startup.currentData() else "Listening for 3 seconds of your voice."
            self.set_status("Finding your voice", detail, "warning")
        else:
            self.diagnostics_text = (
                f"{status.delay_ms:.0f} ms buffering · "
                f"{status.missed_ms:.0f} ms missed · {status.device_warnings} warnings"
            )
            self.diagnostics.setText(self.diagnostics_text)
            if status.mode == "gaps":
                self.set_status("Live with gaps", "Try Balanced (40 ms) for smoother audio.", "warning")
            elif status.mode == "live":
                self.set_status("Protection on", "Noise filter active." if self.noise.isChecked() else "Audio passing to output.", "active")
            else:
                self.set_status("Voice isolated.", f"Locked · {status.delay_ms:.0f} ms buffering.", "active")

    def show_error(self, message: str):
        self.failed = True
        lower = message.casefold()
        if "access is denied" in lower or "permission denied" in lower or "-2147024891" in lower:
            if self.testing or self.checking or self.recording or self.live_session:
                message = "Check Windows microphone permissions in Help, then refresh devices."
        title = (
            "Download failed" if self.downloading else
            "VB-CABLE install failed" if self.installing_cable else
            "Mic test failed" if self.testing else
            "Playback failed" if self.playing else
            "Route check failed" if self.verifying_route else
            "Mic check failed" if self.checking else
            "Recording failed" if self.recording else "Audio error"
        )
        self.set_status(title, message, "error")

    def stop(self):
        if self.worker is None or self.worker.stop.is_set():
            return
        self.worker.stop.set()
        self.set_status("Stopping…", "Releasing audio devices.")
        self.update_controls()

    def session_finished(self):
        self.worker.wait()
        cancelled = self.worker.stop.is_set()
        checked = self.checking
        recorded = self.recording
        downloaded = self.downloading
        routing = self.verifying_route
        installed_cable = self.installing_cable
        self.worker.deleteLater()
        self.worker = None
        self.recording = False
        self.testing = False
        self.downloading = False
        self.installing_cable = False
        self.playing = None
        self.checking = False
        self.verifying_route = False
        self.play_timer.stop()
        test_result, self.test_result = self.test_result, None
        self.input_bars.setValue(-60)
        self.output_bars.setValue(-60)
        self.input_db.setText("—")
        self.output_db.setText("—")
        self.wizard_meter.setValue(-60)
        self.action.set_live(False)
        if self.closing:
            self.close()
        elif self._relock_pending:
            self._relock_pending = False
            self.update_controls()
            QTimer.singleShot(0, self.toggle)
        elif self.failed:
            self.update_controls()
        else:
            self.selection_changed()
            if downloaded and not cancelled:
                self.show_toast("Model verified and ready")
            if installed_cable and not cancelled:
                self.refresh_devices()
                if not is_virtual_cable(self.output_selector.currentText()):
                    for i in range(1, self.output_selector.count()):
                        if is_virtual_cable(self.output_selector.itemText(i)):
                            self.output_selector.setCurrentIndex(i)
                            break
                self.show_toast("VB-CABLE installed — devices refreshed")
            if routing:
                self.route_feedback.setText(
                    "Audio route verified." if self.route_verified and not cancelled else "Route test cancelled."
                )
            if checked and not cancelled:
                if self.check_peak >= -1.0:
                    self.wizard_status.setText("Microphone is clipping — lower input gain in Windows Sound settings.")
                elif self.check_peak <= -45:
                    self.wizard_status.setText("Signal was quiet — speak closer or raise mic gain in Windows Sound settings.")
                else:
                    self.wizard_status.setText("Microphone signal detected.")
            if recorded and self.candidate is not None and not cancelled:
                self.show_toast("Sample recorded — listen and click Use sample")
            if test_result is not None:
                self.tracks = test_result
                self.cursor.jump(0)
                self.timeline.setRange(0, len(self.tracks[0]) - 1)
                self.preview_voice.setChecked(self.isolate_pref.isChecked())
                self.preview_noise.setChecked(self.noise.isChecked())
                self.select_preview(True)
                self.update_playhead()
                self.test_title.setText("Recording complete")
                raw_peak = float(np.max(np.abs(self.tracks[0]))) if len(self.tracks[0]) else 0.0
                if raw_peak >= 0.98:
                    self.test_status.setText("Clipped peaks detected — lower mic gain in Windows Sound settings.")
                elif raw_peak < 0.006:
                    self.test_status.setText("Recording was very quiet — speak closer or raise mic gain.")
                else:
                    self.test_status.setText("Toggle Original / Processed while listening.")
                self.compare_state.setText("Local playback ready.")
                self.update_controls()
            elif cancelled:
                self.test_title.setText("Record a 7-second clip")
                self.test_status.setText("Speak naturally, with some background sound.")

    def closeEvent(self, event):
        if not self.keep_in_tray.isChecked():
            self.closing = True
        if not self.closing:
            event.ignore()
            if self.recording or self.testing or self.playing or self.checking or self.verifying_route:
                self.stop()
            if QSystemTrayIcon.isSystemTrayAvailable():
                self.hide()
                if not self.settings.value("tray_tip_shown", False, type=bool) and self.tray.supportsMessages():
                    self.tray.showMessage("shüsh is in the system tray", "Right-click the tray icon to start/stop or quit.")
                    self.settings.setValue("tray_tip_shown", True)
            else:
                self.showMinimized()
        elif self.worker is None:
            self.settings.sync()
            if hasattr(self, "_hotkey"):
                self._hotkey.unregister()
                if self._hotkey_installed and QApplication.instance() is not None:
                    QApplication.instance().removeNativeEventFilter(self._hotkey)
                    self._hotkey_installed = False
            self.tray.hide()
            event.accept()
            QTimer.singleShot(0, QApplication.instance().quit)
        else:
            event.ignore()
            self.stop()


def main():
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Shush.Desktop")
    app = QApplication(sys.argv)
    app.setApplicationName("Shush")
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")
    font_family = load_app_font()
    app.setFont(QFont(font_family, 9))
    instance = None
    window = None
    try:
        data = application_data()
        instance = DesktopInstance(data)
        if not instance.start():
            return 0
        window = ShushWindow(data)
        instance.attach(window.restore_window)
        if "--background" not in sys.argv or not QSystemTrayIcon.isSystemTrayAvailable():
            window.show()
        return app.exec()
    except (OSError, RuntimeError) as error:
        QMessageBox.critical(None, "shüsh could not start", str(error))
        return 1
    finally:
        if window is not None and window.tray is not None:
            window.tray.hide()
        if instance is not None:
            instance.close()
