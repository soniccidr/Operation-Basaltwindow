// Operation Basaltwindow — Student Lab Guide (docx)
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  ImageRun, PageBreak, TableOfContents, PageOrientation, LevelFormat,
} = require("docx");

const ACCENT = "1E3A8A", ACCENT2 = "2563EB", CODEBG = "F1F5F9", GREY = "475569";
const MONO = "Consolas";

const P = (text, opts = {}) => new Paragraph({
  spacing: { after: opts.after ?? 120, line: 276 },
  alignment: opts.align,
  children: [new TextRun({ text, bold: opts.bold, italics: opts.italics,
    size: opts.size ?? 22, color: opts.color, font: opts.font })],
});

// prose paragraph with mixed runs
const RP = (runs, opts = {}) => new Paragraph({
  spacing: { after: opts.after ?? 120, line: 276 },
  children: runs.map(r => new TextRun({ text: r.t, bold: r.b, italics: r.i,
    size: r.size ?? 22, font: r.font, color: r.color })),
});

const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 280, after: 140 },
  children: [new TextRun({ text: t, bold: true, size: 30, color: ACCENT })] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 220, after: 100 },
  children: [new TextRun({ text: t, bold: true, size: 25, color: ACCENT2 })] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, spacing: { before: 160, after: 80 },
  children: [new TextRun({ text: t, bold: true, size: 22, color: GREY })] });

// numbered / bulleted steps
const bullet = (t, level = 0) => new Paragraph({ numbering: { reference: "bl", level },
  spacing: { after: 60, line: 264 }, children: [new TextRun({ text: t, size: 22 })] });
const step = (t, level = 0) => new Paragraph({ numbering: { reference: "steps", level },
  spacing: { after: 70, line: 264 }, children: [new TextRun({ text: t, size: 22 })] });

// code block: one shaded monospace paragraph per line
const code = (lines) => lines.map((ln, i) => new Paragraph({
  shading: { type: ShadingType.CLEAR, fill: CODEBG },
  spacing: { after: i === lines.length - 1 ? 140 : 0, before: i === 0 ? 40 : 0, line: 250 },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: ACCENT2, space: 6 } },
  children: [new TextRun({ text: ln || " ", font: MONO, size: 19, color: "0F172A" })],
}));

const note = (label, t) => new Paragraph({
  shading: { type: ShadingType.CLEAR, fill: "FEF9C3" },
  spacing: { before: 80, after: 140, line: 264 },
  border: { left: { style: BorderStyle.SINGLE, size: 24, color: "CA8A04", space: 8 } },
  children: [new TextRun({ text: label + "  ", bold: true, size: 21, color: "854D0E" }),
             new TextRun({ text: t, size: 21, color: "3F2D0A" })],
});

// generic table helper
function table(headers, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const hcell = (t, w) => new TableCell({ width: { size: w, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: ACCENT },
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: [new Paragraph({ children: [new TextRun({ text: t, bold: true, color: "FFFFFF", size: 20 })] })] });
  const dcell = (t, w, alt) => new TableCell({ width: { size: w, type: WidthType.DXA },
    shading: alt ? { type: ShadingType.CLEAR, fill: "F8FAFC" } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: t.split("\n").map(line => new Paragraph({ spacing: { after: 20 },
      children: [new TextRun({ text: line, size: 19 })] })) });
  return new Table({
    columnWidths: widths, width: { size: total, type: WidthType.DXA },
    rows: [
      new TableRow({ tableHeader: true, children: headers.map((h, i) => hcell(h, widths[i])) }),
      ...rows.map((r, ri) => new TableRow({ children: r.map((c, i) => dcell(c, widths[i], ri % 2 === 1)) })),
    ],
  });
}

const img = fs.readFileSync("/home/claude/basaltwindow/constellation_before_after.png");

const children = [];

// ---------- Cover ----------
children.push(new Paragraph({ spacing: { before: 1600, after: 60 }, alignment: AlignmentType.CENTER,
  children: [new TextRun({ text: "OPERATION BASALTWINDOW", bold: true, size: 56, color: ACCENT })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
  children: [new TextRun({ text: "Demodulating IQ & QAM with GNU Radio and SDRangel", size: 30, color: ACCENT2 })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 500 },
  children: [new TextRun({ text: "RF Range — Part 2 (follow-on to Coldferry)", size: 24, italics: true, color: GREY })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
  children: [new ImageRun({ type: "png", data: img, transformation: { width: 560, height: 280 } })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 700 },
  children: [new TextRun({ text: "Student Lab Guide", size: 22, color: GREY, italics: true })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ text: "Hardware: RTL-SDR · HackRF One · KrakenSDR · AntSDR E200     |     Software: GNU Radio 3.10 · SDRangel", size: 18, color: GREY })] }));
