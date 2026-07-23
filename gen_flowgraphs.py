#!/usr/bin/env python3
"""Generate the three Operation Basaltwindow GNU Radio 3.10 flowgraphs (.grc).

Authoring GRC YAML by hand is error-prone; building the dicts and dumping keeps
indentation/structure correct. Validated afterward with grcc.
"""
import yaml, os

OUT = "/home/claude/basaltwindow/flowgraphs"
os.makedirs(OUT, exist_ok=True)

GRC_VERSION = "3.10.9.2"


def st(x, y, state="enabled", rot=0):
    return {"bus_sink": False, "bus_source": False, "bus_structure": None,
            "coordinate": [x, y], "rotation": rot, "state": state}


def blk(name, bid, params, x, y, state="enabled", rot=0):
    return {"name": name, "id": bid, "parameters": params, "states": st(x, y, state, rot)}


def options_block(fid, title, gen="qt_gui"):
    # The options block is special: stored with ONLY parameters + states.
    return {"parameters": {
        "author": "Operation Basaltwindow",
        "catch_exceptions": "True",
        "category": "[GRC Hier Blocks]",
        "cmake_opt": "",
        "comment": "",
        "copyright": "",
        "description": title,
        "gen_cmake": "On",
        "gen_linking": "dynamic",
        "generate_options": gen,
        "hier_block_src_path": ".:",
        "id": fid,
        "max_nouts": "0",
        "output_language": "python",
        "placement": "(0,0)",
        "qt_qss_theme": "",
        "realtime_scheduling": "",
        "run": "True",
        "run_command": "{python} -u {filename}",
        "run_options": "prompt",
        "sizing_mode": "fixed",
        "thread_safe_setters": "",
        "title": title,
        "window_size": "(1280, 1024)",
    }, "states": st(8, 8)}


def var(name, value, x, y, comment=""):
    return blk(name, "variable", {"comment": comment, "value": value}, x, y)


def constellation_var(x, y):
    # Default = QPSK (Gray-coded). To switch to 16-QAM, see the guide: set
    # const_points to the 16 points and sym_map accordingly, rot_sym 4, sections 4/4.
    return blk("qam", "variable_constellation_rect", {
        "comment": "QPSK by default. 16-QAM: see lab guide sec. 6.",
        "const_points": "[-1-1j, -1+1j, 1+1j, 1-1j]",
        "sym_map": "[0, 1, 3, 2]",
        "rot_sym": "4",
        "real_sect": "2",
        "imag_sect": "2",
        "w_real_sect": "1",
        "w_imag_sect": "1",
        "precision": "8",
        "soft_dec_lut": "None",
    }, x, y)


def alg_var(x, y):
    return blk("eq_alg", "variable_adaptive_algorithm", {
        "comment": "Blind equalizer: CMA (no training needed).",
        "type": "cma", "cons": "qam", "step_size": "0.0001", "modulus": "2",
        "ffactor": "0.99", "delta": "10.0",
    }, x, y)


def write_grc(fid, title, blocks, connections, gen="qt_gui"):
    doc = {
        "options": options_block(fid, title, gen),
        "blocks": blocks,
        "connections": [list(c) for c in connections],
        "metadata": {"file_format": 1},
    }
    path = os.path.join(OUT, fid + ".grc")
    with open(path, "w") as f:
        yaml.safe_dump(doc, f, sort_keys=False, default_flow_style=False)
    print("wrote", path)


# common RRC taps expression for the polyphase clock sync (32 filterbank arms)
RRC_TAPS = "firdes.root_raised_cosine(32, 32, 1.0/float(sps), eb, int(11*sps*32))"


