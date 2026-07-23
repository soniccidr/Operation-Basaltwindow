#!/usr/bin/env python3
"""Operation Basaltwindow -- extra I/Q sample generator.

Synthesizes standards-faithful synthetic baseband captures for the lab's signal
zoo: LTE (5/10/20 MHz downlink), DVB-S-style digital video, and 802.11g Wi-Fi.

These are teaching captures: correct bandwidths, OFDM/framing/CP parameters, real
LTE PSS + SSS synchronization signals (so the Physical Cell ID is decodable),
real Wi-Fi preamble structure, and a valid MPEG-TS (real PAT/PMT, PIDs, CRCs) for
the video. They are built for measurement, signal recognition, synchronization,
constellation work, and physical-layer decode -- but the FEC / scrambling layers a
full protocol receiver adds (LTE turbo/CRC-masked MIB, DVB-S RS+Viterbi, etc.) are
intentionally omitted. Baseband, small deliberate CFO + mild noise.

Output: interleaved complex float32 (GNU Radio 'complex' file type).
"""
import numpy as np
import os

OUT = "/home/claude/basaltwindow/iq_samples"
os.makedirs(OUT, exist_ok=True)


def save_cf32(sig, fname, peak=0.6):
    sig = sig / np.max(np.abs(sig)) * peak
    sig.astype(np.complex64).tofile(os.path.join(OUT, fname))
    n = sig.size
    print(f"  wrote {fname:42s} {n:>9d} samples  {n*8/1e6:5.2f} MB")
    return sig


def qam_syms(n, order, rng):
    if order == 2:
        return (rng.integers(0, 2, n) * 2 - 1).astype(complex)
    m = int(round(np.sqrt(order)))
    lv = np.arange(-(m - 1), m, 2)
    pts = np.array([complex(i, q) for i in lv for q in lv])
    pts /= np.sqrt(np.mean(np.abs(pts) ** 2))
    return pts[rng.integers(0, order, n)]


def add_cfo_noise(sig, fs, cfo_hz, snr_db, rng):
    n = np.arange(sig.size)
    sig = sig * np.exp(2j * np.pi * cfo_hz / fs * n)
    p = np.mean(np.abs(sig) ** 2)
    npow = p / (10 ** (snr_db / 10))
    sig = sig + (rng.standard_normal(sig.size) + 1j * rng.standard_normal(sig.size)) * np.sqrt(npow / 2)
    return sig


# =================================================================== LTE
# PSS: Zadoff-Chu, root selects N_ID_2 (0->25, 1->29, 2->34).
PSS_ROOTS = {0: 25, 1: 29, 2: 34}


def pss_freq(n_id_2=0):
    u = PSS_ROOTS[n_id_2]
    n = np.arange(63)
    d = np.exp(-1j * np.pi * u * n * (n + 1) / 63.0)
    return np.delete(d, 31)                       # puncture DC -> 62 values


def pss_time_symbol(N, n_id_2=0):
    """PSS-only OFDM symbol (no CP): the cell-search correlation template."""
    X = np.zeros(N, dtype=complex)
    p = pss_freq(n_id_2)
    X[1:32] = p[31:]
    X[N - 31:N] = p[:31]
    return np.fft.ifft(X) * np.sqrt(N)


def _mseq(taps):
    x = [0, 0, 0, 0, 1]
    for i in range(26):
        x.append(int(np.sum([x[i + t] for t in taps]) % 2))
    return 1 - 2 * np.array(x[:31])


