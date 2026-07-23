#!/usr/bin/env python3
"""Verify the synthetic captures decode as intended and render the reference card.

Proves the physical-layer decode a student would do:
  - LTE : cell search (PSS root -> N_ID_2) + SSS decode (-> N_ID_1) => Physical Cell ID
  - DVB : QAM demod -> byte sync -> MPEG-TS parse (PAT/PMT/PIDs, CRC)
  - WiFi: L-STF autocorrelation (preamble detection)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import make_signals as ms
import parse_ts

D = "/home/claude/basaltwindow/iq_samples"
def load(f): return np.fromfile(f"{D}/{f}", dtype=np.complex64)

print("=" * 66)
print("VERIFICATION")
print("=" * 66)

# ---------------- LTE: cell search -> Physical Cell ID ----------------
lte = [("lte_fdd_5MHz_qpsk_7p68Msps_cf32.iq", 512, 7.68e6, 126),
       ("lte_fdd_10MHz_64qam_15p36Msps_cf32.iq", 1024, 15.36e6, 166),
       ("lte_fdd_20MHz_16qam_30p72Msps_cf32.iq", 2048, 30.72e6, 302)]
for fn, N, fs, expect in lte:
    x = load(fn)
    cpx = 144 * N // 2048
    # 1) PSS: try all 3 roots -> N_ID_2 + timing
    best = None
    for nid2 in (0, 1, 2):
        t = ms.pss_time_symbol(N, nid2); t = t / np.linalg.norm(t)
        c = np.abs(np.correlate(x, t, mode="valid"))
        if best is None or c.max() > best[1]:
            best = (nid2, c.max(), c)
    nid2, _, c = best
    p = int(np.argmax(c))                                  # a PSS useful-part start
    # 2) SSS: symbol before PSS -> decode N_ID_1 + half-frame
    s0 = p - cpx - N
    Y = np.fft.fft(x[s0:s0 + N])
    rx = np.concatenate([Y[N - 31:N], Y[1:32]])            # 62 values, order [-31..-1,+1..+31]
    bscore = None
    for sub in (0, 5):
        for nid1 in range(168):
            d = ms.sss_d(nid1, nid2, sub)
            sc = np.abs(np.vdot(d, rx))
            if bscore is None or sc > bscore[0]:
                bscore = (sc, nid1, sub)
    nid1, sub = bscore[1], bscore[2]
    pci = 3 * nid1 + nid2
    ok = "OK" if pci == expect else f"MISMATCH (expected {expect})"
    print(f"\n{fn}")
    print(f"  cell search: N_ID_2={nid2} (PSS root {ms.PSS_ROOTS[nid2]}), N_ID_1={nid1}, "
          f"half-frame={'subframe0' if sub==0 else 'subframe5'}")
    print(f"  => Physical Cell ID (PCI) = 3*{nid1}+{nid2} = {pci}   [{ok}]")

# ---------------- Wi-Fi: L-STF autocorrelation ----------------
x = load("wifi_80211g_20MHz_20Msps_cf32.iq")
L, W = 16, 64
Nn = len(x) - L - W
P = np.array([np.vdot(x[n:n + W], x[n + L:n + L + W]) for n in range(Nn)])
E1 = np.array([np.vdot(x[n:n + W], x[n:n + W]).real for n in range(Nn)])
E2 = np.array([np.vdot(x[n + L:n + L + W], x[n + L:n + L + W]).real for n in range(Nn)])
M = np.abs(P) / np.sqrt(E1 * E2 + 1e-12)
above = M > 0.85
edges = np.where(above[1:] & ~above[:-1])[0]
edges = edges[np.insert(np.diff(edges) > 300, 0, True)] if len(edges) else edges
print(f"\nwifi_80211g_20MHz_20Msps_cf32.iq")
print(f"  L-STF autocorr coeff max: {M.max():.3f} (ideal 1.0)  bursts detected: {len(edges)}")

# ---------------- DVB-S: demod -> byte sync -> TS parse ----------------
def decode_dvb(fn):
    h = ms.rrc(0.35, 2, 12); sps = 2
    x = load(fn)
    mf = np.convolve(x, h, mode="same")
    phases = [mf[ph::sps] for ph in range(sps)]
    s = phases[int(np.argmax([np.mean(np.abs(p) ** 2) for p in phases]))].astype(complex)
    s /= np.sqrt(np.mean(np.abs(s) ** 2))
    w = np.angle(np.mean((s ** 4)[1:] * np.conj((s ** 4)[:-1]))) / 4.0
    s = s * np.exp(-1j * w * np.arange(len(s)))
    ideal = np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]) / np.sqrt(2)
    keys = [(0, 0), (0, 1), (1, 1), (1, 0)]
    evm = np.sqrt(np.mean(np.min(np.abs(s[:, None] - ideal[None, :]) ** 2, axis=1)))
    for rot in range(4):                                   # resolve 90-deg ambiguity
        z = s * np.exp(-1j * np.pi / 2 * rot)
        nn = np.argmin(np.abs(z[:, None] - ideal[None, :]), axis=1)
        bits = np.array([b for k in nn for b in keys[k]], dtype=np.uint8)
        for boff in range(8):
            bb = bits[boff:]; bb = bb[:(len(bb) // 8) * 8]
            r = parse_ts.parse_stream(np.packbits(bb).tobytes())
            if r.get("synced") and r["crc"]["pat"] and r["crc"]["pmt"]:
                return evm, r
    return evm, None

for fn in ("dvbs_video_qpsk_2Msym_4Msps_cf32.iq", "dvbs_rickroll_qpsk_2Msym_4Msps_cf32.iq"):
    evm, r = decode_dvb(fn)
    print(f"\n{fn}")
    print(f"  QPSK demod EVM {evm*100:.1f}%  ->  MPEG-TS decode:")
    if r:
        print(f"    TS sync OK, {r['packets']} packets, PAT/PMT/SDT CRC valid")
        if r.get("service"):
            print(f"    Service (SDT): \"{r['service']['name']}\"  (provider {r['service']['provider']})")
        seen = set()
        for epid, stype in r["streams"]:
            if (epid, stype) in seen: continue
            seen.add((epid, stype))
            print(f"    stream PID 0x{epid:04X} type 0x{stype:02X} ({parse_ts.STREAM_TYPES.get(stype,'?')})")
        if r.get("text"):
            head = r["text"].splitlines()[0]
            rr = "RICK ROLLED" if "RICK ROLLED" in r["text"] else "text payload"
            print(f"    decoded data-stream {rr}: \"{head}\"")
    else:
        print("    TS decode FAILED")

# ======================= REFERENCE CARD =======================
sigs = [
    ("LTE FDD 5 MHz DL  (PCI 126, QPSK)", "lte_fdd_5MHz_qpsk_7p68Msps_cf32.iq", 7.68e6),
    ("LTE FDD 10 MHz DL  (PCI 166, 64-QAM)", "lte_fdd_10MHz_64qam_15p36Msps_cf32.iq", 15.36e6),
    ("LTE FDD 20 MHz DL  (PCI 302, 16-QAM)", "lte_fdd_20MHz_16qam_30p72Msps_cf32.iq", 30.72e6),
    ("DVB-S digital video  (QPSK, RRC 0.35, MPEG-TS)", "dvbs_video_qpsk_2Msym_4Msps_cf32.iq", 4e6),
    ("DVB-S 'RICK ROLL'  (QPSK, decodable SDT + text)", "dvbs_rickroll_qpsk_2Msym_4Msps_cf32.iq", 4e6),
    ("Wi-Fi 802.11g 20 MHz  (OFDM bursts)", "wifi_80211g_20MHz_20Msps_cf32.iq", 20e6),
]
ACC = "#2563eb"
fig, ax = plt.subplots(len(sigs), 2, figsize=(12, 3.0 * len(sigs)), facecolor="white")
for r, (title, fn, fs) in enumerate(sigs):
    x = load(fn)
    seg = 1024; acc = np.zeros(seg); cnt = 0
    for i in range(0, len(x) - seg, seg):
        acc += np.abs(np.fft.fftshift(np.fft.fft(x[i:i + seg] * np.hanning(seg)))) ** 2; cnt += 1
    psd = 10 * np.log10(acc / max(cnt, 1) + 1e-12)
    f = np.linspace(-fs / 2, fs / 2, seg) / 1e6
    ax[r, 0].plot(f, psd, color=ACC, lw=0.8)
    ax[r, 0].set_title(title + " — PSD", fontsize=10, fontweight="bold")
    ax[r, 0].set_xlabel("Baseband frequency (MHz)"); ax[r, 0].set_ylabel("dB")
    ax[r, 0].grid(True, color="#e5e7eb", lw=0.5)
    ax[r, 1].specgram(x, NFFT=256, Fs=fs / 1e6, noverlap=128, cmap="viridis")
    ax[r, 1].set_title(title + " — spectrogram", fontsize=10, fontweight="bold")
    ax[r, 1].set_xlabel("Time (a.u.)"); ax[r, 1].set_ylabel("MHz")
fig.suptitle("Operation Basaltwindow — Signal Reference Card (synthetic captures)",
             fontsize=14, fontweight="bold", y=0.997)
fig.tight_layout(rect=[0, 0, 1, 0.99])
fig.savefig("/home/claude/basaltwindow/signal_reference_card.png", dpi=120, bbox_inches="tight")
print("\nwrote signal_reference_card.png")