children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------- TOC ----------
children.push(H1("Contents"));
[
  ["1.", "Overview & prerequisites"],
  ["2.", "The range kit — what each radio is for"],
  ["3.", "The ideas you need (from the ground up)"],
  ["4.", "Software setup"],
  ["5.", "Exercise 1 — Build the receiver in pure simulation"],
  ["6.", "Switching a flowgraph from QPSK to 16-QAM"],
  ["7.", "Exercise 2 — Bench loopback (transmit, then receive)"],
  ["8.", "Exercise 3 — Over the air on the range"],
  ["9.", "Exercise 4 — SDRangel demod station & handoff"],
  ["10.", "Receiver block reference"],
  ["11.", "Check-your-understanding questions"],
  ["12.", "Troubleshooting"],
  ["A.", "Appendix A — The Basaltwindow bundle"],
  ["B.", "Appendix B — Transmitting safely and legally"],
  ["C.", "Appendix C — Signal library & real-world decode"],
].forEach(([n, t]) => children.push(new Paragraph({
  spacing: { after: 90, line: 264 }, indent: { left: 200 },
  children: [
    new TextRun({ text: n + "  ", bold: true, size: 22, color: ACCENT2 }),
    new TextRun({ text: t, size: 22 }),
  ] })));
children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------- 1. Overview ----------
children.push(H1("1. Overview & prerequisites"));
children.push(RP([
  { t: "Coldferry (Part 1) got you comfortable with an SDR as an instrument: plugging in a receiver, tuning, reading a spectrum and waterfall, and recognizing signals by their shape. " },
  { t: "Basaltwindow picks up exactly there. " , b: true},
  { t: "The goal of this lab is to stop treating a signal as a picture on a waterfall and start pulling the actual bits out of it. We do that with the most important idea in modern digital radio: " },
  { t: "quadrature amplitude modulation (QAM)", b: true },
  { t: ", and its representation as complex IQ samples." },
]));
children.push(P("By the end you will have transmitted your own QAM signal, received it, and recovered the symbols — first entirely in software, then on a bench cable, then over the air on the range. You will drive two toolchains that professionals actually use: GNU Radio, where you build the receiver block by block and see exactly what each recovery stage does, and SDRangel, a polished GUI you can use to hunt a signal fast and watch its constellation form in real time."));
children.push(H3("Who this is for"));
children.push(P("You are RF-aware but new to DSP. You do not need prior experience with complex numbers, filtering, or GNU Radio. Everything is built from the ground up. If you have a signals or comms background, skim Section 3 and move faster."));
children.push(H3("What you need"));
children.push(bullet("A workstation running GNU Radio 3.10 (Linux native, or a Linux VM) and SDRangel."));
children.push(bullet("At least one SDR from the range kit (see Section 2). A transmit-capable board (HackRF One or AntSDR E200) is required for the transmit exercises; RTL-SDR / KrakenSDR are receive-only."));
children.push(bullet("The Basaltwindow file bundle: three GNU Radio flowgraphs, the SDRangel config script, and two sample I/Q capture files. You can complete Exercise 1 and most of Exercise 2 with no hardware at all, using the provided captures."));
children.push(note("Authorization first.", "You will radiate RF in this lab. Only transmit on frequencies and at power levels your range is authorized to use, and only with the range's coordination. When in doubt, use the bench-cable (conducted) path with attenuators and a dummy load rather than an antenna. Details in Appendix B."));

// ---------- 2. Lab kit ----------
children.push(H1("2. The range kit — what each radio is for"));
children.push(P("Your kit spans receive-only and transmit-capable radios. Matching the right board to the right job is half of running a clean lab."));
children.push(table(
  ["Radio", "TX / RX", "Tuning range", "Role in Basaltwindow"],
  [
    ["RTL-SDR", "RX only", "24 MHz – 1.7 GHz\n≤ 2.4 Msps", "The cheap demod station. Every student can have one. Receives and demodulates QAM that another radio transmits."],
    ["HackRF One", "TX & RX\n(half-duplex)", "1 MHz – 6 GHz\n≤ 20 Msps", "The workhorse. Transmits your QAM signal on the range, and can also receive. Half-duplex: it does one direction at a time."],
    ["AntSDR E200", "TX & RX\n(full-duplex)", "RX 70 MHz – 6 GHz\nTX 47 MHz – 6 GHz\n≤ 20 Msps to host", "The bench-loopback star. Full-duplex over Gigabit Ethernet (speaks the PlutoSDR/IIO protocol), so it can transmit and receive at once — ideal for a self-contained closed loop."],
    ["KrakenSDR", "RX only", "24 MHz – 1.766 GHz\n5 coherent channels", "Five phase-coherent RTL front-ends. For this lab, use ONE channel as a plain RTL-SDR. Its coherent/direction-finding power is a Basaltwindow extension, not core QAM demod."],
  ],
  [1500, 1400, 1800, 4300],
));
children.push(note("Full-duplex vs half-duplex.", "The AntSDR E200 can receive its own transmission simultaneously — a true internal loopback. The HackRF cannot transmit and receive at the same time, so its loopback is done over a cable between two runs or between two HackRFs. This is why we lead the bench work with the AntSDR."));

