# Basaltwindow I/Q sample library

All files are **interleaved complex float32** (I, Q, I, Q, …) — GNU Radio's native
`complex` file type. In a GNU Radio **File Source** set *Output Type = complex* and
*Sample Rate* to the value in the filename. In SDRangel, use the **File Input**
device at the same sample rate.

> **What these are.** High-fidelity *synthetic* baseband captures with
> standards-faithful structure: correct occupied bandwidths, OFDM/framing/cyclic-
> prefix parameters, real LTE PSS **and SSS** (so the cell ID decodes), real 802.11
> preamble structure, and a **valid MPEG-TS** (real PAT/PMT, PIDs, CRCs) in the
> video. They support measurement, recognition, synchronization, constellation work,
> and physical-layer decode — but the FEC / scrambling layers a full protocol
> receiver adds (LTE turbo-coded MIB/SIB, DVB-S Reed-Solomon + Viterbi, etc.) are
> intentionally omitted. Baseband, small deliberate CFO + mild noise.

## Files

| File | Standard | Samp rate | Occupied BW | Modulation | Decodes to |
|---|---|---|---|---|---|
| `qpsk_2Msps_cf32.iq` | Generic QPSK (RRC) | 2.0 Msps | ~1.35 MHz | QPSK | symbols |
| `qam16_2Msps_cf32.iq` | Generic 16-QAM (RRC) | 2.0 Msps | ~1.35 MHz | 16-QAM | symbols |
| `lte_fdd_5MHz_qpsk_7p68Msps_cf32.iq` | LTE FDD DL | 7.68 Msps | 4.5 MHz | OFDM, QPSK REs | **PCI 126** |
| `lte_fdd_10MHz_64qam_15p36Msps_cf32.iq` | LTE FDD DL | 15.36 Msps | 9.0 MHz | OFDM, 64-QAM REs | **PCI 166** |
| `lte_fdd_20MHz_16qam_30p72Msps_cf32.iq` | LTE FDD DL | 30.72 Msps | 18.0 MHz | OFDM, 16-QAM REs | **PCI 302** |
| `dvbs_video_qpsk_2Msym_4Msps_cf32.iq` | DVB-S-style video | 4.0 Msps | ~2.7 MHz | QPSK, RRC β=0.35 | **MPEG-TS program map** (service "Basaltwindow News HD") |
| `dvbs_rickroll_qpsk_2Msym_4Msps_cf32.iq` | DVB-S-style video | 4.0 Msps | ~2.7 MHz | QPSK, RRC β=0.35 | **MPEG-TS + SDT + text** — service "Never Gonna Give You Up" 🎵 |
| `wifi_80211g_20MHz_20Msps_cf32.iq` | 802.11g Wi-Fi | 20.0 Msps | ~16.6 MHz | OFDM bursts | preamble / bursts |

Companion files: `dvbs_video_reference.ts` and `dvbs_rickroll_reference.ts` (the
ground-truth transport streams), plus `VERIFICATION_REPORT.txt`. Parse a TS with
`python3 parse_ts.py dvbs_rickroll_reference.ts` — it prints the DVB service name and
extracts the embedded data-stream text.

### The rickroll capture (a decode reward)

`dvbs_rickroll_...iq` is a fully valid DVB-S-style stream whose **SDT** (Service
Description Table) names the service **"Never Gonna Give You Up"** and whose private
data stream (PID 0x00A0, type 0x06) carries an ASCII message. A student who
demodulates the QPSK, byte-syncs on 0x47, and parses the TS gets *rickrolled by
their own receiver* — and in doing so exercises DVB service information and payload
extraction, not just constellation recovery. (The payload is original text; no song
is embedded — the joke is the service name and the reveal.)

## Verified decode (see VERIFICATION_REPORT.txt)

- **LTE — Physical Cell ID.** Real PSS (Zadoff-Chu) + SSS (m-sequences per 3GPP
  36.211). A cell search recovers **PCI 126 / 166 / 302** for the three files
  (PCI = 3·N_ID_1 + N_ID_2), and PSS lands at exactly **5.00 ms** spacing.
- **DVB-S video — transport stream.** QAM demod → 0x47 byte sync → MPEG-TS parse
  yields **Program 1, H.264 video PID 0x0100, AAC audio PID 0x0101**, with valid
  PAT/PMT CRCs — decoded end-to-end from the I/Q (EVM ≈ 10%).
- **Wi-Fi.** L-STF gives the textbook 16-sample periodic autocorrelation
  (coeff ≈ 0.98); **21 bursts** detected with idle gaps.

## The decode boundary (be honest with students)

You genuinely recover a real cell ID and a real program map from raw I/Q — the same
operations real receivers perform. What these captures omit, on purpose, is the FEC /
descramble / higher-layer stack that turns a program map into playable video or a
PCI into a cell's full system information. On real signals those are extra, defined
steps (srsRAN, a DVB decoder), not a different skill. The demodulation you practice
here is the physical layer all of it stands on.

## Suggested exercises

- **Identify by spectrum:** single-carrier RRC (DVB) vs flat OFDM haystack + DC null
  (LTE) vs bursty OFDM (Wi-Fi). Measure each occupied bandwidth; check the reference card.
- **LTE cell search → PCI:** correlate the three PSS roots for N_ID_2, decode SSS for
  N_ID_1, combine. Template: `pss_time_symbol(N, n_id_2)` and `sss_d(...)` in `make_signals.py`.
- **DVB decode:** run the DVB file through `qam_rx_demod.grc`, byte-align on 0x47, and
  `parse_ts.py` the result; compare to `dvbs_video_reference.ts`.
- **Wi-Fi burst detection:** L-STF 16-sample autocorrelation to mark packet starts.

## Hardware note (over-the-air replay)

Reading these from **file** works on any workstation regardless of SDR. To **transmit**
them over the air you need a wideband TX: the 15.36 / 30.72 / 20 Msps files require
**HackRF One** or **AntSDR E200** (RTL-SDR is receive-only, ≤ 2.4 Msps). Respect the lab
guide's Appendix B authorization rules before radiating.

## Regenerating

`make_signals.py` builds every file; `verify_signals.py` re-runs the decode checks and
rebuilds `signal_reference_card.png`. Run under the Python matching your GNU Radio bindings.
