---
title: "Program of Instruction — Operation Basaltwindow"
subtitle: "Conquering the RF Spectrum: SDR, IQ, and Digital Signal Demodulation"
date: "RF Range · Part 2 (follow-on to Coldferry)"
---

# Program of Instruction (POI)

## Operation Basaltwindow — Conquering the RF Spectrum

**Version 1.0 · RF Range Series · Part 2 (follow-on to Coldferry)**

> Handling: Training material. The signal captures used in this course are
> **synthetic** and standards-faithful; they are not real intercepts. Live
> transmission on the range is governed by the authorization rules in Block 0 and
> the Lab Guide, Appendix B.

---

## 1. Course description

Operation Basaltwindow is a hands-on program that takes a student from "I can see a
signal on a waterfall" to "I can pull the bits out of it." It teaches the physical
layer of modern digital radio — complex IQ sampling, quadrature amplitude modulation
(QAM), and the synchronization and equalization a receiver must perform — and then
proves those skills against realistic captures of LTE, digital video (DVB), and
Wi-Fi. The primary tool is **GNU Radio** (where students build a receiver block by
block); the secondary tool is **SDRangel** (a polished GUI for hunting and
visualizing signals). The course is deliberately practical: every concept is paired
with a flowgraph, a capture, or a range exercise.

Where Coldferry (Part 1) built fluency with the SDR as an instrument — tuning,
reading spectra and waterfalls, recognizing signals by shape — Basaltwindow builds
the ability to **demodulate and decode**. By graduation, a student has recovered a
QAM constellation from noise, transmitted and received their own signal on the
range, decoded a real LTE Physical Cell ID, and parsed a digital-video transport
stream — all from raw IQ.

## 2. Course goals

On completion the student will be able to:

1. Explain, from first principles, how information is carried on an RF signal using
   amplitude and phase, and why complex IQ is the natural representation.
2. Recognize and classify signals from their spectral and temporal signatures.
3. Build a complete digital receiver in GNU Radio and explain the purpose of each
   synchronization and equalization stage.
4. Demodulate QPSK and QAM signals to bits, in simulation, on the bench, and over
   the air.
5. Perform real physical-layer decode: LTE cell search to a Physical Cell ID, and
   DVB transport-stream parsing to a program map.
6. Operate safely and lawfully on an RF range.
7. Articulate the boundary between physical-layer demodulation and the higher
   protocol/FEC layers, and know where to go next.

## 3. Target audience and prerequisites

**Audience.** RF-aware personnel who are new to digital signal processing (DSP):
technicians, analysts, and operators who have completed Coldferry or have equivalent
SDR familiarity.

**Prerequisites.**

- Coldferry (Part 1) or equivalent: comfort tuning an SDR and reading a spectrum/
  waterfall.
- Basic algebra and comfort with the idea of a sine wave. No prior DSP, complex
  numbers, or GNU Radio experience is assumed — these are taught from the ground up.
- Basic Linux command-line familiarity.

## 4. Course data

| Item | Value |
|---|---|
| Total length | ~62 instructional hours (≈ 8 training days) |
| Delivery | Instructor-led, lab-based; ~30% lecture / 70% hands-on |
| Class size | 8–12 students (1 instructor + 1 assistant recommended) |
| Student : SDR ratio | 1 : 1 for RTL-SDR; shared HackRF/AntSDR per 2–3 students |
| Software | GNU Radio 3.10, SDRangel, Linux workstation (native or VM) |
| Provided materials | Lab Guide, three GNU Radio flowgraphs, SDRangel config, signal library (IQ captures), reference card, this POI |

## 5. Instructional method

The course follows a **build-it-to-understand-it** philosophy. Each block pairs a
short lecture with a lab in which the student constructs or operates the thing being
taught. Difficulty ramps in three passes: **simulation** (no hardware, safe to
experiment), **bench loopback** (real RF, conducted, low risk), and **over-the-air**
(the range). Assessment is continuous (knowledge checks + graded labs) and
culminates in a practical capstone.

## 6. Blocks of instruction

Each block lists its enabling learning objectives (ELOs), topics, the hands-on lab
(mapped to the provided bundle), and its assessment.

### Block 0 — Orientation, safety & spectrum authorization (2 h)

- **ELOs:** State range safety and RF authorization rules; identify the kit; set up
  the software environment.