// ---------- 3. Theory ----------
children.push(H1("3. The ideas you need (from the ground up)"));

children.push(H2("3.1  IQ: a signal as a rotating arrow"));
children.push(P("A radio signal is a sine wave. To carry data we change that wave — its amplitude, its phase, or both. The clean way to describe 'amplitude and phase at once' is to picture the wave as an arrow (a vector) spinning around a center point. The length of the arrow is the amplitude; the angle it points is the phase."));
children.push(RP([
  { t: "Rather than track length-and-angle directly, an SDR records the arrow's shadow on two axes: its horizontal component, called " },
  { t: "I (in-phase)", b: true }, { t: ", and its vertical component, called " },
  { t: "Q (quadrature)", b: true },
  { t: ". Together, (I, Q) is one complex number per sample — this is a complex IQ sample. Everything the radio hands you, and everything GNU Radio moves between blocks, is a stream of these complex samples at some sample rate." },
]));
children.push(P("Why two numbers instead of one? Because a single number (just amplitude) cannot tell you phase, and phase is where most of the information lives in modern modulation. I and Q are 'in quadrature' — 90° apart — which is exactly enough to pin down both amplitude and phase without ambiguity."));

children.push(H2("3.2  The constellation"));
children.push(P("If you plot each symbol's (I, Q) as a dot on a 2-D plane, you get a constellation diagram. It is the single most useful picture in digital radio. A digital modulation scheme is really just an agreement about which dots on this plane are allowed and what bits each dot stands for."));
children.push(RP([
  { t: "The two-panel figure on the cover is the whole lab in one image: on the left, a signal wrecked by noise and a small frequency error is a formless rotating blur; on the right, after the receiver does its job, the same signal collapses into four tight clusters. " },
  { t: "Turning the left picture into the right picture is what a QAM receiver does.", b: true },
]));

children.push(H2("3.3  QAM: putting bits on the dots"));
children.push(P("QAM places the allowed dots on a grid and assigns a group of bits to each. The number of dots sets how many bits ride on every symbol:"));
children.push(bullet("QPSK (4-QAM): 4 dots, one in each quadrant. Each symbol carries 2 bits. Rugged and easy to lock — this is where we start."));
children.push(bullet("16-QAM: a 4×4 grid of 16 dots. Each symbol carries 4 bits — twice the data rate of QPSK in the same bandwidth — but the dots are closer together, so it is far less forgiving of noise, gain error, and phase error."));
children.push(bullet("64-QAM and up: denser grids, more bits per symbol, progressively fussier. The same receiver ideas scale; the tolerances shrink."));
children.push(RP([
  { t: "Symbols are mapped to bits with " },
  { t: "Gray coding", b: true },
  { t: ", where adjacent dots differ by only one bit. That way the most common error — sliding into the neighboring dot — costs a single bit, not several. The number of bits per symbol is log₂(number of dots): 2 for QPSK, 4 for 16-QAM." },
]));

children.push(H2("3.4  From dots to a real signal: symbol rate, bandwidth, pulse shaping"));
children.push(P("The transmitter emits one symbol (one dot) every so often; the rate is the symbol rate, measured in symbols per second (baud). If you switched instantly from dot to dot, the abrupt jumps would splatter energy across a huge bandwidth and stomp on your neighbors. So the transmitter smooths the transitions with a pulse-shaping filter — almost always a root-raised-cosine (RRC) filter."));
children.push(RP([
  { t: "RRC has a knob called the " }, { t: "roll-off (excess bandwidth), β", b: true },
  { t: ", typically 0.2–0.5. It trades occupied bandwidth against how forgiving the timing is. A matched RRC filter in the receiver (same β) squeezes the signal-to-noise ratio to its best and, at the right instant, removes inter-symbol interference. Rule of thumb: occupied bandwidth ≈ symbol rate × (1 + β). This is why a QAM signal looks like a flat-topped 'haystack' on the waterfall, roughly that wide." },
]));

