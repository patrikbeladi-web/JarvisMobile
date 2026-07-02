# JARVIS Mobile

A single-file Kivy application (`main.py`) — a terminal-style chat client (Czech/Slovak UI) that
sends prompts to a remote AI backend and speaks/displays the reply. It is packaged into an Android
APK via Buildozer. Dependencies are declared in `buildozer.spec` (`requirements =`); there is no
`requirements.txt`.

## Cursor Cloud specific instructions

### Running the app in development

The app runs directly on the desktop with the Python venv (no APK build needed for dev iteration):

```bash
cd /workspace && DISPLAY=:1 .venv/bin/python main.py
```

`DISPLAY=:1` is the XFCE/TigerVNC desktop that the computer-use pane connects to, so the Kivy
window shows up there. Rendering uses software OpenGL (llvmpipe), which is expected.

### Backend dependency (non-obvious)

The backend URL is **hardcoded** in `main.py` to `http://100.122.254.86:5000/ask` (a private
Tailscale-style IP) and is **not part of this repo**. Without it, the app still runs and the send
path works, but responses show `Server je offline.`

To exercise the real send→response flow locally without editing code, alias that IP to loopback and
run a tiny stand-in server that answers `POST /ask` with `{"response": "..."}`:

```bash
sudo ifconfig lo:0 100.122.254.86 netmask 255.255.255.255 up
# then run any HTTP server bound to 100.122.254.86:5000 handling POST /ask
```

### Voice features (non-obvious)

`plyer` STT/TTS are Android-only. On the desktop the "POVEDZTE ROZKAZ" mic button won't produce
input, but the bottom text field is a full fallback (type + Enter). TTS calls are wrapped in
try/except and fail silently, so desktop runs are unaffected.

### Building the APK (heavy / production path)

`buildozer android debug` produces `bin/*.apk` but downloads the Android SDK/NDK and needs JDK 17 +
the apt build deps listed in `.github/workflows/buildozer.yml`. This is the packaging path and is
not needed for day-to-day development.

### Tests / lint

There are no automated tests or linter configured. Use `python -m py_compile main.py` as a basic
syntax sanity check.
