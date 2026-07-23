---
title: "QAM in an Afternoon — the Basaltwindow Fast Track"
subtitle: "Turn radio noise into bits in 2–4 hours. No hardware. No scary math."
---

# QAM in an Afternoon

### The Basaltwindow Fast Track — a gentle, hands-on intro to demodulating QAM

**The promise:** in a single afternoon, with **no radio hardware** and **no math up
front**, you will turn a blur of radio noise into clean data — and understand QAM
well enough that it stops being intimidating.

**The whole secret, in one sentence:** *QAM is just dots on a plane, and a receiver's
only job is to un-blur those dots.* Everything below is that idea, unpacked slowly.

---

## How to use this (pick your time budget)

| You have… | Do these parts | You'll be able to… |
|---|---|---|
| **2 hours** | Parts 1–2 + Segment 7 | See, explain, and run a QAM demodulator in simulation |
| **3 hours** | Parts 1–3 | …plus demodulate a captured signal yourself and read out bits |
| **4 hours** | Parts 1–4 | …plus decode something *real* (a live-looking DVB service, or an LTE cell ID) |

Everything runs in the **loopback simulation** — no SDR, no antenna, nothing to
break. You only need GNU Radio 3.10 and this repo. (You can even do Parts 1–2 by just
reading and looking at the pictures.)

> **Facilitator note.** This is designed to be led live or done solo. Keep the
> simulation window open the entire time — it is the whole classroom.

---

## Part 1 — SEE it *(no math)* · ~30 min

### Segment 1 · A constellation is just dots (10 min)

Look at the right-hand picture in `constellation_before_after.png`: four tidy clusters
of dots. That grid of dots **is** the signal. A digital radio agrees, up front, on a
handful of allowed dots on a flat plane; to send data it lights up one dot at a time.

That's it. No waves to picture yet, no equations. **A modulation scheme is a menu of
dots.** QPSK has 4 dots. 16-QAM has 16. That's the only difference.

> **The point:** if you can read a scatter plot, you can read QAM.

### Segment 2 · Two numbers make a dot: "IQ" (10 min)

Every dot has a left/right position and an up/down position — two numbers. Radios call
them **I** (in-phase, the horizontal one) and **Q** (quadrature, the vertical one). One
IQ pair = one dot = one instant of the signal. When people say "IQ samples," they mean
"a stream of dots." That's the entire mystery of the scary-sounding phrase *complex
baseband*: **it's just (x, y) coordinates for dots.**

> **The point:** IQ isn't advanced math. It's a dot's address.

### Segment 3 · Watch the blur become dots (10 min)

Open the simulation and press ▶:

```
gnuradio-companion flowgraphs/qam_loopback_sim.grc
```

Two windows pop up. **"Before sync"** is a fuzzy, rotating cloud — the signal as it
arrives, roughed up by noise and small errors. **"After sync"** snaps into four crisp
dots within a second. **You just watched a QAM receiver do its whole job:** take a blur,
give back dots.

> **The point:** the rest of this course is simply *how* that blur becomes dots.

---

## Part 2 — UNDERSTAND it · ~40 min

### Segment 4 · Which dot means which bits (15 min)

QPSK's four dots sit in the four corners. Assign two bits to each — `00`, `01`, `11`,
`10` — and now every dot you send carries 2 bits. Send a dot, the receiver reads the
nearest corner, out come 2 bits. Do it fast and you have a data link.

- **More dots = more bits per dot.** 16-QAM (a 4×4 grid) carries 4 bits each — double
  the data.
- **More dots = less breathing room.** Pack them tighter and a little noise pushes a
  dot into its neighbor. That's the whole trade-off, and you can *see* it: in the sim,
  switch the constellation from QPSK to 16-QAM (Lab Guide §6) and watch the grid get
  more crowded.

> **The point:** "64-QAM," "256-QAM" — same idea, just denser grids. Nothing new to fear.

### Segment 5 · Why it arrives as a blur (10 min)

Between two radios the dots get pushed around in a few specific, fixable ways:

- **Loudness drifts** → the whole grid grows/shrinks.
- **The two radios' tuners don't match exactly** → the grid slowly **spins**.
- **The receiver samples at slightly the wrong instant** → dots **smear**.
- **Echoes/filtering** → dots blur together.

Every kind of blur has **one** cause and **one** fix. That's why it's learnable.

### Segment 6 · Un-blurring: five little fixes (15 min)