children.push(H2("3.5  Why receiving is hard — and the five jobs of a QAM receiver"));
children.push(P("The transmitter's job is easy; the receiver's job is everything. Between the two antennas the signal picks up problems, and the receiver must undo each one in turn. These five jobs, in order, are exactly the blocks you will wire up in GNU Radio:"));
children.push(RP([{ t: "1.  Level (AGC). ", b: true }, { t: "The received amplitude drifts with distance and fading. Automatic gain control normalizes it so the constellation sits at a predictable radius." }]));
children.push(RP([{ t: "2.  Carrier frequency (coarse) — FLL. ", b: true }, { t: "The receiver's tuner is never exactly on the transmitter's carrier; the offset makes the whole constellation spin. A frequency-locked loop (band-edge FLL) pulls the big offset out first." }]));
children.push(RP([{ t: "3.  Symbol timing — polyphase clock sync. ", b: true }, { t: "The receiver must sample at the exact center of each symbol, and its clock is not aligned to the transmitter's. A polyphase clock-recovery block finds the right instant and outputs one clean sample per symbol." }]));
children.push(RP([{ t: "4.  Channel distortion — adaptive equalizer. ", b: true }, { t: "Reflections and filtering smear symbols into each other. A blind equalizer (CMA) adaptively inverts the channel with no training data, tightening the clusters." }]));
children.push(RP([{ t: "5.  Carrier phase (fine) & decision — Costas loop, then slicer. ", b: true }, { t: "A Costas loop nails the residual phase so the grid stops rotating; the constellation decoder then snaps each point to the nearest dot and reads off its bits." }]));
children.push(note("Phase ambiguity & differential coding.", "Even a locked Costas loop can settle onto the constellation rotated by a multiple of 90°, so 'up' might decode as 'right'. Differential encoding puts the information in the change between symbols rather than their absolute angle, which makes the link immune to that ambiguity. Our flowgraphs transmit differentially and undo it with a differential decoder after the slicer."));

// image again, larger, with caption
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 },
  children: [new ImageRun({ type: "png", data: img, transformation: { width: 600, height: 300 } })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
  children: [new TextRun({ text: "Figure 1. The receiver's whole purpose: turn the noisy, rotating blur (left) into a tight, readable QPSK constellation (right). Produced by the Basaltwindow receiver chain; measured EVM ≈ 13%.", italics: true, size: 18, color: GREY })] }));

// ---------- 4. Software setup ----------
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(H1("4. Software setup"));
children.push(H2("4.1  GNU Radio 3.10"));
children.push(P("On Ubuntu 22.04/24.04 the distribution package is 3.10 and is all you need:"));
children.push(...code(["sudo apt update", "sudo apt install gnuradio gnuradio-dev", "# hardware driver back-ends:", "sudo apt install soapysdr-tools soapysdr-module-rtlsdr soapysdr-module-hackrf", "gnuradio-companion   # launch the GUI"]));
children.push(P("Open a flowgraph, press the ▶ (Generate/Run) button, and GNU Radio writes and runs a Python program from your block diagram. You never have to write that Python by hand — but it is there to read if you want it."));
children.push(H2("4.2  SDRangel"));
children.push(P("Install the SDRangel AppImage (or a distro build). Then enable its REST/Web API under Preferences → API and note the port (default 8091) — the provided script talks to it. Full instructions are in README_sdrangel.md in the bundle."));
children.push(H2("4.3  Per-radio driver notes"));
children.push(bullet("RTL-SDR: works out of the box via SoapySDR (driver=rtlsdr). Blacklist the DVB-T kernel module (dvb_usb_rtl28xxu) if the device is grabbed by the TV driver."));
children.push(bullet("HackRF One: SoapySDR driver=hackrf. Update firmware with hackrf_info first. Keep TX gain low."));
children.push(bullet("AntSDR E200: connect over Ethernet. It presents the PlutoSDR/IIO interface at a URI like ip:192.168.1.10 (confirm your board's address). In GNU Radio use the FMComms2/PlutoSDR source & sink blocks with that URI; in SDRangel select the PlutoSDR device and set the same URI."));
children.push(bullet("KrakenSDR: appears as five RTL-SDR devices. For QAM demod just select one (driver=rtlsdr, specific serial). Coherent capture is a later extension."));

// ---------- 5. Exercise 1 ----------
children.push(H1("5. Exercise 1 — Build the receiver in pure simulation (no hardware)"));
children.push(RP([{ t: "File: ", b: true }, { t: "qam_loopback_sim.grc", font: MONO, size: 20 },
  { t: "   — a complete transmitter, a channel that adds noise and a frequency offset, and the full five-stage receiver, all in software. Start here even if your hardware is ready: it is the fastest way to understand every block." }]));
children.push(H3("Run it"));
children.push(step("Open qam_loopback_sim.grc in GNU Radio Companion and press ▶."));
children.push(step("Two constellation windows open. 'Before sync' shows a noisy, rotating cloud (the channel's damage). 'After sync' shows four clean QPSK clusters once the loops lock — usually within a second."));
children.push(step("Watch the 'After sync' window at start-up: you can see the clusters swing and then freeze as the Costas loop pulls in. That freeze is carrier lock."));
children.push(H3("Investigate (answer these in your lab notebook)"));
children.push(step("Find the Channel Model block. Raise Noise Voltage from 0.06 toward 0.3. At what point do the four clusters merge enough to cause decision errors? Relate this to bit-error rate."));
children.push(step("Set Noise back. Now raise Frequency Offset from 0.015 to 0.05, then 0.1. What happens to lock-up time? At what offset does the receiver fail to lock at all? (You have just found the FLL's pull-in range.)"));
children.push(step("Switch to 16-QAM: open the 'qam' Constellation Rect object and replace its points and map per Section 6. Re-run. The grid now has 16 dots. Is it noticeably more fragile to the same noise? Why?"));
children.push(step("Break timing recovery: in the Polyphase Clock Sync block, set the loop bandwidth very small (e.g. 0.0006) or very large (e.g. 0.2). Describe how each failure looks in the constellation."));
children.push(note("What 'good' looks like.", "A healthy QPSK lock shows four compact, round, stationary clusters centered near (±0.7, ±0.7). Radial smearing = gain/AGC or noise. Rotation = carrier not locked. Blurry/breathing = timing off."));

