# SDRangel — QAM demod station (Operation Basaltwindow)

SDRangel is the "polished GUI" half of the lab. GNU Radio teaches students how a
QAM receiver is *built*, block by block. SDRangel lets them **hunt the signal on
the range fast**, watch the **constellation form in real time**, and **capture
I/Q** to replay into their GNU Radio flowgraph. Same DSP ideas, two views.

> Note on scope: SDRangel does not ship a generic "arbitrary-QAM data decoder."
> What it gives you for this lab is the **Channel Analyzer**, whose Constellation
> scope displays the I/Q symbol cloud of any selected channel — so students can
> visually identify QPSK vs 16-QAM, see the effect of gain/timing, and confirm
> lock. The bit-level demod happens in GNU Radio (or on captured I/Q).

## 1. One-time setup

1. Install SDRangel (4.x/7.x line; the REST API and Channel Analyzer have been
   stable across these). Linux: use the AppImage or `f4exb/sdrangel` build.
2. Enable the REST/Web API: **Preferences → API**, tick the server, note the port
   (default **8091**). This is what the config script talks to.
3. Plug in the SDR. SDRangel enumerates:
   - **RTL-SDR** → "RTLSDR" (RX only; ≤ 2.4 Msps stable)
   - **HackRF One** → "HackRF" (RX here; ≤ ~20 Msps, use 8 Msps for the lab)
   - **AntSDR E200** → appears as **"PlutoSDR"** over IIO. Set the URI/IP first
     (default board IP is commonly `192.168.1.10`); export
     `IIO_CONTEXT=ip:192.168.1.10` or select it in the PlutoSDR device dialog.
   - **KrakenSDR** → enumerates as 5× RTL-SDR; for this lab just use **one**
     channel as a plain RTL-SDR. (Coherent/DF use is a Basaltwindow extension.)

## 2. Fast path — configure by script (reproducible)

With SDRangel open and its API on:

```bash
pip install requests

# RTL-SDR demod station, listening at 433.0 MHz
python3 configure_sdrangel_qam.py --device rtlsdr  --freq 433.0e6 --rate 2.4e6

# HackRF at 915 MHz, wider capture
python3 configure_sdrangel_qam.py --device hackrf  --freq 915.0e6 --rate 8.0e6

# AntSDR E200 (speaks Pluto) at 2.45 GHz, and arm an I/Q recording for GNU Radio
python3 configure_sdrangel_qam.py --device plutosdr --freq 2.45e9 --rate 4.0e6 --record
```

The script points device set 0 at your frequency, adds a Channel Analyzer, and
starts the radio. Open the Channel Analyzer's **Constellation** scope and tune
the red channel marker onto the QAM carrier.

### Same thing in raw curl (for the "what is the API actually doing" slide)

```bash
API=http://127.0.0.1:8091/sdrangel

# 1. select device on set 0
curl -X PUT  $API/deviceset/0/device            -H 'Content-Type: application/json' \
     -d '{"hwType":"RTLSDR","direction":0}'

# 2. read settings, edit centerFrequency/devSampleRate, write back
curl -s $API/deviceset/0/device/settings > s.json
#   ... edit rtlSdrSettings.centerFrequency + devSampleRate in s.json ...
curl -X PUT  $API/deviceset/0/device/settings   -H 'Content-Type: application/json' -d @s.json

# 3. add the constellation view
curl -X POST $API/deviceset/0/channel           -H 'Content-Type: application/json' \
     -d '{"channelType":"ChannelAnalyzer","direction":0}'

# 4. run
curl -X POST $API/deviceset/0/device/run
```

## 3. GUI path — build it by hand (good for the first run-through)

1. **Add Rx device** (Devices ▸ + ▸ your SDR). Set **Center frequency** and
   **Sample rate** in the device panel. Start it (▶).
2. Confirm you can see the QAM signal in the main spectrum/waterfall. It looks
   like a flat-topped "haystack" — a filled rectangular band, wider than an FM
   carrier, with no discrete tones. Its width ≈ your symbol rate × (1 + roll-off).
3. **Channels ▸ + ▸ Channel Analyzer.** Drag its channel marker onto the signal.
   Set the analyzer bandwidth to just cover the signal.
4. Open the Channel Analyzer **Scope**, set the display to **Constellation**
   (Real vs Imag / X-Y of the complex baseband). Enable its internal **PLL** and
   set the RRC/lowpass to match. As lock improves you'll watch the cloud collapse
   into 4 dots (QPSK) or a 4×4 grid (16-QAM).
5. **Capture I/Q for GNU Radio:** press the device **Record** button (or add a
   File Record channel). SDRangel writes a `.sdriq` / SigMF pair. Convert/point
   the `qam_rx_demod.grc` **File Source** at the recording to demodulate offline.

## 4. Save it as a preset

Once it looks right: **Presets ▸ Save**. Name it `Basaltwindow-QAM-<band>`.
Export the preset file and drop it next to this README so the whole class loads
the identical starting point. (Presets are SDRangel's own serialized format —
save them *from a configured instance*; they aren't meant to be hand-written,
which is exactly why the REST script above exists as the text-editable version.)

## 5. Troubleshooting

- **Constellation is a spinning ring, not dots:** carrier offset — enable the
  Channel Analyzer PLL, or nudge the device frequency. A slowly rotating cloud =
  small residual CFO; a fast blur = you're off the carrier.
- **Dots smeared radially:** gain/AGC wrong — back off gain until the cloud
  tightens (clipping fattens outer points first).
- **Dots present but fuzzy/rotating in bursts:** timing not recovered — that's
  expected in the Analyzer (it's a viewer, not a full symbol-sync receiver). The
  clean version is what the GNU Radio flowgraph's polyphase clock sync produces.
- **API calls 404/connection refused:** the REST server isn't enabled or wrong
  port — check Preferences → API.