def rx_chain(x0, y, const_label, extra_pre_const=True):
    """Return (blocks, connections_from_input, last_output_ref) for the shared
    QAM receiver chain. Input is the complex sample stream at `agc_in`.
    """
    b = []
    b.append(blk("agc", "analog_agc2_xx", {"type": "complex", "attack_rate": "0.1",
                 "decay_rate": "0.005", "reference": "1.0", "gain": "1.0",
                 "max_gain": "4000"}, x0, y))
    b.append(blk("fll", "digital_fll_band_edge_cc", {"type": "cc", "samps_per_sym": "sps",
                 "rolloff": "eb", "filter_size": "45", "w": "0.02"}, x0 + 200, y))
    b.append(blk("clock_sync", "digital_pfb_clock_sync_xxx", {"type": "ccf", "sps": "sps",
                 "loop_bw": "6.28/100.0", "taps": RRC_TAPS, "filter_size": "32",
                 "init_phase": "16", "max_dev": "1.5", "osps": "1"}, x0 + 400, y))
    b.append(blk("eq", "digital_linear_equalizer", {"num_taps": "15", "sps": "1",
                 "alg": "eq_alg", "adapt_after_training": "True",
                 "training_sequence": "[]", "training_start_tag": '""'}, x0 + 600, y))
    b.append(blk("costas", "digital_costas_loop_cc", {"w": "6.28/100.0", "order": "4",
                 "use_snr": "False"}, x0 + 800, y))
    conns = [
        ("agc", "0", "fll", "0"),
        ("fll", "0", "clock_sync", "0"),
        ("clock_sync", "0", "eq", "0"),
        ("eq", "0", "costas", "0"),
    ]
    return b, conns


# =====================================================================
# Flowgraph A: qam_loopback_sim  (no hardware -- the teaching centerpiece)
# =====================================================================
def build_sim():
    B, C = [], []
    B += [var("samp_rate", "320000", 200, 8, "sample rate = symbol_rate * sps"),
          var("sps", "4", 320, 8, "samples per symbol"),
          var("eb", "0.35", 400, 8, "RRC excess bandwidth (roll-off)")]
    B.append(constellation_var(480, 8))
    B.append(alg_var(650, 8))

    B.append(blk("src", "blocks_vector_source_x", {"type": "byte",
                 "vector": "list(range(256))", "repeat": "True", "tags": "[]", "vlen": "1"}, 40, 200))
    B.append(blk("mod", "digital_constellation_modulator", {"constellation": "qam",
                 "differential": "True", "samples_per_symbol": "sps", "excess_bw": "eb",
                 "verbose": "False", "log": "False", "truncate": "False"}, 240, 190))
    B.append(blk("throttle", "blocks_throttle", {"type": "complex",
                 "samples_per_second": "samp_rate", "vlen": "1", "ignoretag": "True"}, 470, 200))
    B.append(blk("chan", "channels_channel_model", {"noise_voltage": "0.06",
                 "freq_offset": "0.015", "epsilon": "1.0", "taps": "[1.0 + 0.0j]",
                 "seed": "0", "block_tags": "False"}, 660, 190))
    # messy-input view
    B.append(blk("const_before", "qtgui_const_sink_x", {"type": "complex",
                 "name": '"1 - Before sync (noisy, rotating)"', "autoscale": "True",
                 "nconnections": "1", "grid": "True"}, 900, 60))

    rxb, rxc = rx_chain(240, 360, "RX")
    B += rxb
    C.append(("chan", "0", "agc", "0"))
    C.append(("chan", "0", "const_before", "0"))
    C += rxc

    B.append(blk("const_after", "qtgui_const_sink_x", {"type": "complex",
                 "name": '"2 - After sync (locked QAM constellation)"', "autoscale": "False",
                 "nconnections": "1", "grid": "True", "ymin": "-2", "ymax": "2",
                 "xmin": "-2", "xmax": "2"}, 1150, 300))
    B.append(blk("decoder", "digital_constellation_decoder_cb", {"constellation": "qam"}, 1150, 440))
    B.append(blk("diff", "digital_diff_decoder_bb", {"modulus": "qam.arity()"}, 1350, 450))
    B.append(blk("sink", "blocks_file_sink", {"type": "byte", "file": '"rx_symbols.bin"',
                 "vlen": "1", "unbuffered": "False", "append": "False"}, 1550, 450))

    C += [
        ("src", "0", "mod", "0"),
        ("mod", "0", "throttle", "0"),
        ("throttle", "0", "chan", "0"),
        ("costas", "0", "const_after", "0"),
        ("costas", "0", "decoder", "0"),
        ("decoder", "0", "diff", "0"),
        ("diff", "0", "sink", "0"),
    ]
    write_grc("qam_loopback_sim", "Basaltwindow - QAM Loopback Simulation (no hardware)", B, C)