// ---------- 6. switch to 16-QAM ----------
children.push(H1("6. Switching a flowgraph from QPSK to 16-QAM"));
children.push(P("Every provided flowgraph defaults to QPSK for a clean first result. To move to 16-QAM, edit the single 'qam' Constellation Rect object — nothing else changes, because the decoder, differential decoder and bit-unpacker all read their sizes from that one object."));
children.push(...code([
  "# In the 'qam' Constellation Rect. Object, set:",
  "Constellation Points:",
  "  [-3-3j,-3-1j,-3+3j,-3+1j, -1-3j,-1-1j,-1+3j,-1+1j,",
  "    3-3j, 3-1j, 3+3j, 3+1j,  1-3j, 1-1j, 1+3j, 1+1j]",
  "Symbol Map:  [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]",
  "Rotational Symmetry: 4      Real Sectors: 4     Imag. Sectors: 4",
]));
children.push(P("The points above are the standard Gray-mapped 16-QAM grid (they get normalized to unit average power automatically). Because the receiver reads bits-per-symbol and arity from this object, the constellation decoder now emits 4 bits per symbol and the file output is still correctly packed."));

// ---------- 7. Exercise 2 ----------
children.push(H1("7. Exercise 2 — Bench loopback (transmit, then receive)"));
children.push(P("Now leave simulation but stay off the air. There are two safe ways to close the loop on the bench; do the file path first, then the cabled-RF path if you have two radios."));
children.push(H2("7.1  Software file loopback (no RF at all)"));
children.push(step("Open qam_tx_range.grc. Leave the default 'File Sink' enabled. Press ▶ for a couple of seconds, then stop. It writes a baseband capture, tx_iq_cf32.bin."));
children.push(step("Open qam_rx_demod.grc. Its default 'File Source' reads tx_iq_cf32.bin. Press ▶. You will see the spectrum and a recovered constellation, and it writes the demodulated payload to rx_payload.bin."));
children.push(step("Confirm end-to-end: the bytes you transmitted come back out. This proves your whole chain before any hardware risk."));
children.push(note("Provided captures.", "If you want to run the receiver immediately without generating anything, point the File Source at the bundled iq_samples/qpsk_2Msps_cf32.iq (or qam16_2Msps_cf32.iq). These are real pulse-shaped captures with a deliberate carrier offset so the loops have something to do."));
children.push(H2("7.2  Cabled RF loopback (conducted, with attenuation)"));
children.push(P("This is the safest way to use real RF: no antenna, everything through coax and attenuators."));
children.push(step("Connect the transmitter (HackRF or AntSDR) to the receiver (RTL-SDR or a second HackRF) through a coax cable with at least 30–40 dB of attenuation in line. Never connect a transmitter directly to a receiver with no attenuation."));
children.push(step("In qam_tx_range.grc, disable the File Sink and enable the sink for your transmitter (HackRF Sink, or the FMComms2/AntSDR sink with the right URI). Set a legal/clear frequency and START WITH LOW GAIN."));
children.push(step("In qam_rx_demod.grc, disable the File Source and enable the source for your receiver. Match the frequency and sample rate. Run the transmitter, then the receiver."));
children.push(step("Tune gain: raise RX gain until the spectrum haystack is well above the noise, then back off if the constellation smears (that is clipping). Lock the constellation."));
children.push(note("AntSDR full-duplex shortcut.", "With one AntSDR E200 you can run both flowgraphs at once (TX sink and RX source both pointed at the same board's URI) for a true single-box loopback. The HackRF, being half-duplex, needs two radios or the file path."));

// ---------- 8. Exercise 3 ----------
children.push(H1("8. Exercise 3 — Over the air on the range"));
children.push(P("Same flowgraphs, now with antennas, under range authorization."));
children.push(step("Coordinate a clear, authorized frequency and a low transmit power with range control. Fit the transmitter with the correct antenna (and, if directed, an attenuator/dummy-load setup for close-in work)."));
children.push(step("Bring up the transmitter (qam_tx_range.grc → hardware sink). Confirm on a spectrum display that your haystack is where you expect and no wider than samp_rate × (1 + β)."));
children.push(step("On a separate receive station (RTL-SDR is fine), run qam_rx_demod.grc. Hunt the signal: sweep frequency until the haystack is centered, then let the receiver lock."));
children.push(step("Characterize the link: walk the receive antenna away and watch the constellation loosen with falling SNR. Note the range at which lock is lost. Repeat for 16-QAM and compare — this makes the QPSK-vs-16-QAM robustness trade-off concrete."));
children.push(step("Capture: record a segment of the received signal for the SDRangel exercise and for your report."));

