"""Thin ctypes wrappers around the few Win32 calls Bridgely needs.

No pywin32 dependency. On other systems every function is a harmless no-op
so the app can still be started for development.
"""

from __future__ import annotations

import os
import sys

IS_WINDOWS = sys.platform == "win32"

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x8, 0x4000
VK_V = 0x56
VK_CONTROL = 0x11
WM_HOTKEY = 0x0312
KEYEVENTF_KEYUP = 0x2
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                    ctypes.POINTER(wintypes.DWORD)]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    user32.MessageBoxW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]

    class MSG(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("message", wintypes.UINT), ("wParam", wintypes.WPARAM),
                    ("lParam", wintypes.LPARAM), ("time", wintypes.DWORD), ("pt", wintypes.POINT)]


def register_hotkey(hwnd: int, hotkey_id: int, modifiers: int, vk: int) -> bool:
    if not IS_WINDOWS:
        return False
    return bool(user32.RegisterHotKey(hwnd, hotkey_id, modifiers | MOD_NOREPEAT, vk))


def unregister_hotkey(hwnd: int, hotkey_id: int) -> None:
    if IS_WINDOWS:
        user32.UnregisterHotKey(hwnd, hotkey_id)


def hotkey_id_from_message(message_ptr: int) -> int | None:
    """If the native message is WM_HOTKEY, return its id."""
    if not IS_WINDOWS:
        return None
    msg = MSG.from_address(int(message_ptr))
    if msg.message == WM_HOTKEY:
        return int(msg.wParam)
    return None


def foreground_window() -> int:
    return int(user32.GetForegroundWindow() or 0) if IS_WINDOWS else 0


def focus_window(hwnd: int) -> None:
    if IS_WINDOWS and hwnd and user32.IsWindow(hwnd):
        user32.SetForegroundWindow(hwnd)


def send_ctrl_v() -> None:
    if not IS_WINDOWS:
        return
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(VK_V, 0, 0, 0)
    user32.keybd_event(VK_V, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)


def clipboard_owner_app() -> str | None:
    """The program that put the current content on the clipboard (better than the foreground window)."""
    if not IS_WINDOWS:
        return None
    try:
        user32.GetClipboardOwner.restype = wintypes.HWND
        owner = user32.GetClipboardOwner()
    except Exception:
        return None
    return process_name(int(owner)) if owner else None


def process_name(hwnd: int) -> str | None:
    """'chrome.exe' for a Chrome window, or None."""
    if not IS_WINDOWS or not hwnd:
        return None
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not handle:
        return None
    try:
        size = wintypes.DWORD(1024)
        buf = ctypes.create_unicode_buffer(size.value)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return os.path.basename(buf.value)
        return None
    finally:
        kernel32.CloseHandle(handle)


# ----------------------------------------------------------------- autostart
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pythonw() -> str:
    exe = sys.executable
    w = os.path.join(os.path.dirname(exe), "pythonw.exe")
    return w if os.path.exists(w) else exe


def launch_target() -> tuple[str, str]:
    """(program, arguments) that start Bridgely from anywhere."""
    if getattr(sys, "frozen", False):  # packaged .exe
        return sys.executable, ""
    return pythonw(), f'"{os.path.join(PROJECT_DIR, "Bridgely.pyw")}"'


def _launch_command() -> str:
    exe, args = launch_target()
    return f'"{exe}" {args} --background'.replace("  ", " ")


def autostart_enabled(name: str = "Bridgely") -> bool:
    if not IS_WINDOWS:
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, name)
            return True
    except OSError:
        return False


def set_autostart(enabled: bool, name: str = "Bridgely") -> None:
    if not IS_WINDOWS:
        return
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, _launch_command())
        else:
            try:
                winreg.DeleteValue(key, name)
            except FileNotFoundError:
                pass


def data_dir() -> str:
    if "--screenshots" in sys.argv:  # showcase run: a throwaway vault, never the user's own
        import tempfile
        return os.path.join(tempfile.gettempdir(), "Bridgely-showcase")
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "Bridgely")


def message_box(title: str, text: str, error: bool = True) -> None:
    """Native dialog that works even if Qt failed to start."""
    if IS_WINDOWS:
        user32.MessageBoxW(None, text, title, 0x10 if error else 0x40)


def png_to_ico(png: bytes, size: int = 256) -> bytes:
    """Wrap one PNG image in an .ico container (Vista+ reads PNG icons)."""
    import struct
    dim = 0 if size >= 256 else size
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(png), 6 + 16)
    return header + entry + png