- **Topics:** Course roadmap; RF exposure and equipment safety; transmit
  authorization and coordination; the hardware fleet (RTL-SDR, HackRF One, AntSDR
  E200, KrakenSDR); installing GNU Radio 3.10 and SDRangel.
- **Lab:** Stand up the workstation; confirm each SDR enumerates; open GNU Radio
  Companion and SDRangel.
- **Assessment:** Safety check-off (must pass before any transmit block).

### Block 1 — RF & spectrum fundamentals (4 h)

- **ELOs:** Describe frequency, amplitude, phase, bandwidth, dB, and the spectrum/
  waterfall; relate a signal's bandwidth to its data rate.
- **Topics:** The sine wave as a carrier; amplitude/phase/frequency; power in dB and
  dBm; noise floor and SNR; spectrum vs waterfall; sampling and Nyquist (intuitive).
- **Lab:** Survey the band with an SDR; measure occupied bandwidth and SNR of several
  signals.
- **Assessment:** Knowledge check (10 questions).

### Block 2 — SDR hardware & the toolchain (4 h)

- **ELOs:** Explain how an SDR turns RF into IQ samples; select the right radio for a
  task; navigate GNU Radio Companion and SDRangel.
- **Topics:** SDR architecture (RF front end, ADC, decimation); sample rate and
  its limits (why RTL-SDR ≤ 2.4 Msps, why HackRF/AntSDR reach 20 Msps); half- vs
  full-duplex; GNU Radio flowgraph model; SDRangel device sets and channels.
- **Lab:** Build a "hello spectrum" flowgraph (source → QT frequency sink);
  reproduce it in SDRangel via its REST API (`configure_sdrangel_qam.py`).
- **Assessment:** Graded lab (flowgraph runs; correct sample-rate reasoning).

### Block 3 — Reading the spectrum: detection & recognition (4 h) *(Coldferry bridge)*

- **ELOs:** Classify a signal as single-carrier vs OFDM vs bursty from its signature;
  estimate its parameters by eye.
- **Topics:** Signatures — single-carrier RRC "shoulders," flat OFDM "haystack" with
  a DC null, bursty packetized transmissions; symbol rate ≈ bandwidth ÷ (1+β);
  using the **signal reference card**.
- **Lab:** Identify every capture in the signal library from its PSD/spectrogram
  alone; record your reasoning; check against the reference card.
- **Assessment:** Signal-ID quiz (match captures to standards).

### Block 4 — IQ & complex baseband (4 h)

- **ELOs:** Explain why a signal is represented as complex IQ; interpret a
  constellation; relate IQ to amplitude and phase.
- **Topics:** The rotating-arrow picture; in-phase (I) and quadrature (Q); complex
  baseband; the constellation diagram; frequency offset as constellation rotation.
- **Lab:** Open the loopback simulation (`qam_loopback_sim.grc`); observe the
  "before sync" cloud rotate; relate what you see to IQ.
- **Assessment:** Knowledge check.

### Block 5 — Digital modulation & QAM (6 h)

- **ELOs:** Describe QPSK/16-QAM/64-QAM; compute bits per symbol; explain Gray
  coding, pulse shaping, and the bandwidth/robustness trade-off.
- **Topics:** Symbol mapping and Gray codes; bits/symbol = log₂(points); root-raised-
  cosine pulse shaping and roll-off β; why denser constellations carry more bits but
  tolerate less noise; differential encoding and phase ambiguity.
- **Lab:** In the simulation, switch the shared constellation object from QPSK to
  16-QAM (Lab Guide §6); compare robustness to added noise.
- **Assessment:** Graded lab + problem set (bandwidth/bit-rate calculations).

### Block 6 — The QAM receiver: synchronization & equalization (8 h)

- **ELOs:** Explain and tune each receiver stage; diagnose a constellation by its
  failure mode.
- **Topics:** The five jobs — AGC (level), FLL (coarse carrier), polyphase clock sync
  (timing), CMA equalizer (channel), Costas loop (fine carrier) — then slicing to
  bits and differential decode. Loop bandwidths and their trade-offs; failure
  signatures (spinning ring, radial smear, breathing).
- **Lab:** Build/operate `qam_rx_demod.grc`; break and fix each stage; run
  `verify_demod.py` to measure EVM and prove lock.