// ---------- 9. Exercise 4 SDRangel ----------
children.push(H1("9. Exercise 4 — SDRangel demod station & handoff"));
children.push(P("GNU Radio taught you how a receiver is built. SDRangel lets you operate one fast, with a first-class constellation view, and hand I/Q back to GNU Radio. Full details are in README_sdrangel.md; the essentials:"));
children.push(H3("Configure it (reproducibly) via the REST API"));
children.push(...code([
  "pip install requests",
  "# RTL-SDR station listening at 433 MHz:",
  "python3 configure_sdrangel_qam.py --device rtlsdr --freq 433.0e6 --rate 2.4e6",
  "# AntSDR E200 at 2.45 GHz, arm an I/Q recording for GNU Radio:",
  "python3 configure_sdrangel_qam.py --device plutosdr --freq 2.45e9 --rate 4.0e6 --record",
]));
children.push(P("The script points device set 0 at your frequency, adds a Channel Analyzer, and starts the radio. It uses a GET-modify-PUT pattern so it survives version differences between SDRangel builds."));
children.push(H3("Use it"));
children.push(step("With the signal on screen, open the Channel Analyzer and drag its channel marker onto the QAM haystack; set its bandwidth to just cover the signal."));
children.push(step("Open the Channel Analyzer scope and select the Constellation display; enable its PLL. Watch the cloud collapse toward dots as it locks — the same physics you wired by hand in GNU Radio."));
children.push(step("Press Record to capture I/Q. Then point the File Source in qam_rx_demod.grc at that capture and demodulate it offline. That round-trip — hunt in SDRangel, decode in GNU Radio — is the workflow you will use on real signals."));
children.push(note("Scope note.", "SDRangel's Channel Analyzer is a superb viewer, not a full symbol-synchronizing data receiver. Expect a good-looking but occasionally rotating cloud; the pristine, bit-perfect version is what your GNU Radio polyphase-clock-sync + Costas chain produces."));

// ---------- 10. Block reference ----------
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(H1("10. Receiver block reference"));
children.push(P("The five-stage receiver, in signal-flow order, as wired in qam_loopback_sim.grc and qam_rx_demod.grc:"));
children.push(table(
  ["Stage / GNU Radio block", "Does what", "Key parameters"],
  [
    ["AGC2", "Normalizes amplitude so the constellation sits at a fixed radius.", "reference 1.0; attack 0.1; max gain 4000"],
    ["FLL Band-Edge", "Coarse carrier-frequency correction (stops the fast spin).", "samps/sym = sps; roll-off = β; loop BW ≈ 0.02"],
    ["Polyphase Clock Sync", "Recovers symbol timing; outputs 1 sample/symbol.", "sps; RRC taps (32 arms); loop BW ≈ 2π/100"],
    ["Linear Equalizer (CMA)", "Blindly inverts channel distortion; tightens clusters.", "15 taps; sps 1; CMA algorithm, step 1e-4"],
    ["Costas Loop", "Fine carrier-phase lock (stops slow rotation).", "order 4 (QPSK); loop BW ≈ 2π/100"],
    ["Constellation Decoder", "Slices each point to the nearest dot → symbol bits.", "reads the shared 'qam' constellation object"],
    ["Differential Decoder + Repack Bits", "Resolves 90° phase ambiguity; packs symbols to bytes.", "modulus = arity; k = bits/symbol → 8"],
  ],
  [2600, 3200, 2900],
));

// ---------- 11. Check questions ----------
children.push(H1("11. Check-your-understanding questions"));
[
  "Why does a QAM receiver need two numbers (I and Q) per sample instead of one? What would you lose with only amplitude?",
  "A signal occupies about 2.7 MHz and uses β = 0.35 roll-off. Estimate its symbol rate. If it is 16-QAM, what is the approximate bit rate?",
  "Your constellation is four clean clusters but the whole pattern rotates slowly. Which recovery stage is failing, and which block fixes it?",
  "Your constellation clusters are smeared radially (in/out) rather than rotating. Name two likely causes.",
  "Why is 16-QAM more susceptible to noise than QPSK at the same transmit power? Use the idea of distance between dots.",
  "What problem does differential encoding solve, and at what small cost?",
  "On the range you can see the haystack clearly but cannot lock. List three things to check, in order.",
].forEach((q, i) => children.push(new Paragraph({ numbering: { reference: "qs", level: 0 },
  spacing: { after: 90, line: 264 }, children: [new TextRun({ text: q, size: 22 })] })));

