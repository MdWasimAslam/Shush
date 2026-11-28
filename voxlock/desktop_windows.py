"""Windows startup and single-instance integration for Shush."""

from hashlib import sha256
from pathlib import Path
import ctypes
from ctypes import wintypes
import re
import subprocess
import sys
import tempfile
import urllib.request
import winreg
import zipfile

from PySide6.QtCore import QAbstractNativeEventFilter, QLockFile
from PySide6.QtNetwork import QLocalServer, QLocalSocket


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def auto_start_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return bool(winreg.QueryValueEx(key, "Shush")[0])
    except FileNotFoundError:
        return False


def set_auto_start(enabled):
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            command = [sys.executable]
            if not getattr(sys, "frozen", False):
                executable = Path(sys.executable)
                pythonw = executable.with_name("pythonw.exe")
                command = [str(pythonw if pythonw.is_file() else executable), "-m", "voxlock.desktop"]
            winreg.SetValueEx(key, "Shush", 0, winreg.REG_SZ, subprocess.list2cmdline([*command, "--background"]))
        else:
            try:
                winreg.DeleteValue(key, "Shush")
            except FileNotFoundError:
                pass


class DesktopInstance:
    def __init__(self, data_dir):
        key = sha256(str(data_dir).casefold().encode()).hexdigest()[:24]
        self.name = f"Shush-{key}"
        data_dir.mkdir(parents=True, exist_ok=True)
        self.lock = QLockFile(str(data_dir / "session.lock"))
        self.server = QLocalServer()
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)

    def start(self):
        if self.lock.tryLock(100):
            if not self.server.listen(self.name):
                self.lock.unlock()
                raise RuntimeError(self.server.errorString())
            return True
        if self.lock.error() != QLockFile.LockError.LockFailedError:
            raise RuntimeError("Could not lock the Shush data folder.")
        socket = QLocalSocket()
        socket.connectToServer(self.name)
        socket.waitForConnected(800)
        return False

    def attach(self, restore):
        def on_connect():
            while self.server.hasPendingConnections():
                socket = self.server.nextPendingConnection()
                socket.disconnectFromServer()
                socket.deleteLater()
            restore()

        self.server.newConnection.connect(on_connect)
        if self.server.hasPendingConnections():
            on_connect()

    def close(self):
        self.server.close()
        self.lock.unlock()


_CALL_PROCESSES = {
    "zoom.exe": "Zoom",
    "ms-teams.exe": "Microsoft Teams",
    "teams.exe": "Microsoft Teams",
    "discord.exe": "Discord",
    "slack.exe": "Slack",
    "ciscocollabhost.exe": "Webex",
}


class _PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


def running_call_app(allowed_apps: set[str] | None = None) -> str | None:
    """Return the name of a running calling app if detected, else None."""
    if sys.platform != "win32":
        return None
    k32 = ctypes.windll.kernel32
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)  # TH32CS_SNAPPROCESS
    if snap == ctypes.c_void_p(-1).value:
        return None
    try:
        entry = _PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(_PROCESSENTRY32W)
        if not k32.Process32FirstW(snap, ctypes.byref(entry)):
            return None
        while True:
            name = entry.szExeFile.casefold()
            app_label = _CALL_PROCESSES.get(name)
            if app_label is not None and (allowed_apps is None or app_label in allowed_apps):
                return app_label
            if not k32.Process32NextW(snap, ctypes.byref(entry)):
                break
    finally:
        k32.CloseHandle(snap)
    return None


HOTKEY_PRESETS = {
    "ctrl+shift+m": ("Ctrl+Shift+M", 0x4006, 0x4D),  # MOD_CONTROL|MOD_SHIFT|MOD_NOREPEAT, M
    "ctrl+alt+s": ("Ctrl+Alt+S", 0x4003, 0x53),      # MOD_CONTROL|MOD_ALT|MOD_NOREPEAT, S
    "ctrl+shift+v": ("Ctrl+Shift+V", 0x4006, 0x56),  # MOD_CONTROL|MOD_SHIFT|MOD_NOREPEAT, V
}


