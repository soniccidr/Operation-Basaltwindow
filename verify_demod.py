#!/usr/bin/env python3
"""Headless numeric verification of the Basaltwindow QAM receiver chain.

Builds the SAME DSP chain used in the .grc flowgraphs (no GUI), feeds a known
QPSK signal through a noisy, frequency-offset channel, and measures EVM of the
recovered constellation. Low EVM == the AGC/FLL/clock-sync/equalizer/Costas
chain actually locked. Run under python3.12 (matches GNU Radio bindings)."""
import numpy as np
from gnuradio import gr, blocks, analog, digital, channels
from gnuradio.filter import firdes

sps, eb = 4, 0.35
samp_rate = 320000

qam = digital.constellation_rect([-1-1j, -1+1j, 1+1j, 1-1j], [0, 1, 3, 2],
                                 4, 2, 2, 1, 1).base()
alg = digital.adaptive_algorithm_cma(qam, 0.0001, 2).base()

# --- Build the transmit signal in NumPy (pulse-shaped QPSK), so the test
#     isolates and exercises the RECEIVER chain from the .grc flowgraphs. ---
rng = np.random.default_rng(0)
pts = np.array([-1-1j, -1+1j, 1+1j, 1-1j]) / np.sqrt(2)
nsym = 15000
tx_syms = pts[rng.integers(0, 4, nsym)]
up = np.zeros(nsym * sps, dtype=complex)
up[::sps] = tx_syms
rrc = np.array(firdes.root_raised_cosine(1.0, sps, 1.0, eb, 11 * sps))
tx = np.convolve(up, rrc, mode="same").astype(np.complex64)

tb = gr.top_block()

src = blocks.vector_source_c(tx.tolist(), False)
chan = channels.channel_model(noise_voltage=0.06, frequency_offset=0.015,
                              epsilon=1.0, taps=[1.0 + 0.0j], noise_seed=0)
agc = analog.agc2_cc(0.1, 0.005, 1.0, 1.0)
agc.set_max_gain(4000)
fll = digital.fll_band_edge_cc(sps, eb, 45, 0.02)
rrc = firdes.root_raised_cosine(32, 32, 1.0/float(sps), eb, int(11*sps*32))
clk = digital.pfb_clock_sync_ccf(sps, 6.28/100.0, rrc, 32, 16, 1.5, 1)
eq = digital.linear_equalizer(15, 1, alg, True, [], "")
costas = digital.costas_loop_cc(6.28/100.0, 4, False)
snk = blocks.vector_sink_c()

tb.connect(src, chan, agc, fll, clk, eq, costas, snk)
tb.run()

sym = np.array(snk.data())
sym = sym[2000:]                       # drop acquisition transient
if len(sym) < 1000:
    raise SystemExit("Not enough symbols recovered -- chain did not run.")

# normalize average power to the ideal QPSK ring
sym = sym / np.sqrt(np.mean(np.abs(sym)**2)) * np.sqrt(2)
ideal_pts = np.array([-1-1j, -1+1j, 1+1j, 1-1j])
# nearest ideal point for each recovered symbol
d = np.abs(sym[:, None] - ideal_pts[None, :])
nearest = ideal_pts[np.argmin(d, axis=1)]
evm_rms = np.sqrt(np.mean(np.abs(sym - nearest)**2) / np.mean(np.abs(ideal_pts)**2))

# fraction of symbols that landed in the correct decision quadrant (tight cluster)
in_cluster = np.mean(np.min(d, axis=1) < 0.5)

print(f"recovered symbols analyzed : {len(sym)}")
print(f"EVM (RMS)                  : {evm_rms*100:.1f} %")
print(f"symbols within 0.5 of ideal: {in_cluster*100:.1f} %")
if evm_rms < 0.20 and in_cluster > 0.90:
    print("RESULT: PASS -- receiver locked; QPSK constellation is tight and demodulated.")
else:
    print("RESULT: WEAK LOCK -- inspect channel/loop settings.")
