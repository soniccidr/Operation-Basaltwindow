#!/usr/bin/env python3
"""Make lab assets: sample I/Q capture files + a before/after constellation figure."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gnuradio import gr, blocks, analog, digital, channels
from gnuradio.filter import firdes

OUT = "/home/claude/basaltwindow"
sps, eb = 4, 0.35
rng = np.random.default_rng(7)


def qam_points(order):
    m = int(np.sqrt(order))
    levels = np.arange(-(m - 1), m, 2)
    pts = np.array([complex(i, q) for q in levels for i in levels])
    return pts / np.sqrt(np.mean(np.abs(pts) ** 2))   # unit average power


def make_iq(order, nsym, fname):
    pts = qam_points(order)
    syms = pts[rng.integers(0, order, nsym)]
    up = np.zeros(nsym * sps, dtype=complex)
    up[::sps] = syms
    rrc = np.array(firdes.root_raised_cosine(1.0, sps, 1.0, eb, 11 * sps))
    x = np.convolve(up, rrc, mode="same")
    # add a mild carrier offset + noise so the RX chain has real work to do
    n = np.arange(len(x))
    x = x * np.exp(2j * np.pi * 0.008 * n)
    x += (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x))) * 0.05
    x = (x / np.max(np.abs(x)) * 0.7).astype(np.complex64)
    x.tofile(f"{OUT}/iq_samples/{fname}")
    print(f"wrote iq_samples/{fname}  ({order}-QAM, {nsym} symbols, {x.nbytes} bytes)")


def constellation_figure():
    """Run the receiver chain; capture noisy input vs recovered output; plot."""
    qam = digital.constellation_rect([-1-1j, -1+1j, 1+1j, 1-1j], [0, 1, 3, 2],
                                     4, 2, 2, 1, 1).base()
    alg = digital.adaptive_algorithm_cma(qam, 0.0001, 2).base()
    pts = np.array([-1-1j, -1+1j, 1+1j, 1-1j]) / np.sqrt(2)
    nsym = 12000
    syms = pts[rng.integers(0, 4, nsym)]
    up = np.zeros(nsym * sps, dtype=complex); up[::sps] = syms
    rrc = np.array(firdes.root_raised_cosine(1.0, sps, 1.0, eb, 11 * sps))
    tx = np.convolve(up, rrc, mode="same").astype(np.complex64)

    tb = gr.top_block()
    src = blocks.vector_source_c(tx.tolist(), False)
    chan = channels.channel_model(0.06, 0.015, 1.0, [1.0 + 0j], 0)
    agc = analog.agc2_cc(0.1, 0.005, 1.0, 1.0); agc.set_max_gain(4000)
    fll = digital.fll_band_edge_cc(sps, eb, 45, 0.02)
    clk = digital.pfb_clock_sync_ccf(sps, 6.28/100.0,
            firdes.root_raised_cosine(32, 32, 1.0/sps, eb, int(11*sps*32)), 32, 16, 1.5, 1)
    eq = digital.linear_equalizer(15, 1, alg, True, [], "")
    costas = digital.costas_loop_cc(6.28/100.0, 4, False)
    snk_in, snk_out = blocks.vector_sink_c(), blocks.vector_sink_c()
    tb.connect(src, chan, agc); tb.connect(agc, snk_in)
    tb.connect(agc, fll, clk, eq, costas, snk_out)
    tb.run()

    din = np.array(snk_in.data());  din = din[2000:12000]
    dout = np.array(snk_out.data()); dout = dout[2000:]
    dout = dout / np.sqrt(np.mean(np.abs(dout)**2)) * 1.0

    ACCENT, MUTED = "#2563eb", "#94a3b8"
    fig, ax = plt.subplots(1, 2, figsize=(10, 5), facecolor="white")
    for a in ax:
        a.set_aspect("equal"); a.grid(True, color="#e5e7eb", lw=0.6)
        a.axhline(0, color="#cbd5e1", lw=0.8); a.axvline(0, color="#cbd5e1", lw=0.8)
        a.set_xlabel("In-phase (I)"); a.set_ylabel("Quadrature (Q)")
    ax[0].scatter(din.real, din.imag, s=2, c=MUTED, alpha=0.35, edgecolors="none")
    ax[0].set_title("Before sync\n(noise + carrier offset: a rotating blur)", fontsize=11)
    ax[0].set_xlim(-3, 3); ax[0].set_ylim(-3, 3)
    ax[1].scatter(dout.real, dout.imag, s=3, c=ACCENT, alpha=0.5, edgecolors="none")
    ax[1].set_title("After sync\n(recovered QPSK: four tight clusters)", fontsize=11)
    ax[1].set_xlim(-2, 2); ax[1].set_ylim(-2, 2)
    fig.suptitle("QAM receiver: what each recovery stage buys you", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{OUT}/constellation_before_after.png", dpi=150, bbox_inches="tight")
    print("wrote constellation_before_after.png")


if __name__ == "__main__":
    make_iq(4, 200000, "qpsk_2Msps_cf32.iq")
    make_iq(16, 200000, "qam16_2Msps_cf32.iq")
    constellation_figure()