def create_shortcut(lnk_path: str, target: str, args: str, icon: str, workdir: str, description: str) -> bool:
    """Make a .lnk through PowerShell's WScript.Shell (no pywin32 needed)."""
    if not IS_WINDOWS:
        return False
    import subprocess

    def q(v: str) -> str:
        return "'" + v.replace("'", "''") + "'"
    ps = (f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut({q(lnk_path)});"
          f"$s.TargetPath={q(target)};$s.Arguments={q(args)};$s.WorkingDirectory={q(workdir)};"
          f"$s.IconLocation={q(icon)};$s.Description={q(description)};$s.Save()")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                       capture_output=True, creationflags=0x08000000)
    return r.returncode == 0


def known_folder(name: str) -> str:
    """'desktop' or 'programs' (Start menu) for the current user."""
    if name == "programs":
        return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs")
    if IS_WINDOWS:
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0:  # CSIDL_DESKTOPDIRECTORY
            return buf.value
    return os.path.join(os.path.expanduser("~"), "Desktop")


def system_dark() -> bool:
    """True when Windows apps are set to dark mode (default True elsewhere)."""
    if not IS_WINDOWS:
        return True
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
    except OSError:
        return True


# ------------------------------------------------------------ glass effect
def set_glass(hwnd: int, enabled: bool, tint_rgba: tuple[int, int, int, int] = (18, 20, 25, 150)) -> bool:
    """Blurred 'acrylic' background behind a frameless window (Windows 10 1803+ / 11)."""
    if not IS_WINDOWS or not hwnd:
        return False

    class ACCENT_POLICY(ctypes.Structure):
        _fields_ = [("AccentState", ctypes.c_int), ("AccentFlags", ctypes.c_int),
                    ("GradientColor", ctypes.c_uint), ("AnimationId", ctypes.c_int)]

    class WINCOMPATTRDATA(ctypes.Structure):
        _fields_ = [("Attribute", ctypes.c_int), ("Data", ctypes.POINTER(ACCENT_POLICY)),
                    ("SizeOfData", ctypes.c_size_t)]

    r, g, b, a = tint_rgba
    accent = ACCENT_POLICY(4 if enabled else 0, 2 if enabled else 0, (a << 24) | (b << 16) | (g << 8) | r, 0)
    data = WINCOMPATTRDATA(19, ctypes.pointer(accent), ctypes.sizeof(accent))
    try:
        ok = bool(user32.SetWindowCompositionAttribute(wintypes.HWND(hwnd), ctypes.byref(data)))
        corner = ctypes.c_int(2 if enabled else 0)  # DWMWCP_ROUND on Windows 11
        ctypes.windll.dwmapi.DwmSetWindowAttribute(wintypes.HWND(hwnd), 33, ctypes.byref(corner), 4)
        return ok
    except (AttributeError, OSError):
        return False


def allow_firewall(port: int) -> bool:
    """Ask Windows (with a UAC prompt) to let phones on private networks reach the phone-link port."""
    if not IS_WINDOWS:
        return False
    args = (f'advfirewall firewall add rule name="Bridgely phone link" dir=in action=allow '
            f'protocol=TCP localport={int(port)} profile=private')
    shell32 = ctypes.windll.shell32
    shell32.ShellExecuteW.restype = ctypes.c_void_p
    r = shell32.ShellExecuteW(None, "runas", "netsh", args, None, 0)
    return (r or 0) > 32


def system_accent() -> str | None:
    """The accent colour chosen in Windows Settings, as #rrggbb (None if unknown)."""
    if not IS_WINDOWS:
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\DWM") as key:
            v = winreg.QueryValueEx(key, "AccentColor")[0] & 0xFFFFFFFF  # 0xAABBGGRR
    except OSError:
        return None
    r, g, b = v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF
    return f"#{r:02x}{g:02x}{b:02x}"


# --------------------------------------------------------- phone network
def _ps(script: str, timeout: float = 25) -> str:
    import subprocess
    r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                       capture_output=True, timeout=timeout, creationflags=0x08000000)
    return r.stdout.decode("utf-8", "replace")


def python_programs() -> list[str]:
    """Every python executable that may be the one listening for the phone."""
    out = []
    for folder in {os.path.dirname(sys.executable), sys.base_prefix, sys.prefix,
                   os.path.join(sys.prefix, "Scripts")}:
        for exe in ("python.exe", "pythonw.exe"):
            path = os.path.join(folder, exe)
            if os.path.exists(path) and path not in out:
                out.append(path)
    if getattr(sys, "frozen", False):
        out.append(sys.executable)
    return out


