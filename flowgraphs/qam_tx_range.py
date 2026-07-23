#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Basaltwindow - QAM Transmitter (bench loopback / range)
# Author: Operation Basaltwindow
# Description: Basaltwindow - QAM Transmitter (bench loopback / range)
# GNU Radio version: 3.10.9.2

from PyQt5 import Qt
from gnuradio import qtgui
from gnuradio import blocks
from gnuradio import digital
from gnuradio import gr
from gnuradio.filter import firdes
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import sip



class qam_tx_range(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Basaltwindow - QAM Transmitter (bench loopback / range)", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Basaltwindow - QAM Transmitter (bench loopback / range)")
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

        self.settings = Qt.QSettings("GNU Radio", "qam_tx_range")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)

        ##################################################
        # Variables
        ##################################################
        self.tx_gain = tx_gain = 20
        self.sps = sps = 4
        self.samp_rate = samp_rate = 2000000
        self.qam = qam = digital.constellation_rect([-1-1j, -1+1j, 1+1j, 1-1j], [0, 1, 3, 2],
        4, 2, 2, 1, 1).base()
        self.freq = freq = 915e6
        self.eb = eb = 0.35

        ##################################################
        # Blocks
        ##################################################

        self.tx_spectrum = qtgui.freq_sink_c(
            1024, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            freq, #fc
            samp_rate, #bw
            "TX spectrum", #name
            1,
            None # parent
        )
        self.tx_spectrum.set_update_time(0.10)
        self.tx_spectrum.set_y_axis((-140), 10)
        self.tx_spectrum.set_y_label('Relative Gain', 'dB')
        self.tx_spectrum.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.tx_spectrum.enable_autoscale(True)
        self.tx_spectrum.enable_grid(True)
        self.tx_spectrum.set_fft_average(1.0)
        self.tx_spectrum.enable_axis_labels(True)
        self.tx_spectrum.enable_control_panel(False)
        self.tx_spectrum.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.tx_spectrum.set_line_label(i, "Data {0}".format(i))
            else:
                self.tx_spectrum.set_line_label(i, labels[i])
            self.tx_spectrum.set_line_width(i, widths[i])
            self.tx_spectrum.set_line_color(i, colors[i])
            self.tx_spectrum.set_line_alpha(i, alphas[i])

        self._tx_spectrum_win = sip.wrapinstance(self.tx_spectrum.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._tx_spectrum_win)
        self.throttle = blocks.throttle(gr.sizeof_gr_complex*1, samp_rate,True)
        self.src = blocks.vector_source_b(list(range(256)), True, 1, [])
        self.mod = digital.generic_mod(
            constellation=qam,
            differential=True,
            samples_per_symbol=sps,
            pre_diff_code=True,
            excess_bw=eb,
            verbose=False,
            log=False,
            truncate=False)
        self.iq_file = blocks.file_sink(gr.sizeof_gr_complex*1, "tx_iq_cf32.bin", False)
        self.iq_file.set_unbuffered(False)
        self.amp = blocks.multiply_const_cc(0.6)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.amp, 0), (self.throttle, 0))
        self.connect((self.mod, 0), (self.amp, 0))
        self.connect((self.src, 0), (self.mod, 0))
        self.connect((self.throttle, 0), (self.iq_file, 0))
        self.connect((self.throttle, 0), (self.tx_spectrum, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("GNU Radio", "qam_tx_range")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_tx_gain(self):
        return self.tx_gain

    def set_tx_gain(self, tx_gain):
        self.tx_gain = tx_gain

    def get_sps(self):
        return self.sps

    def set_sps(self, sps):
        self.sps = sps

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.throttle.set_sample_rate(self.samp_rate)
        self.tx_spectrum.set_frequency_range(self.freq, self.samp_rate)

    def get_qam(self):
        return self.qam

    def set_qam(self, qam):
        self.qam = qam

    def get_freq(self):
        return self.freq

    def set_freq(self, freq):
        self.freq = freq
        self.tx_spectrum.set_frequency_range(self.freq, self.samp_rate)

    def get_eb(self):
        return self.eb

    def set_eb(self, eb):
        self.eb = eb




def main(top_block_cls=qam_tx_range, options=None):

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
