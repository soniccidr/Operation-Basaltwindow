#!/usr/bin/env python3
"""
Operation Basaltwindow -- SDRangel QAM demodulation setup
=========================================================

Configures a running SDRangel instance (via its REST API) to receive a QAM
signal on the range and hand it off to GNU Radio.

What it does
------------
1. Points device set 0 (an Rx device set) at your target frequency / sample rate.
2. Adds a "Channel Analyzer" channel so students can SEE the QAM constellation,
   spectrum, and waterfall in a polished GUI while they hunt the signal.
3. Starts the device.
4. (Optional) arms an I/Q file recording so the captured baseband can be
   replayed into the qam_rx_demod GNU Radio flowgraph offline.

Why "GET -> modify -> PUT": SDRangel's per-device settings keys differ slightly
between hardware and between builds. Instead of hardcoding every field, we read
the device's *current* settings object, change only what we care about
(center frequency + sample rate), and write it back. This survives version drift.

Usage
-----
    # Make sure SDRangel is running with the Web/REST API server enabled
    # (Preferences -> API, default port 8091).

    python3 configure_sdrangel_qam.py --device rtlsdr  --freq 433.0e6 --rate 2.4e6
    python3 configure_sdrangel_qam.py --device hackrf   --freq 915.0e6 --rate 8.0e6
    python3 configure_sdrangel_qam.py --device plutosdr --freq 2.45e9  --rate 4.0e6   # AntSDR E200 speaks Pluto

Requires:  pip install requests
"""
import argparse
import json
import sys
import time

try:
    import requests
except ImportError:
    sys.exit("Please 'pip install requests' first.")

# Map our friendly device name -> (SDRangel hwType, settings sub-object key).
# The settings sub-object key is where centerFrequency / devSampleRate live in
# the device settings JSON returned by SDRangel.
DEVICES = {
    "rtlsdr":   ("RTLSDR",   "rtlSdrSettings"),
    "hackrf":   ("HackRF",   "hackRFInputSettings"),
    "plutosdr": ("PlutoSDR", "plutoSdrInputSettings"),  # AntSDR E200 enumerates as PlutoSDR
    "airspy":   ("Airspy",   "airspySettings"),
}


def api(base):
    def call(method, path, payload=None):
        url = base + path
        r = requests.request(method, url, json=payload, timeout=10)
        if not r.ok:
            print(f"  ! {method} {path} -> {r.status_code}: {r.text[:300]}")
        r.raise_for_status()
        return r.json() if r.text.strip() else {}
    return call


def main():
    ap = argparse.ArgumentParser(description="Configure SDRangel for QAM demod (Basaltwindow)")
    ap.add_argument("--host", default="127.0.0.1", help="SDRangel API host (default 127.0.0.1)")
    ap.add_argument("--port", default=8091, type=int, help="SDRangel API port (default 8091)")
    ap.add_argument("--device", default="rtlsdr", choices=DEVICES.keys())
    ap.add_argument("--freq", default=433.0e6, type=float, help="center frequency in Hz")
    ap.add_argument("--rate", default=2.4e6, type=float, help="device sample rate in Hz")
    ap.add_argument("--dsindex", default=0, type=int, help="device set index to use (default 0)")
    ap.add_argument("--record", action="store_true",
                    help="also add a File Record so captured I/Q can be replayed into GNU Radio")
    args = ap.parse_args()

    base = f"http://{args.host}:{args.port}/sdrangel"
    call = api(base)
    hw_type, settings_key = DEVICES[args.device]
    i = args.dsindex

    print(f"[*] Talking to SDRangel at {base}")
    info = call("GET", "")
    print(f"    version: {info.get('version', '?')}   device sets: {info.get('devicesetlist', {}).get('devicesetcount', '?')}")

    # 1) Bind the hardware to device set i (direction 0 = Rx).
    print(f"[*] Selecting {hw_type} on device set {i} ...")
    try:
        call("PUT", f"/deviceset/{i}/device", {"hwType": hw_type, "direction": 0})
    except Exception:
        print("    (device may already be selected; continuing)")

    # 2) GET current device settings, tweak freq + rate, PUT them back.
    print("[*] Reading current device settings ...")
    settings = call("GET", f"/deviceset/{i}/device/settings")
    sub = settings.setdefault(settings_key, {})
    sub["centerFrequency"] = int(args.freq)
    sub["devSampleRate"] = int(args.rate)
    # Reasonable defaults so students see signal immediately:
    if args.device == "rtlsdr":
        sub.setdefault("gain", 297)      # ~29.7 dB in tenths-of-dB
        sub.setdefault("agc", 1)
    if args.device == "hackrf":
        sub.setdefault("lnaGain", 24)
        sub.setdefault("vgaGain", 20)
        sub.setdefault("lnaExt", 1)      # front-end amp on
    print(f"    -> centerFrequency={sub['centerFrequency']} Hz, devSampleRate={sub['devSampleRate']} Hz")
    call("PUT", f"/deviceset/{i}/device/settings", settings)

    # 3) Add a Channel Analyzer so students can view the constellation + spectrum.
    print("[*] Adding Channel Analyzer channel (constellation view) ...")
    try:
        call("POST", f"/deviceset/{i}/channel",
             {"channelType": "ChannelAnalyzer", "direction": 0})
    except Exception:
        print("    (Channel Analyzer may already exist; continuing)")

    # 4) Optional I/Q recording for offline GNU Radio processing.
    if args.record:
        print("[*] Adding File Record (SigMF/I-Q capture) ...")
        try:
            call("POST", f"/deviceset/{i}/channel",
                 {"channelType": "FileRecord", "direction": 0})
        except Exception:
            print("    (could not add File Record on this build; use GUI 'Record' button instead)")

    # 5) Start the device.
    print("[*] Starting device ...")
    call("POST", f"/deviceset/{i}/device/run")
    time.sleep(1)
    print("[✓] Done. Open SDRangel: you should see the spectrum live. Open the Channel")
    print("    Analyzer's 'Constellation' scope and tune onto the QAM carrier.")
    print("    Hand off to GNU Radio by recording I/Q here and reading the file in qam_rx_demod.grc")


if __name__ == "__main__":
    main()