// ---------- 12. Troubleshooting ----------
children.push(H1("12. Troubleshooting"));
children.push(table(
  ["Symptom", "Likely cause", "Fix"],
  [
    ["Constellation is a spinning ring", "Carrier offset beyond the loop's pull-in", "Nudge center frequency closer; widen FLL loop BW; check FLL roll-off matches β"],
    ["Clusters present but rotating slowly", "Costas not fully locked", "Increase Costas loop BW slightly; verify order matches modulation (4 for QPSK)"],
    ["Points smeared radially / outer points worst", "Gain too high (clipping) or AGC misset", "Lower RX gain until clusters tighten; check AGC reference"],
    ["Blurry, 'breathing' clusters", "Symbol timing not recovered", "Check sps; set clock-sync loop BW to ~2π/100; confirm RRC taps use the right sps and β"],
    ["Locks in sim, fails on hardware", "Sample-rate or frequency mismatch TX vs RX", "Make samp_rate and freq identical on both flowgraphs"],
    ["No signal at all on the range", "Wrong band, antenna, or TX gain still at zero", "Verify TX is radiating (spectrum), antenna/feedline, and raise TX gain in small steps"],
    ["SDRangel API script errors (connection refused)", "REST server off or wrong port", "Enable Preferences → API; confirm port 8091"],
  ],
  [2500, 2900, 3300],
));

// ---------- Appendix A files ----------
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(H1("Appendix A — The Basaltwindow bundle"));
children.push(table(
  ["File", "What it is"],
  [
    ["flowgraphs/qam_loopback_sim.grc", "Exercise 1. Full TX+channel+RX in software. No hardware."],
    ["flowgraphs/qam_tx_range.grc", "Exercises 2–3. QAM transmitter: file sink (loopback) or HackRF/AntSDR sink (RF)."],
    ["flowgraphs/qam_rx_demod.grc", "Exercises 2–4. QAM receiver: file source or RTL/HackRF/Pluto source; recovers bits."],
    ["sdrangel/configure_sdrangel_qam.py", "Exercise 4. Configures SDRangel over REST for QAM demod + I/Q capture."],
    ["sdrangel/README_sdrangel.md", "SDRangel setup, GUI steps, curl equivalents, preset guidance."],
    ["iq_samples/*.iq", "Signal library: QPSK/16-QAM, three LTE downlinks, DVB-S video, Wi-Fi. See Appendix C and iq_samples/SIGNAL_MANIFEST.md."],
    ["iq_samples/dvbs_video_reference.ts", "Ground-truth MPEG transport stream carried by the DVB-S capture."],
    ["parse_ts.py", "Parses a transport stream (reference or student-recovered) into its program map."],
    ["verify_demod.py / verify_signals.py", "Headless checks: receiver EVM, LTE cell-ID decode, TS parse, reference card."],
    ["signal_reference_card.png", "PSD + spectrogram of every signal — a signal-recognition sheet."],
  ],
  [3400, 5300],
));
children.push(P("File format note: the .iq and .bin sample files are GNU Radio's native complex format — interleaved 32-bit floats (I, Q, I, Q, …). In a File Source set the type to 'complex'.", { italics: true, color: GREY, size: 20 }));