def sss_d(n_id_1, n_id_2, subframe):
    """3GPP TS 36.211 6.11.2 SSS: 62 BPSK values encoding N_ID_1 and half-frame."""
    s_t = _mseq([0, 2])           # x(i+5)=x(i+2)+x(i)
    c_t = _mseq([0, 3])           # x(i+5)=x(i+3)+x(i)
    z_t = _mseq([0, 1, 2, 4])     # x(i+5)=x(i+4)+x(i+2)+x(i+1)+x(i)
    qp = n_id_1 // 30
    q = (n_id_1 + qp * (qp + 1) // 2) // 30
    mp = n_id_1 + q * (q + 1) // 2
    m0 = mp % 31
    m1 = (m0 + mp // 31 + 1) % 31
    n = np.arange(31)
    s0 = s_t[(n + m0) % 31]; s1 = s_t[(n + m1) % 31]
    c0 = c_t[(n + n_id_2) % 31]; c1 = c_t[(n + n_id_2 + 3) % 31]
    z0 = z_t[(n + (m0 % 8)) % 31]; z1 = z_t[(n + (m1 % 8)) % 31]
    d = np.zeros(62)
    if subframe == 0:
        d[0::2] = s0 * c0
        d[1::2] = s1 * c1 * z0
    else:                          # subframe 5 (swap)
        d[0::2] = s1 * c0
        d[1::2] = s0 * c1 * z1
    return d.astype(complex)


def make_lte(fft, rb, order, n_frames, fname, n_id_1, n_id_2, cfo_hz, snr_db, seed):
    rng = np.random.default_rng(seed)
    N, scs = fft, 15000
    fs = N * scs
    n_sc = rb * 12
    half = n_sc // 2
    cp0 = 160 * N // 2048
    cpx = 144 * N // 2048
    pos = np.arange(1, half + 1)
    neg = np.arange(N - half, N)
    p = pss_freq(n_id_2)
    total = 140 * n_frames
    chunks = []
    for si in range(total):
        l = si % 7
        slot = (si // 7) % 20
        cp = cp0 if l == 0 else cpx
        X = np.zeros(N, dtype=complex)
        data = qam_syms(n_sc, order, rng)
        X[pos] = data[half:]
        X[neg] = data[:half]
        if slot in (0, 10) and l == 6:                       # PSS
            X[1:32] = p[31:]; X[N - 31:N] = p[:31]
        if slot in (0, 10) and l == 5:                       # SSS
            d = sss_d(n_id_1, n_id_2, 0 if slot == 0 else 5)
            X[1:32] = d[31:]; X[N - 31:N] = d[:31]
        x = np.fft.ifft(X) * np.sqrt(N)
        chunks.append(np.concatenate([x[-cp:], x]))
    sig = np.concatenate(chunks)
    sig = add_cfo_noise(sig, fs, cfo_hz, snr_db, rng)
    sig = save_cf32(sig, fname)
    pci = 3 * n_id_1 + n_id_2
    return fs, sig, pci, n_id_1, n_id_2


# =================================================================== DVB-S video
def crc32_mpeg(data):
    crc = 0xFFFFFFFF
    for b in data:
        crc ^= b << 24
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if (crc & 0x80000000) else (crc << 1) & 0xFFFFFFFF
    return crc


def _psi_packet(pid, section, cc):
    payload = bytes([0x00]) + section              # pointer_field + section
    payload = payload + bytes([0xFF] * (184 - len(payload)))
    hdr = bytes([0x47, 0x40 | ((pid >> 8) & 0x1F), pid & 0xFF, 0x10 | (cc & 0x0F)])
    return hdr + payload[:184]


def _data_packet(pid, cc, pusi, payload):
    payload = payload + bytes([0xFF] * (184 - len(payload)))
    b1 = ((0x40 if pusi else 0x00) | ((pid >> 8) & 0x1F))
    hdr = bytes([0x47, b1, pid & 0xFF, 0x10 | (cc & 0x0F)])
    return hdr + payload[:184]


def build_pat(ts_id=0x0001, pmt_pid=0x1000, prog=0x0001):
    b = [0x00, 0x00, 0x00, (ts_id >> 8) & 0xFF, ts_id & 0xFF, 0xC1, 0x00, 0x00,
         (prog >> 8) & 0xFF, prog & 0xFF, 0xE0 | ((pmt_pid >> 8) & 0x1F), pmt_pid & 0xFF]
    sl = len(b) - 3 + 4
    b[1] = 0xB0 | ((sl >> 8) & 0x0F); b[2] = sl & 0xFF
    crc = crc32_mpeg(bytes(b))
    b += [(crc >> 24) & 0xFF, (crc >> 16) & 0xFF, (crc >> 8) & 0xFF, crc & 0xFF]
    return bytes(b)


def build_pmt(prog=0x0001, pcr_pid=0x0100, streams=((0x1B, 0x0100), (0x0F, 0x0101))):
    b = [0x02, 0x00, 0x00, (prog >> 8) & 0xFF, prog & 0xFF, 0xC1, 0x00, 0x00,
         0xE0 | ((pcr_pid >> 8) & 0x1F), pcr_pid & 0xFF, 0xF0, 0x00]
    for stype, pid in streams:
        b += [stype, 0xE0 | ((pid >> 8) & 0x1F), pid & 0xFF, 0xF0, 0x00]
    sl = len(b) - 3 + 4
    b[1] = 0xB0 | ((sl >> 8) & 0x0F); b[2] = sl & 0xFF
    crc = crc32_mpeg(bytes(b))
    b += [(crc >> 24) & 0xFF, (crc >> 16) & 0xFF, (crc >> 8) & 0xFF, crc & 0xFF]
    return bytes(b)


def build_sdt(service_name, provider, service_id=0x0001, tsid=0x0001, onid=0x0001):
    """DVB Service Description Table (PID 0x0011, table_id 0x42) naming the service."""
    name = service_name.encode()[:200]
    prov = provider.encode()[:200]
    dlen = 1 + 1 + len(prov) + 1 + len(name)                      # service_descriptor 0x48 body
    svc_desc = bytes([0x48, dlen, 0x01, len(prov)]) + prov + bytes([len(name)]) + name
    dll = len(svc_desc)
    service = bytes([(service_id >> 8) & 0xFF, service_id & 0xFF, 0xFC,
                     0x80 | ((dll >> 8) & 0x0F), dll & 0xFF]) + svc_desc
    b = [0x42, 0x00, 0x00, (tsid >> 8) & 0xFF, tsid & 0xFF, 0xC1, 0x00, 0x00,
         (onid >> 8) & 0xFF, onid & 0xFF, 0xFF] + list(service)
    sl = len(b) - 3 + 4
    b[1] = 0xF0 | ((sl >> 8) & 0x0F); b[2] = sl & 0xFF
    crc = crc32_mpeg(bytes(b))
    b += [(crc >> 24) & 0xFF, (crc >> 16) & 0xFF, (crc >> 8) & 0xFF, crc & 0xFF]
    return bytes(b)


def build_ts(n_symbols, rng, service_name=None, provider="Basaltwindow", text=None):
    """Valid MPEG-TS. PAT (PID0) + PMT (PID0x1000) every cycle, video (0x100) and
    audio (0x101) elementary streams, optional SDT service name (PID0x11) and an
    ASCII text data stream (PID0xA0). Returns bytes."""
    streams = [(0x1B, 0x0100), (0x0F, 0x0101)]
    TPID = 0x00A0
    if text is not None:
        streams = streams + [(0x06, TPID)]                       # 0x06 = PES private data
    pat = build_pat()
    pmt = build_pmt(streams=tuple(streams))
    sdt = build_sdt(service_name, provider) if service_name else None
    tb = text.encode() if isinstance(text, str) else (text or b"")
    need = (n_symbols * 2) // 8 + 188
    pkts, tpos = [], 0
    cc = {0x0000: 0, 0x1000: 0, 0x0011: 0, 0x0100: 0, 0x0101: 0, TPID: 0}
    while len(pkts) * 188 < need:
        pkts.append(_psi_packet(0x0000, pat, cc[0x0000])); cc[0x0000] = (cc[0x0000] + 1) & 0xF
        pkts.append(_psi_packet(0x1000, pmt, cc[0x1000])); cc[0x1000] = (cc[0x1000] + 1) & 0xF
        if sdt is not None:
            pkts.append(_psi_packet(0x0011, sdt, cc[0x0011])); cc[0x0011] = (cc[0x0011] + 1) & 0xF
        if tb:
            for _ in range(3):
                pusi = 1 if tpos == 0 else 0
                chunk = tb[tpos:tpos + 184]
                tpos = 0 if tpos + 184 >= len(tb) else tpos + 184
                pkts.append(_data_packet(TPID, cc[TPID], pusi, chunk)); cc[TPID] = (cc[TPID] + 1) & 0xF
        for k in range(14):                                      # video packets
            pusi = 1 if k == 0 else 0
            pes = bytes([0x00, 0x00, 0x01, 0xE0, 0, 0, 0x80, 0, 0]) if pusi else b""
            body = pes + bytes(rng.integers(0, 256, 184 - len(pes)).tolist())
            pkts.append(_data_packet(0x0100, cc[0x0100], pusi, body)); cc[0x0100] = (cc[0x0100] + 1) & 0xF
        for k in range(3):                                       # audio packets
            pusi = 1 if k == 0 else 0
            pes = bytes([0x00, 0x00, 0x01, 0xC0, 0, 0, 0x80, 0, 0]) if pusi else b""
            body = pes + bytes(rng.integers(0, 256, 184 - len(pes)).tolist())
            pkts.append(_data_packet(0x0101, cc[0x0101], pusi, body)); cc[0x0101] = (cc[0x0101] + 1) & 0xF
        pkts.append(_data_packet(0x1FFF, 0, 0, b""))             # null/stuffing
    return b"".join(pkts)


def rrc(beta, sps, span):
    N = span * sps
    t = (np.arange(N + 1) - N / 2) / sps
    h = np.zeros_like(t)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-9:
            h[i] = 1 - beta + 4 * beta / np.pi
        elif abs(abs(4 * beta * ti) - 1.0) < 1e-9:
            h[i] = (beta / np.sqrt(2)) * ((1 + 2 / np.pi) * np.sin(np.pi / (4 * beta)) +
                                          (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta)))
        else:
            h[i] = (np.sin(np.pi * ti * (1 - beta)) + 4 * beta * ti * np.cos(np.pi * ti * (1 + beta))) / \
                   (np.pi * ti * (1 - (4 * beta * ti) ** 2))
    return h / np.sqrt(np.sum(h ** 2))


# QPSK Gray map used for the DVB stream (2 bits -> point). Shared with the decoder.
QPSK_MAP = {(0, 0): (1 + 1j), (0, 1): (-1 + 1j), (1, 1): (-1 - 1j), (1, 0): (1 - 1j)}


RICKROLL_TEXT = (
    "=== OPERATION BASALTWINDOW / RF RANGE -- DECODE CONFIRMED ===\n"
    "Nice work, operator. You locked the carrier, recovered symbol timing,\n"
    "sliced the QPSK constellation to bits, byte-synced on 0x47, and parsed\n"
    "this MPEG transport stream all the way down to its service data.\n"
    "\n"
    "In doing so, you have been officially RICK ROLLED over software-defined\n"
    "radio. The DVB service name in the SDT table gives it away.\n"
    "\n"
    "The lesson: every 'boring' signal on the waterfall is a payload waiting\n"
    "to be decoded. Master the physical layer and the whole spectrum opens up.\n"
    "Never gonna stop learning. 73 and good hunting. -- Basaltwindow\n"
)


def make_dvbs(fname, ts_fname, Rs=2.0e6, sps=2, beta=0.35, dur=0.03, cfo_hz=900, snr_db=30,
              seed=11, service_name=None, provider="Basaltwindow", text=None):
    rng = np.random.default_rng(seed)
    fs = Rs * sps
    nsym = int(Rs * dur)
    ts = build_ts(nsym, rng, service_name=service_name, provider=provider, text=text)
    with open(os.path.join(OUT, ts_fname), "wb") as f:
        f.write(ts)
    bits = np.unpackbits(np.frombuffer(ts, dtype=np.uint8))
    bits = bits[:(len(bits) // 2) * 2].reshape(-1, 2)
    syms = np.array([QPSK_MAP[(int(a), int(b))] for a, b in bits]) / np.sqrt(2)
    up = np.zeros(len(syms) * sps, dtype=complex)
    up[::sps] = syms
    h = rrc(beta, sps, 12)
    sig = np.convolve(up, h, mode="same")
    sig = add_cfo_noise(sig, fs, cfo_hz, snr_db, rng)
    sig = save_cf32(sig, fname)
    print(f"    reference transport stream: {ts_fname}  ({len(ts)//188} TS packets)")
    return fs, sig, ts


# =================================================================== Wi-Fi 802.11g
STF53 = np.sqrt(13 / 6) * np.array([
    0, 0, 1 + 1j, 0, 0, 0, -1 - 1j, 0, 0, 0, 1 + 1j, 0, 0, 0, -1 - 1j, 0, 0, 0, -1 - 1j, 0, 0, 0,
    1 + 1j, 0, 0, 0, 0, 0, 0, 0, -1 - 1j, 0, 0, 0, -1 - 1j, 0, 0, 0, 1 + 1j, 0, 0, 0, 1 + 1j, 0, 0,
    0, 1 + 1j, 0, 0, 0, 1 + 1j, 0, 0], dtype=complex)
LTF53 = np.array([
    1, 1, -1, -1, 1, 1, -1, 1, -1, 1, 1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1, 1, 1, 1,
    0, 1, -1, -1, 1, 1, -1, 1, -1, 1, -1, -1, -1, -1, -1, 1, 1, -1, -1, 1, -1, 1, -1, 1, 1, 1, 1],
    dtype=complex)
PILOT_IDX = np.array([-21, -7, 7, 21])
DATA_IDX = np.array([i for i in range(-26, 27) if i != 0 and i not in PILOT_IDX])


def _place64(seq53):
    X = np.zeros(64, dtype=complex)
    X[np.arange(-26, 27) % 64] = seq53
    return X


def make_wifi(fname, n_bursts=22, fs=20e6, cfo_hz=2000, snr_db=30, seed=5):
    rng = np.random.default_rng(seed)
    NFFT, CP = 64, 16
    x64 = np.fft.ifft(_place64(STF53)); stf = np.tile(x64, 4)[:160]
    x64L = np.fft.ifft(_place64(LTF53)); ltf = np.concatenate([x64L[-32:], x64L, x64L])

    def ofdm_symbol(order):
        X = np.zeros(64, dtype=complex)
        X[DATA_IDX % 64] = qam_syms(len(DATA_IDX), order, rng)
        X[PILOT_IDX % 64] = np.array([1, 1, 1, -1], dtype=complex)
        x = np.fft.ifft(X) * np.sqrt(64)
        return np.concatenate([x[-CP:], x])

    parts, orders = [], [4, 16, 64]
    for b in range(n_bursts):
        order = orders[b % len(orders)]
        ndata = rng.integers(6, 20)
        burst = np.concatenate([stf, ltf, ofdm_symbol(2)] + [ofdm_symbol(order) for _ in range(ndata)])
        burst = burst / np.sqrt(np.mean(np.abs(burst) ** 2))
        parts.append(burst); parts.append(np.zeros(int(rng.integers(300, 1200)), dtype=complex))
    sig = np.concatenate(parts)
    sig = add_cfo_noise(sig, fs, cfo_hz, snr_db, rng)
    sig = save_cf32(sig, fname)
    return fs, sig, stf, ltf


if __name__ == "__main__":
    print("LTE (with decodable Physical Cell ID):")
    make_lte(512, 25, 4, 3, "lte_fdd_5MHz_qpsk_7p68Msps_cf32.iq",
             n_id_1=42, n_id_2=0, cfo_hz=800, snr_db=30, seed=101)   # PCI 126
    make_lte(1024, 50, 64, 2, "lte_fdd_10MHz_64qam_15p36Msps_cf32.iq",
             n_id_1=55, n_id_2=1, cfo_hz=1200, snr_db=28, seed=102)  # PCI 166
    make_lte(2048, 100, 16, 1, "lte_fdd_20MHz_16qam_30p72Msps_cf32.iq",
             n_id_1=100, n_id_2=2, cfo_hz=1500, snr_db=27, seed=103)  # PCI 302
    print("DVB-S digital video (valid MPEG-TS):")
    make_dvbs("dvbs_video_qpsk_2Msym_4Msps_cf32.iq", "dvbs_video_reference.ts",
              service_name="Basaltwindow News HD", provider="Basaltwindow")
    print("DVB-S digital video -- the decodable RICK ROLL:")
    make_dvbs("dvbs_rickroll_qpsk_2Msym_4Msps_cf32.iq", "dvbs_rickroll_reference.ts",
              seed=77, service_name="Never Gonna Give You Up", provider="RickTV",
              text=RICKROLL_TEXT)
    print("Wi-Fi:")
    make_wifi("wifi_80211g_20MHz_20Msps_cf32.iq")
    print("done")