- **Assessment:** Graded practical (achieve a clean lock; explain each block).

### Block 7 — Real-world signals I: single-carrier & digital video (DVB) (6 h)

- **ELOs:** Recognize and demodulate a single-carrier QAM signal; parse a digital-
  video transport stream.
- **Topics:** DVB-style QPSK video; RRC in the wild; MPEG transport stream framing
  (188-byte packets, 0x47 sync, PAT/PMT/PIDs, SDT service names); the demod → byte-
  sync → parse chain.
- **Lab:** Demodulate `dvbs_video_...iq` and run `parse_ts.py` to recover the program
  map (H.264 video / AAC audio PIDs). Then demodulate `dvbs_rickroll_...iq` — decode
  its SDT service name and extract its data-stream text. *(Yes, the receiver will
  rickroll you. Take the win — you decoded DVB service information.)*
- **Assessment:** Graded lab (correct program map + service name recovered).

### Block 8 — Real-world signals II: OFDM (LTE & Wi-Fi) (8 h)

- **ELOs:** Explain OFDM; recognize LTE and Wi-Fi; describe their frame/burst
  structure.
- **Topics:** Why OFDM (multipath robustness, spectral efficiency); subcarriers,
  cyclic prefix, FFT-based reception; LTE downlink frame (10 ms, PSS/SSS, resource
  elements); Wi-Fi bursts (L-STF/L-LTF preambles, pilots).
- **Lab:** Explore the three LTE captures and the Wi-Fi capture; measure bandwidths;
  detect the Wi-Fi preamble by L-STF autocorrelation; locate LTE PSS by correlation.
- **Assessment:** Knowledge check + graded detection lab.

### Block 9 — Physical-layer decode: LTE cell search & DVB transport stream (6 h)

- **ELOs:** Perform an LTE cell search to a Physical Cell ID; parse a DVB transport
  stream to its structure; state the decode boundary.
- **Topics:** PSS (Zadoff-Chu) → N_ID_2 and timing; SSS (m-sequences) → N_ID_1 and
  half-frame; PCI = 3·N_ID_1 + N_ID_2; TS/PSI parsing and CRC validation; what FEC/
  scrambling/higher layers add on real signals.
- **Lab:** Recover the Physical Cell ID from each LTE capture (expected 126 / 166 /
  302) and confirm with `verify_signals.py`; parse both DVB streams end-to-end.
- **Assessment:** Graded practical (correct PCIs and program maps).

### Block 10 — Capstone: range exercise & signal hunt (8 h)

- **ELOs:** Independently transmit, hunt, receive, and decode on the range under
  authorization.
- **Topics:** Range coordination; safe TX; end-to-end operation.
- **Lab (capstone):** Under authorization, transmit a QAM signal (HackRF/AntSDR),
  have a partner hunt and demodulate it on a separate receive station, characterize
  the link vs range/SNR, and capture IQ for offline decode. Instructor injects one
  "mystery" library capture for the student to identify and decode cold.
- **Assessment:** Capstone rubric (see §7).

### Block 11 — Beyond the physical layer: FEC, protocols, DF & where next (2 h)

- **ELOs:** Describe the layers above demodulation and plausible follow-on paths.
- **Topics:** Forward error correction (Reed-Solomon, Viterbi/LDPC, turbo);
  scrambling/interleaving; full protocol stacks (srsRAN, DVB decoders); direction
  finding with KrakenSDR; higher-order QAM and decision-feedback equalization.
- **Assessment:** Final written exam.

## 7. Assessment strategy

| Component | Weight | Form |
|---|---|---|
| Knowledge checks (Blocks 1–5, 8, 11) | 20% | Short quizzes |
| Graded labs (Blocks 2, 5, 6, 7, 9) | 35% | Practical, pass/fail with rubric |
| Signal-ID & decode practicals (Blocks 3, 9) | 15% | Timed identification/decode |
| Capstone (Block 10) | 20% | Practical rubric |
| Final written exam (Block 11) | 10% | Comprehensive |

**Capstone rubric (summary).** Transmits safely and within authorization (gate:
must pass); establishes a link and achieves a clean constellation lock; demodulates
to bits; correctly identifies and decodes the injected mystery capture (LTE PCI or
DVB program map); briefs the result and states the decode boundary accurately.

