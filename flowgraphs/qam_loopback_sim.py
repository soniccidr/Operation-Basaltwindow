#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Basaltwindow - QAM Loopback Simulation (no hardware)
# Author: Operation Basaltwindow
# Description: Basaltwindow - QAM Loopback Simulation (no hardware)
# GNU Radio version: 3.10.9.2

from PyQt5 import Qt
from gnuradio import qtgui
from gnuradio import analog
from gnuradio import blocks
from gnuradio import channels
from gnuradio.filter import firdes
from gnuradio import digital
from gnuradio import gr
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import sip



class qam_loopback_sim(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Basaltwindow - QAM Loopback Simulation (no hardware)", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Basaltwindow - QAM Loopback Simulation (no hardware)")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("GNU Radio", "qam_loopback_sim")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)

        ##################################################
        # Variables
        ##################################################
        self.qam = qam = digital.constellation_rect([-1-1j, -1+1j, 1+1j, 1-1j], [0, 1, 3, 2],
        4, 2, 2, 1, 1).base()
        self.sps = sps = 4
        self.samp_rate = samp_rate = 320000
        self.eq_alg = eq_alg = digital.adaptive_algorithm_cma( qam, 0.0001, 2).base()
        self.eb = eb = 0.35

        ##################################################
        # Blocks
        ##################################################

        self.throttle = blocks.throttle(gr.sizeof_gr_complex*1, samp_rate,True)
        self.src = blocks.vector_source_b(list(range(256)), True, 1, [])
        self.sink = blocks.file_sink(gr.sizeof_char*1, "rx_symbols.bin", False)
        self.sink.set_unbuffered(False)
        self.mod = digital.generic_mod(
            constellation=qam,
            differential=True,
            samples_per_symbol=sps,
            pre_diff_code=True,
            excess_bw=eb,
            verbose=False,
            log=False,
            truncate=False)
        self.fll = digital.fll_band_edge_cc(sps, eb, 45, 0.02)
        self.eq = digital.linear_equalizer(15, 1, eq_alg, True, [], "")
        self.diff = digital.diff_decoder_bb(qam.arity(), digital.DIFF_DIFFERENTIAL)
        self.decoder = digital.constellation_decoder_cb(qam)
        self.costas = digital.costas_loop_cc((6.28/100.0), 4, False)
        self.const_before = qtgui.const_sink_c(
            1024, #size
            "1 - Before sync (noisy, rotating)", #name
            1, #number of inputs
            None # parent
        )
        self.const_before.set_update_time(0.10)
        self.const_before.set_y_axis((-2), 2)
        self.const_before.set_x_axis((-2), 2)
        self.const_before.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_before.enable_autoscale(True)
        self.const_before.enable_grid(True)
        self.const_before.enable_axis_labels(True)


        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_before.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_before.set_line_label(i, labels[i])
            self.const_before.set_line_width(i, widths[i])
            self.const_before.set_line_color(i, colors[i])
            self.const_before.set_line_style(i, styles[i])
            self.const_before.set_line_marker(i, markers[i])
            self.const_before.set_line_alpha(i, alphas[i])

        self._const_before_win = sip.wrapinstance(self.const_before.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._const_before_win)
        self.const_after = qtgui.const_sink_c(
            1024, #size
            "2 - After sync (locked QAM constellation)", #name
            1, #number of inputs
            None # parent
        )
        self.const_after.set_update_time(0.10)
        self.const_after.set_y_axis((-2), 2)
        self.const_after.set_x_axis((-2), 2)
        self.const_after.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_after.enable_autoscale(False)
        self.const_after.enable_grid(True)
        self.const_after.enable_axis_labels(True)


        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_after.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_after.set_line_label(i, labels[i])
            self.const_after.set_line_width(i, widths[i])
            self.const_after.set_line_color(i, colors[i])
            self.const_after.set_line_style(i, styles[i])
            self.const_after.set_line_marker(i, markers[i])
            self.const_after.set_line_alpha(i, alphas[i])

        self._const_after_win = sip.wrapinstance(self.const_after.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._const_after_win)
        self.clock_sync = digital.pfb_clock_sync_ccf(sps, (6.28/100.0), firdes.root_raised_cosine(32, 32, 1.0/float(sps), eb, int(11*sps*32)), 32, 16, 1.5, 1)
        self.chan = channels.channel_model(
            noise_voltage=0.06,
            frequency_offset=0.015,
            epsilon=1.0,
            taps=[1.0 + 0.0j],
            noise_seed=0,
            block_tags=False)
        self.agc = analog.agc2_cc(0.1, 0.005, 1.0, 1.0, 4000)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.agc, 0), (self.fll, 0))
        self.connect((self.chan, 0), (self.agc, 0))
        self.connect((self.chan, 0), (self.const_before, 0))
        self.connect((self.clock_sync, 0), (self.eq, 0))
        self.connect((self.costas, 0), (self.const_after, 0))
        self.connect((self.costas, 0), (self.decoder, 0))
        self.connect((self.decoder, 0), (self.diff, 0))
        self.connect((self.diff, 0), (self.sink, 0))
        self.connect((self.eq, 0), (self.costas, 0))
        self.connect((self.fll, 0), (self.clock_sync, 0))
        self.connect((self.mod, 0), (self.throttle, 0))
        self.connect((self.src, 0), (self.mod, 0))
        self.connect((self.throttle, 0), (self.chan, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("GNU Radio", "qam_loopback_sim")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_qam(self):
        return self.qam

    def set_qam(self, qam):
        self.qam = qam
        self.decoder.set_constellation(self.qam)

    def get_sps(self):
        return self.sps

    def set_sps(self, sps):
        self.sps = sps
        self.clock_sync.update_taps(firdes.root_raised_cosine(32, 32, 1.0/float(self.sps), self.eb, int(11*self.sps*32)))

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.throttle.set_sample_rate(self.samp_rate)

    def get_eq_alg(self):
        return self.eq_alg

    def set_eq_alg(self, eq_alg):
        self.eq_alg = eq_alg

    def get_eb(self):
        return self.eb

    def set_eb(self, eb):
        self.eb = eb
        self.clock_sync.update_taps(firdes.root_raised_cosine(32, 32, 1.0/float(self.sps), self.eb, int(11*self.sps*32)))




def main(top_block_cls=qam_loopback_sim, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