# =====================================================================
# Flowgraph B: qam_tx_range  (transmit / bench-loopback source)
# =====================================================================
def build_tx():
    B, C = [], []
    B += [var("samp_rate", "2000000", 200, 8, "TX sample rate (Hz)"),
          var("sps", "4", 320, 8),
          var("eb", "0.35", 400, 8),
          var("freq", "915e6", 480, 8, "TX center frequency (Hz) - pick a clear range channel"),
          var("tx_gain", "20", 620, 8, "TX gain (dB) - START LOW; range/loopback only")]
    B.append(constellation_var(760, 8))

    B.append(blk("src", "blocks_vector_source_x", {"type": "byte",
                 "vector": "list(range(256))", "repeat": "True", "tags": "[]", "vlen": "1"}, 40, 220))
    B.append(blk("mod", "digital_constellation_modulator", {"constellation": "qam",
                 "differential": "True", "samples_per_symbol": "sps", "excess_bw": "eb",
                 "verbose": "False", "log": "False", "truncate": "False"}, 240, 210))
    B.append(blk("amp", "blocks_multiply_const_vxx", {"type": "complex", "const": "0.6",
                 "vlen": "1"}, 470, 230))
    B.append(blk("throttle", "blocks_throttle", {"type": "complex",
                 "samples_per_second": "samp_rate", "vlen": "1", "ignoretag": "True"}, 660, 230))

    # Default sink: write baseband to file so the RX flowgraph can replay it (bench loopback).
    B.append(blk("iq_file", "blocks_file_sink", {"type": "complex",
                 "file": '"tx_iq_cf32.bin"', "vlen": "1", "unbuffered": "False",
                 "append": "False"}, 900, 150))
    # View the transmitted spectrum.
    B.append(blk("tx_spectrum", "qtgui_freq_sink_x", {"type": "complex",
                 "name": '"TX spectrum"', "fftsize": "1024", "bw": "samp_rate",
                 "fc": "freq", "nconnections": "1", "grid": "True", "autoscale": "True"}, 900, 300))
    # Live HackRF sink (ENABLE this, disable file sink, when transmitting on the range).
    B.append(blk("hackrf_sink", "soapy_hackrf_sink", {"type": "fc32", "dev_args": '""',
                 "samp_rate": "samp_rate", "bandwidth": "0", "center_freq": "freq",
                 "amp_gain": "0", "vga_gain": "tx_gain"}, 900, 440, state="disabled"))
    # Live AntSDR E200 (Pluto/FMComms2) sink alternative.
    B.append(blk("antsdr_sink", "iio_fmcomms2_sink", {"type": "fc32",
                 "uri": '"ip:192.168.1.10"', "frequency": "int(freq)",
                 "samplerate": "int(samp_rate)", "bandwidth": "int(samp_rate)"},
                 900, 560, state="disabled"))

    C += [
        ("src", "0", "mod", "0"),
        ("mod", "0", "amp", "0"),
        ("amp", "0", "throttle", "0"),
        ("throttle", "0", "iq_file", "0"),
        ("throttle", "0", "tx_spectrum", "0"),
        ("throttle", "0", "hackrf_sink", "0"),
        ("throttle", "0", "antsdr_sink", "0"),
    ]
    write_grc("qam_tx_range", "Basaltwindow - QAM Transmitter (bench loopback / range)", B, C)