A QAM receiver is just five small correctors in a row, each undoing one blur:

| The fix | Undoes… | Nickname |
|---|---|---|
| **AGC** | loudness drift | the volume knob |
| **FLL** | fast spin | coarse de-spinner |
| **Clock sync** | smear | "sample at the right instant" |
| **Equalizer** | echoes | de-smudge |
| **Costas loop** | slow spin | fine de-spinner |

Then a **slicer** snaps each cleaned-up dot to the nearest allowed dot and reads its
bits. That's the entire receiver. Point at each block in the sim's flowgraph and name
the blur it fixes.

> ✅ **2-hour checkpoint.** You can now explain what QAM is, why signals arrive blurry,
> and what each receiver stage does — and you've watched it work. That's the core.

---

## Part 3 — DO it · ~45 min

### Segment 7 · Break it, then fix it (20 min)

Learning sticks when a lock *breaks*. In the sim's Channel Model block:

- Turn **Noise Voltage** up until the four dots merge — that's the noise limit.
- Turn **Frequency Offset** up until the receiver can't stop the spin — that's the
  de-spinner's pull-in range.

Put them back and it locks again. Now you own the failure signatures: **spinning =
carrier**, **smearing = timing**, **fat cloud = noise/gain**.

### Segment 8 · Demodulate a capture yourself (25 min)

Open the receiver flowgraph and feed it a real recording:

```
gnuradio-companion flowgraphs/qam_rx_demod.grc     # File Source → iq_samples/qpsk_2Msps_cf32.iq
```

Watch it lock and write bits to a file. You just demodulated a signal you didn't
create — exactly what a real receiver does. Confirm the health of your lock:

```
python3 verify_demod.py      # reports EVM ≈ 13%, ~100% of dots in tight clusters
```

> ✅ **3-hour checkpoint.** You've recovered bits from a capture, by hand.

---

## Part 4 — THE PAYOFF · ~35 min

### Segment 9 · Decode something real (25 min)

Now the fun part — pull real information out of a realistic signal.

**Option A — a digital-TV service (with a surprise):**

```
python3 parse_ts.py iq_samples/dvbs_rickroll_reference.ts
```

You'll see a proper broadcast service name and program info — and the data stream will
cheerfully **rickroll you**. You didn't just get dots; you decoded *service
information*, the way a set-top box does. (It's all original text — the joke is that
your own receiver delivered it.)

**Option B — an LTE cell's ID:**

```
python3 verify_signals.py     # among other things, recovers Physical Cell IDs 126 / 166 / 302
```

That Physical Cell ID is the exact number a phone computes when it finds a tower. You
computed it from raw dots.

### Segment 10 · What you just did, and where to go next (10 min)

In one afternoon you: understood QAM as dots, watched a receiver un-blur them, broke
and fixed a lock, demodulated a capture, and decoded real service data. **That is the
physical layer of essentially every modern digital radio** — LTE, Wi-Fi, digital TV,
satellite. It doesn't get conceptually harder; it gets denser and adds error-correction
layers on top (that's the boundary — see the README's "honest decode boundary").

**Where next:**

- **Full program:** the 62-hour Program of Instruction (`PROGRAM_OF_INSTRUCTION.md`)
  adds hardware, bench loopback, over-the-air range work, and OFDM (LTE/Wi-Fi).
- **Go deeper on one thing:** pick OFDM, or error-correction/FEC, or direction finding.

> ✅ **4-hour checkpoint.** QAM is no longer scary — it's dots, and you can un-blur them.

---

## One-page cheat sheet

- **QAM = dots on a plane.** Which dot you light up = which bits you send.
- **IQ = a dot's (x, y).** "IQ samples" = a stream of dots. That's all "complex
  baseband" means.
- **Bits per dot = log₂(number of dots):** QPSK 2, 16-QAM 4, 64-QAM 6. Denser = faster
  but touchier.
- **A receiver un-blurs dots in 5 steps:** AGC (loudness) → FLL (fast spin) → clock
  sync (timing) → equalizer (echoes) → Costas (slow spin) → slice to bits.
- **Read a broken constellation:** spinning = carrier, smearing = timing, fat cloud =
  noise/gain.
- **You don't need the math to do this.** The math explains *why* the five fixes work;
  you can drive them first and learn the theory later.

*Fear is just un-familiarity. You are now familiar. Go get the spectrum.*
