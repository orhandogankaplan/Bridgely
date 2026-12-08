# Bridgely

**A bridge between your phone and your Windows PC.** Scan one QR code and your phone can send files, share the clipboard, act as a touchpad and keyboard, control media and slides, watch the screen and lock, sleep or shut down the PC. Everything stays on your own Wi-Fi; nothing goes through the internet and there is no account.

[Türkçe](README.tr.md)

## What it does

| On the phone | |
|---|---|
| **Files** | Send any file; a broken connection resumes where it stopped. Snap & send, scan documents into one clean PDF, back up photos (skips ones already sent), browse PC folders and download. |
| **Clipboard** | Shared clipboard, open links on the PC, type at the cursor, leave a sticky note on the desktop. Links from the PC open with one tap. |
| **Remote** | Touchpad, live keyboard with Ctrl/Alt/Shift/Win, tablet mode mapped 1:1 to the screen (for drawing). |
| **Keys** | Your own Stream Deck: pages, colours, icons; each key runs steps in a row (keys, text, open a link/program/app, media, wait). Edit on the phone or the PC. All installed apps, with icons. |
| **Media** | Now playing (artwork, artist, progress, seek), master volume, per-app mixer, slides mode. |
| **PC** | Live CPU, memory, disk, battery, network, brightness. Watch the screen and control it by touch (click, right click, drag, keyboard), multiple monitors. Programs: get notified when one closes, or close it. Lock, display off, sleep, restart, shut down (with a timer). |
| **More** | Notifications (download finished, battery low/full, watched program closed), typed or spoken commands ("volume 30", "open Spotify"), theme and accent colour, home-screen shortcuts. |

On the PC:

- Windows 11 style window, Turkish and English, first-run tour.
- **Shortcut keys** editor: record a shortcut by pressing it, add steps, try it. "Run command" steps can only be set on the PC.
- **Activity**: everything your phones did on this PC.
- **Automations**: lock the PC when your phone leaves, battery and download notices.
- Drag files onto the window or right-click › **Send to › Bridgely**; folders go as a zip.
- Sticky notes on the desktop, Find my phone, a permission switch for every capability.

The phone side is a web app served by the PC. There is nothing to install on the phone.

## Install

1. Install [Python 3.10+](https://www.python.org/downloads/) (tick *Add python.exe to PATH*).
2. Download this repository and double-click **install.bat**.
3. Scan the QR code with your phone's camera and tap **Connect**. If Windows Firewall asks, allow access on private networks.

Or download `Bridgely-…-windows.zip` from [Releases](../../releases), extract it and run `Bridgely.exe`.

## Security

- A phone pairs only by scanning the QR code shown on the PC. Each code works once; after a phone pairs, a new code is made.
- Each phone gets its own random key. The PC stores only a hash of it. Forget a phone in **Devices** and it is cut off at once.
- Incoming file names are cleaned so a phone can only write inside the download folder. Only files you added for the phone can be downloaded.
- Traffic stays on your local network. It is not encrypted (plain HTTP on the LAN), so use it on networks you trust, such as your home Wi-Fi or your phone's hotspot.
- Settings and the paired-phone list live in `%APPDATA%\Bridgely`, never in this folder.

## Build the .exe

Run `build.bat`. It produces `dist\Bridgely\Bridgely.exe` and, if Inno Setup 6 is installed, `dist\Bridgely-Setup.exe`.

## Development

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m bridgely
python -m unittest discover tests
```

`bridgely/server.py` is the LAN server (HTTP, pairing, WebSocket control channel, uploads and downloads) and has no Qt dependency. `bridgely/winput.py` sends mouse, keyboard, media and power commands through Win32 `SendInput`. `bridgely/web/` is the phone app (plain HTML, CSS and JavaScript, no build step).

## License

MIT