// ---------- Appendix B safety ----------
children.push(H1("Appendix B — Transmitting safely and legally"));
children.push(P("You are responsible for every watt you radiate. Follow these rules throughout Exercises 2–3:"));
children.push(bullet("Transmit only on frequencies and at power levels your range is authorized to use, and only with range coordination. Amateur, ISM, or licensed test bands each carry their own rules — know which one you are in."));
children.push(bullet("Prefer conducted (cabled) tests with 30–40 dB of in-line attenuation and a dummy load over radiating from an antenna, especially for close-in bench work."));
children.push(bullet("Always start with the lowest transmit gain that works and raise it in small steps. More power is almost never the fix for a receive problem — synchronization is."));
children.push(bullet("Never connect a transmitter directly to a receiver input without attenuation; you can destroy the receiver front end."));
children.push(bullet("Keep transmissions short during setup, and stop transmitting the moment you are not actively using the link."));
// ---------- Appendix C signal library ----------
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(H1("Appendix C — Signal library & real-world decode"));
children.push(P("Beyond the QPSK/16-QAM training captures, the bundle ships a small library of realistic signals so you can practice recognition and take the demodulation skills one step further — into actual physical-layer decode. Open any of these with a File Source (type: complex) at the sample rate in its filename, and compare what you see against signal_reference_card.png."));
children.push(table(
  ["Capture", "Standard", "What you can pull out of it"],
  [
    ["lte_fdd_5MHz_qpsk_7p68Msps", "LTE FDD 5 MHz DL", "Find the PSS, get 5 ms timing, decode the Physical Cell ID = 126."],
    ["lte_fdd_10MHz_64qam_15p36Msps", "LTE FDD 10 MHz DL", "Physical Cell ID = 166. Wider channel, denser 64-QAM resource elements."],
    ["lte_fdd_20MHz_16qam_30p72Msps", "LTE FDD 20 MHz DL", "Physical Cell ID = 302. Full 20 MHz carrier."],
    ["dvbs_video_qpsk_2Msym_4Msps", "DVB-S-style video", "Demod QPSK, byte-sync on 0x47, parse the MPEG-TS: Program 1, H.264 video PID 0x0100, AAC audio PID 0x0101."],
    ["wifi_80211g_20MHz_20Msps", "802.11g Wi-Fi", "Detect the L-STF preamble by its 16-sample autocorrelation; see the bursty on/off structure."],
  ],
  [3050, 1900, 4250],
));
children.push(H2("C.1  The two decode wins — and why they build real-world confidence"));
children.push(RP([
  { t: "Recovering a constellation is the hard, universal part of receiving any digital signal. These two captures let you go one step past it and read something a real network actually broadcasts:" },
]));
children.push(RP([
  { t: "LTE Physical Cell ID. ", b: true },
  { t: "The LTE captures carry the real primary and secondary synchronization signals (PSS, a Zadoff-Chu sequence; SSS, a pair of m-sequences) exactly as 3GPP defines them. Correlate for the PSS to get N_ID_2 and frame timing, decode the SSS to get N_ID_1, and combine them: PCI = 3·N_ID_1 + N_ID_2. That is precisely the 'cell search' every real handset performs at power-on, and it yields the same number a professional scanner would report." },
]));
children.push(RP([
  { t: "DVB transport stream. ", b: true },
  { t: "The video capture carries a valid MPEG-TS: 188-byte packets with a real Program Association Table and Program Map Table, correct PIDs, continuity counters, and valid CRCs. Demodulate the QPSK to bits, byte-align on the 0x47 sync, and run parse_ts.py — it prints the program's video and audio streams and confirms the CRCs. You have decoded the service information out of a live-looking video downlink." },
]));
children.push(RP([
  { t: "So yes: you will hold a real Physical Cell ID and a real program map that you pulled out of raw I/Q — proof that the exact chain you built in this lab is what real receivers use. ", },
  { t: "Be clear-eyed about the boundary, though.", b: true },
  { t: " These captures deliberately omit the layers a full protocol receiver adds on top of demodulation: forward error correction, scrambling/energy dispersal, interleaving, and the higher-layer parsing that turns a transport stream into actual video frames or a cell's full system information. On a real signal those layers are extra, well-defined steps — handled by toolchains like srsRAN (LTE) or a DVB decoder — not a different skill. What you practice here is the physical layer that everything else stands on." },
]));
children.push(H2("C.2  Suggested exercises"));
children.push(step("Identify each capture from its spectrum alone using the reference card: single-carrier RRC shoulders (DVB) vs flat OFDM haystack with a DC null (LTE) vs bursty OFDM (Wi-Fi). Estimate each occupied bandwidth."));
children.push(step("Run the LTE cell search: correlate against the three PSS roots to find N_ID_2, decode the SSS for N_ID_1, and report the PCI. Check it against the value in the table above."));
children.push(step("Decode the DVB video: demodulate to bits, find the 188-byte 0x47 sync, and run parse_ts.py on your recovered bytes. Compare to dvbs_video_reference.ts (the ground truth)."));
children.push(step("Detect Wi-Fi bursts: implement the L-STF 16-sample autocorrelation and mark where each packet begins."));

children.push(new Paragraph({ spacing: { before: 300 }, alignment: AlignmentType.CENTER,
  children: [new TextRun({ text: "— End of Operation Basaltwindow Student Lab Guide —", italics: true, color: GREY, size: 20 })] }));

// ---------- numbering config ----------
const numbering = {
  config: [
    { reference: "steps", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.START,
        style: { paragraph: { indent: { left: 460, hanging: 300 } } } }] },
    { reference: "bl", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.START,
        style: { paragraph: { indent: { left: 460, hanging: 260 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.START,
        style: { paragraph: { indent: { left: 900, hanging: 260 } } } }] },
    { reference: "qs", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "Q%1.", alignment: AlignmentType.START,
        style: { paragraph: { indent: { left: 520, hanging: 360 } } } }] },
  ],
};

const doc = new Document({
  creator: "Operation Basaltwindow",
  title: "Operation Basaltwindow — Student Lab Guide",
  description: "Demodulating IQ & QAM with GNU Radio and SDRangel",
  features: { updateFields: true },
  numbering,
  styles: {
    default: { document: { run: { font: "Calibri", size: 22 } } },
  },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 } ,
      margin: { top: 1080, bottom: 1080, left: 1200, right: 1200 } } },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("/home/claude/basaltwindow/Basaltwindow_Lab_Guide.docx", buf);
  console.log("wrote Basaltwindow_Lab_Guide.docx", buf.length, "bytes");
});
