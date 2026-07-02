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

### Connecting to the real "Jarvis Pi" backend

The backend is a **Tailscale** node named `jarvis`. Its current tailnet IP is **`100.87.255.54`**;
note that `main.py` still hardcodes an older address (`100.122.254.86`). To reach the Pi from a
Cloud Agent VM, Tailscale must run in **userspace networking mode** (the default TUN mode does not
work in these VMs):

```bash
curl -fsSL https://tailscale.com/install.sh | sudo sh
sudo tailscaled --tun=userspace-networking \
  --outbound-http-proxy-listen=localhost:1054 --socks5-server=localhost:1055 &
# Non-interactive (preferred, reusable): needs a Tailscale auth key
sudo tailscale up --authkey "$TS_AUTHKEY" --accept-routes --hostname=cursor-cloud-agent
# or interactive: run `sudo tailscale up --accept-routes` and open the printed login URL
```

Verify connectivity with
`curl --proxy socks5h://localhost:1055 http://100.87.255.54:5000/ask -d '{"prompt":"Ahoj Jarvisi, slysis me?"}'`.

Because `main.py` uses plain `requests` (not proxy-aware) and Tailscale is in userspace mode, the app
cannot reach the Pi on its own. Easiest way to run the **unmodified** app against the real Pi: alias
its hardcoded IP (`100.122.254.86`) to loopback and run a tiny local HTTP forwarder on
`100.122.254.86:5000` that relays each request to `http://100.87.255.54:5000` through the SOCKS proxy
(`requests` + `proxies={"http": "socks5h://localhost:1055"}`). The app then talks to the forwarder,
which reaches the Pi over Tailscale — no code change and no proxy env vars needed.

**Latency gotcha:** the Pi runs a local LLM. Most queries take ~25 s, but `main.py` uses a **10 s
timeout** (`requests.post(..., timeout=10)`), so slow answers show `Server je offline.` even though
the Pi is reachable. Only fast-path prompts (greetings / wake phrases such as
`Ahoj Jarvisi, slysis me?` → `Ano, pane, funguju.`) return within the app's timeout. Give any local
forwarder a generous timeout (e.g. 90 s).

If you only need to exercise the send→response flow **without** the real Pi, alias the IP to
loopback and run a tiny stand-in server that answers `POST /ask` with `{"response": "..."}`:

```bash
sudo ifconfig lo:0 100.122.254.86 netmask 255.255.255.255 up
# then run any HTTP server bound to 100.122.254.86:5000 handling POST /ask
# (remove the alias before using real Tailscale: sudo ifconfig lo:0 down)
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