## 8. Equipment & materials

**Per student:** Linux workstation (GNU Radio 3.10 + SDRangel), RTL-SDR, antenna,
headphones, the Basaltwindow bundle.

**Shared (per 2–3 students):** HackRF One and/or AntSDR E200 (transmit-capable),
coax, in-line attenuators (30–40 dB), dummy loads, a KrakenSDR (optional, DF
extension).

**Range:** Coordinated, authorized frequencies; spectrum monitoring; safety gear per
local policy.

## 9. Safety & legal

Transmit only on authorized frequencies and power levels, with range coordination.
Prefer conducted (cabled, attenuated) tests over radiating. Start at the lowest
transmit gain that works. Never connect a transmitter to a receiver without
attenuation. Full rules: Lab Guide, Appendix B. The Block 0 safety check-off is a
prerequisite to all transmit activities.

## 10. Instructor guidance

- Lead every block with the "before" picture (a broken/blurred constellation or an
  unknown spectrum) so students feel the problem before the solution.
- Keep the simulation open constantly; it is the fastest way to demonstrate any
  effect safely.
- Emphasize failure signatures — most learning happens when a lock breaks.
- Be scrupulously honest about the decode boundary (Block 9/11). Students should
  leave confident *and* accurate about what they can and cannot yet do.
- The rickroll capture (Block 7) is a morale device; use it to make the point that
  every "boring" signal is a payload.

## 11. References & further reading

- GNU Radio project documentation and the PSK/QAM demodulation tutorials.
- SDRangel documentation (device, channels, REST API).
- 3GPP TS 36.211 (LTE physical channels & modulation — PSS/SSS).
- ETSI EN 300 468 (DVB Service Information — SDT) and ISO/IEC 13818-1 (MPEG-2
  systems / transport stream).
- IEEE 802.11 (OFDM PHY — preamble structure).
- A first course in digital communications (any standard text) for QAM, pulse
  shaping, and synchronization theory.

## 12. Glossary (selected)

**IQ / complex baseband** — a signal represented as in-phase (I) and quadrature (Q)
components, one complex number per sample. **Constellation** — plot of symbol IQ
values. **QAM** — quadrature amplitude modulation. **RRC** — root-raised-cosine pulse
shaping; **β** roll-off. **AGC / FLL / Costas / CMA** — receiver stages for level,
coarse-carrier, fine-carrier, and blind equalization. **OFDM** — orthogonal
frequency-division multiplexing. **PSS/SSS** — LTE primary/secondary sync signals.
**PCI** — LTE Physical Cell ID. **PAT/PMT/SDT/PID** — MPEG/DVB transport-stream
tables and packet identifiers. **EVM** — error vector magnitude (constellation
tightness). **CFO** — carrier frequency offset.

## Appendix A — Bundle-to-block mapping

| Bundle asset | Used in |
|---|---|
| `Basaltwindow_Lab_Guide.docx` | All blocks (student reference) |
| `flowgraphs/qam_loopback_sim.grc` | Blocks 4–6 |
| `flowgraphs/qam_tx_range.grc`, `qam_rx_demod.grc` | Blocks 6, 7, 10 |
| `sdrangel/` (config + README) | Blocks 2, 7 |
| `iq_samples/` LTE captures | Blocks 8, 9 |
| `iq_samples/dvbs_video_*`, `dvbs_rickroll_*` | Blocks 7, 9 |
| `iq_samples/wifi_*` | Block 8 |
| `parse_ts.py` | Blocks 7, 9 |
| `verify_demod.py`, `verify_signals.py` | Blocks 6, 9 (proof of decode) |
| `signal_reference_card.png` | Blocks 3, 8 |

## Appendix B — Suggested 8-day schedule

| Day | Blocks | Focus |
|---|---|---|
| 1 | 0, 1 | Safety, RF fundamentals |
| 2 | 2, 3 | Toolchain, signal recognition |
| 3 | 4, 5 | IQ, QAM |
| 4 | 6 | The QAM receiver (build & tune) |
| 5 | 7 | DVB video decode (incl. the rickroll) |
| 6 | 8 | OFDM: LTE & Wi-Fi |
| 7 | 9 | LTE cell search & TS decode |
| 8 | 10, 11 | Capstone + beyond the physical layer |

*— End of Program of Instruction —*