class GlobalHotkey(QAbstractNativeEventFilter):
    """System-wide Windows hotkey via RegisterHotKey."""

    HOTKEY_ID = 0x5348  # 'SH'
    WM_HOTKEY = 0x0312

    def __init__(self, callback):
        super().__init__()
        self._callback = callback
        self._hwnd: int | None = None

    def register(self, hwnd: int, preset: str = "ctrl+shift+m") -> bool:
        if sys.platform != "win32" or not hwnd:
            return False
        self.unregister()
        _, modifiers, vk = HOTKEY_PRESETS.get(preset, HOTKEY_PRESETS["ctrl+shift+m"])
        ok = bool(ctypes.windll.user32.RegisterHotKey(hwnd, self.HOTKEY_ID, modifiers, vk))
        if ok:
            self._hwnd = hwnd
        return ok

    def unregister(self) -> None:
        if sys.platform == "win32" and self._hwnd:
            ctypes.windll.user32.UnregisterHotKey(self._hwnd, self.HOTKEY_ID)
            self._hwnd = None

    def nativeEventFilter(self, eventType, message):
        if sys.platform == "win32" and self._hwnd and eventType == b"windows_generic_MSG":
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == self.WM_HOTKEY and msg.wParam == self.HOTKEY_ID:
                self._callback()
                return True, 0
        return False, 0


VBCABLE_PAGE = "https://vb-audio.com/Cable/"
VBCABLE_FALLBACK_URL = "https://download.vb-audio.com/Download_CABLE/VBCABLE_Driver_Pack46.zip"


def parse_vbcable_zip_url(html: str) -> str:
    """Extract the latest VBCABLE_Driver_Pack zip URL from vb-audio.com/Cable/."""
    matches = re.findall(r"https://download\.vb-audio\.com/Download_CABLE/VBCABLE_Driver_Pack\d+\.zip", html)
    return matches[0] if matches else VBCABLE_FALLBACK_URL


def install_vbcable(stop=None, report=None) -> bool:
    """Download VB-CABLE from vb-audio.com, extract it, and launch the elevated installer."""
    url = VBCABLE_FALLBACK_URL
    try:
        req = urllib.request.Request(VBCABLE_PAGE, headers={"User-Agent": "Shush/1.3"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            url = parse_vbcable_zip_url(resp.read().decode("utf-8", errors="ignore"))
    except Exception:
        pass
    if stop is not None and stop.is_set():
        return False

    with tempfile.TemporaryDirectory(prefix="shush-vbcable-") as tmp:
        tmp_dir = Path(tmp)
        zip_path = tmp_dir / "vbcable.zip"
        req = urllib.request.Request(url, headers={"User-Agent": "Shush/1.3"})
        with urllib.request.urlopen(req, timeout=30) as resp, open(zip_path, "wb") as fh:
            total = int(resp.headers.get("Content-Length") or 0)
            got = 0
            while True:
                if stop is not None and stop.is_set():
                    return False
                chunk = resp.read(65536)
                if not chunk:
                    break
                fh.write(chunk)
                got += len(chunk)
                if report is not None and total > 0:
                    report(min(99, round(got * 100 / total)))

        extract_dir = tmp_dir / "extracted"
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(extract_dir)

        exe = next(extract_dir.rglob("VBCABLE_Setup_x64.exe"), None) or next(extract_dir.rglob("VBCABLE_Setup.exe"), None)
        if exe is None:
            raise FileNotFoundError("VBCABLE_Setup_x64.exe was not found in the downloaded archive.")

        if report is not None:
            report(100)
        cmd = f"Start-Process -FilePath '{str(exe)}' -Verb RunAs -Wait"
        subprocess.run(["powershell", "-NoProfile", "-Command", cmd], check=True)
        return True