def phone_network_report() -> dict:
    """What could stop a phone from reaching this PC. Read-only, no admin needed."""
    rep = {"public": [], "blocked": 0, "error": None}
    if not IS_WINDOWS:
        return rep
    try:
        text = _ps("Get-NetConnectionProfile | ForEach-Object { \"$($_.Name)|$($_.NetworkCategory)\" }")
        for line in text.splitlines():
            name, _, cat = line.strip().rpartition("|")
            if cat.strip() == "Public":
                rep["public"].append(name)
        progs = ",".join("'" + p.replace("'", "''") + "'" for p in python_programs())
        text = _ps(f"$p=@({progs}); Get-NetFirewallApplicationFilter | Where-Object {{ $p -contains $_.Program }} | "
                   "Get-NetFirewallRule | Where-Object { $_.Action -eq 'Block' -and $_.Direction -eq 'Inbound' "
                   "-and $_.Enabled -eq 'True' } | Measure-Object | ForEach-Object { $_.Count }")
        rep["blocked"] = int((text.strip() or "0").splitlines()[-1])
    except Exception as exc:  # report, never crash the dialog
        rep["error"] = str(exc)
    return rep


def fix_phone_network(port: int, data_folder: str) -> bool:
    """One UAC prompt: unblock Python for inbound connections on private networks, open the port,
    and switch connected Public networks to Private."""
    if not IS_WINDOWS:
        return False
    progs = ",".join("'" + p.replace("'", "''") + "'" for p in python_programs())
    script = f"""
$p = @({progs})
Get-NetFirewallApplicationFilter | Where-Object {{ $p -contains $_.Program }} | Get-NetFirewallRule |
    Where-Object {{ $_.Action -eq 'Block' -and $_.Direction -eq 'Inbound' }} | Remove-NetFirewallRule
Get-NetFirewallRule -DisplayName 'Bridgely phone link*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
foreach ($exe in $p) {{
    New-NetFirewallRule -DisplayName 'Bridgely phone link' -Direction Inbound -Program $exe -Action Allow `
        -Profile Private,Domain | Out-Null
}}
New-NetFirewallRule -DisplayName 'Bridgely phone link (port)' -Direction Inbound -Protocol TCP `
    -LocalPort {int(port)} -Action Allow -Profile Private,Domain | Out-Null
Get-NetConnectionProfile | Where-Object {{ $_.NetworkCategory -eq 'Public' }} |
    Set-NetConnectionProfile -NetworkCategory Private
"""
    os.makedirs(data_folder, exist_ok=True)
    path = os.path.join(data_folder, "fix-phone-link.ps1")
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(script)
    shell32 = ctypes.windll.shell32
    shell32.ShellExecuteW.restype = ctypes.c_void_p
    r = shell32.ShellExecuteW(None, "runas", "powershell.exe",
                              f'-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{path}"', None, 0)
    return (r or 0) > 32


# ---------------------------------------------------------- mica
def windows_build() -> int:
    if not IS_WINDOWS:
        return 0
    try:
        return sys.getwindowsversion().build
    except Exception:
        return 0


def set_backdrop(hwnd: int, kind: str, dark: bool, tint=(32, 32, 32, 150)) -> bool:
    """Mica (Windows 11 22H2+), Acrylic, or none behind a frameless translucent window."""
    if not IS_WINDOWS or not hwnd:
        return False
    try:
        dwm = ctypes.windll.dwmapi
        h = wintypes.HWND(hwnd)
        val = ctypes.c_int(1 if dark else 0)
        dwm.DwmSetWindowAttribute(h, 20, ctypes.byref(val), 4)  # immersive dark mode
        if kind == "Mica" and windows_build() >= 22621:
            set_glass(hwnd, False)

            class MARGINS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]
            dwm.DwmExtendFrameIntoClientArea(h, ctypes.byref(MARGINS(-1, -1, -1, -1)))
            corner = ctypes.c_int(2)
            dwm.DwmSetWindowAttribute(h, 33, ctypes.byref(corner), 4)
            backdrop = ctypes.c_int(2)  # DWMSBT_MAINWINDOW (Mica)
            return dwm.DwmSetWindowAttribute(h, 38, ctypes.byref(backdrop), 4) == 0
        if kind in ("Acrylic", "Mica"):  # Mica falls back to acrylic before 22H2
            return set_glass(hwnd, True, tint)
        backdrop = ctypes.c_int(1)  # DWMSBT_NONE
        dwm.DwmSetWindowAttribute(h, 38, ctypes.byref(backdrop), 4)
        return set_glass(hwnd, False)
    except (AttributeError, OSError):
        return False