# =====================================================================
# Flowgraph C: qam_rx_demod  (receive + demodulate live or from file)
# =====================================================================
def build_rx():
    B, C = [], []
    B += [var("samp_rate", "2000000", 200, 8, "RX sample rate (Hz) - match TX"),
          var("sps", "4", 320, 8),
          var("eb", "0.35", 400, 8),
          var("freq", "915e6", 480, 8, "RX center frequency (Hz) - match TX"),
          var("rx_gain", "30", 620, 8, "RX gain (dB)")]
    B.append(constellation_var(760, 8))
    B.append(alg_var(920, 8))

    # Default source: replay the file the TX flowgraph produced (bench loopback).
    B.append(blk("iq_file_src", "blocks_file_source", {"file": '"tx_iq_cf32.bin"',
                 "type": "complex", "repeat": "True", "vlen": "1", "begin_tag": "pmt.PMT_NIL",
                 "offset": "0", "length": "0"}, 40, 360))
    B.append(blk("throttle", "blocks_throttle", {"type": "complex",
                 "samples_per_second": "samp_rate", "vlen": "1", "ignoretag": "True"}, 240, 380))
    # Live source alternatives (enable ONE, disable the file source):
    B.append(blk("rtlsdr_src", "soapy_rtlsdr_source", {"type": "fc32", "dev_args": '""',
                 "samp_rate": "samp_rate", "center_freq": "freq", "gain": "rx_gain",
                 "agc": "False"}, 40, 480, state="disabled"))
    B.append(blk("hackrf_src", "soapy_hackrf_source", {"type": "fc32", "dev_args": '""',
                 "samp_rate": "samp_rate", "bandwidth": "0", "center_freq": "freq",
                 "amp_gain": "0", "lna_gain": "16", "vga_gain": "16"}, 40, 590, state="disabled"))
    B.append(blk("pluto_src", "soapy_plutosdr_source", {"type": "fc32",
                 "dev_args": '"uri=ip:192.168.1.10"', "samp_rate": "samp_rate",
                 "center_freq": "freq", "gain": "rx_gain"}, 40, 700, state="disabled"))

    # Input spectrum view.
    B.append(blk("rx_spectrum", "qtgui_freq_sink_x", {"type": "complex",
                 "name": '"RX spectrum (find the QAM haystack)"', "fftsize": "1024",
                 "bw": "samp_rate", "fc": "freq", "nconnections": "1", "grid": "True",
                 "autoscale": "True"}, 470, 200))

    rxb, rxc = rx_chain(470, 400, "RX")
    B += rxb
    C.append(("throttle", "0", "agc", "0"))
    C.append(("throttle", "0", "rx_spectrum", "0"))
    # live sources feed the same agc when enabled
    C.append(("rtlsdr_src", "0", "agc", "0"))
    C.append(("hackrf_src", "0", "agc", "0"))
    C.append(("pluto_src", "0", "agc", "0"))
    C += rxc

    B.append(blk("const_after", "qtgui_const_sink_x", {"type": "complex",
                 "name": '"Recovered QAM constellation"', "autoscale": "False",
                 "nconnections": "1", "grid": "True", "ymin": "-2", "ymax": "2",
                 "xmin": "-2", "xmax": "2"}, 1470, 300))
    B.append(blk("decoder", "digital_constellation_decoder_cb", {"constellation": "qam"}, 1470, 440))
    B.append(blk("diff", "digital_diff_decoder_bb", {"modulus": "qam.arity()"}, 1470, 560))
    B.append(blk("unpack", "blocks_repack_bits_bb", {"k": "qam.bits_per_symbol()",
                 "l": "8", "len_tag_key": '""', "align_output": "False", "endianness": "gr.GR_MSB_FIRST"},
                 1470, 680))
    B.append(blk("sink", "blocks_file_sink", {"type": "byte", "file": '"rx_payload.bin"',
                 "vlen": "1", "unbuffered": "False", "append": "False"}, 1470, 800))

    C += [
        ("iq_file_src", "0", "throttle", "0"),
        ("costas", "0", "const_after", "0"),
        ("costas", "0", "decoder", "0"),
        ("decoder", "0", "diff", "0"),
        ("diff", "0", "unpack", "0"),
        ("unpack", "0", "sink", "0"),
    ]
    write_grc("qam_rx_demod", "Basaltwindow - QAM Receiver / Demodulator (file or live SDR)", B, C)


if __name__ == "__main__":
    build_sim()
    build_tx()
    build_rx()
    print("done")
