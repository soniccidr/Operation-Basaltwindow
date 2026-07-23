#!/usr/bin/env python3
"""Minimal MPEG-TS parser for the Basaltwindow DVB video lab.

Reads a .ts byte stream (188-byte packets) -- either the provided reference stream
or the bytes a student recovers by demodulating the DVB I/Q -- finds packet sync,
and reports the program structure (PAT -> PMT -> elementary streams) with CRC
validation. This is the "decode" step that sits on top of QAM demodulation.

Usage:  python3 parse_ts.py dvbs_video_reference.ts
"""
import sys

STREAM_TYPES = {0x02: "MPEG-2 video", 0x1B: "H.264 video", 0x03: "MPEG-1 audio",
                0x04: "MPEG-2 audio", 0x06: "PES private data", 0x0F: "AAC audio",
                0x81: "AC-3 audio"}


def crc32_mpeg(data):
    crc = 0xFFFFFFFF
    for b in data:
        crc ^= b << 24
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if (crc & 0x80000000) else (crc << 1) & 0xFFFFFFFF
    return crc


def find_sync(data, pkt=188):
    """Return the first offset where 0x47 repeats at 188-byte spacing (>=4 in a row)."""
    for off in range(min(len(data), pkt)):
        if all(off + k * pkt < len(data) and data[off + k * pkt] == 0x47 for k in range(4)):
            return off
    return -1


def _printable(buf, minrun=6):
    out, run = [], []
    for b in buf:
        if b in (9, 10, 13) or 32 <= b <= 126:
            run.append(chr(b if b != 13 else 10))
        else:
            if len(run) >= minrun:
                out.append("".join(run))
            run = []
    if len(run) >= minrun:
        out.append("".join(run))
    text = "".join(out)
    # collapse repeats (the payload loops) -> keep first full copy
    marker = "=== OPERATION"
    if text.count(marker) > 1:
        i = text.find(marker, text.find(marker) + 1)
        text = text[:i]
    return text.strip()


def parse_stream(data):
    off = find_sync(data)
    if off < 0:
        return {"synced": False}
    pkt = 188
    pat_pmt_pid = None
    pids_seen, programs, streams = {}, {}, []
    crc_ok = {"pat": None, "pmt": None, "sdt": None}
    service = None
    text_pids, text_buf = set(), bytearray()
    n = 0
    for base in range(off, len(data) - pkt + 1, pkt):
        p = data[base:base + pkt]
        if p[0] != 0x47:
            break
        n += 1
        pusi = (p[1] >> 6) & 1
        pid = ((p[1] & 0x1F) << 8) | p[2]
        pids_seen[pid] = pids_seen.get(pid, 0) + 1
        if pid in text_pids:
            text_buf += p[4:]
        if pusi and pid in (0x0000, 0x0011) or (pusi and pid == pat_pmt_pid):
            ptr = p[4]
            s = p[5 + ptr:]
            tid = s[0]
            sec_len = ((s[1] & 0x0F) << 8) | s[2]
            section = s[:3 + sec_len]
            ok = len(section) >= 4 and crc32_mpeg(section) == 0
            if tid == 0x00:                                  # PAT
                crc_ok["pat"] = ok
                body = section[8:-4]
                for i in range(0, len(body), 4):
                    prog = (body[i] << 8) | body[i + 1]
                    mpid = ((body[i + 2] & 0x1F) << 8) | body[i + 3]
                    if prog != 0:
                        programs[prog] = mpid; pat_pmt_pid = mpid
            elif tid == 0x02:                                # PMT
                crc_ok["pmt"] = ok
                pcr_pid = ((section[8] & 0x1F) << 8) | section[9]
                pil = ((section[10] & 0x0F) << 8) | section[11]
                i = 12 + pil
                while i < len(section) - 4:
                    stype = section[i]
                    epid = ((section[i + 1] & 0x1F) << 8) | section[i + 2]
                    esil = ((section[i + 3] & 0x0F) << 8) | section[i + 4]
                    if (epid, stype) not in streams:
                        streams.append((epid, stype))
                    if stype == 0x06:
                        text_pids.add(epid)
                    i += 5 + esil
                programs.setdefault("_pcr_pid", pcr_pid)
            elif tid == 0x42:                                # SDT (service name)
                crc_ok["sdt"] = ok
                i = 11
                sid = (section[i] << 8) | section[i + 1]
                dll = ((section[i + 3] & 0x0F) << 8) | section[i + 4]
                d = section[i + 5:i + 5 + dll]
                j = 0
                while j < len(d):
                    dtag, dlen = d[j], d[j + 1]
                    if dtag == 0x48:
                        pl = d[j + 3]
                        prov = d[j + 4:j + 4 + pl].decode("latin1", "replace")
                        nl = d[j + 4 + pl]
                        name = d[j + 5 + pl:j + 5 + pl + nl].decode("latin1", "replace")
                        service = {"id": sid, "provider": prov, "name": name}
                    j += 2 + dlen
    return {"synced": True, "sync_offset": off, "packets": n, "programs": programs,
            "streams": streams, "pids": pids_seen, "crc": crc_ok,
            "service": service, "text": _printable(bytes(text_buf))}


def report(r):
    if not r.get("synced"):
        print("No TS sync (0x47 @ 188) found."); return
    print(f"TS sync at byte offset {r['sync_offset']}, {r['packets']} packets parsed.")
    print(f"PAT CRC valid: {r['crc']['pat']}    PMT CRC valid: {r['crc']['pmt']}"
          + (f"    SDT CRC valid: {r['crc']['sdt']}" if r['crc'].get('sdt') is not None else ""))
    if r.get("service"):
        s = r["service"]
        print(f"Service (SDT): \"{s['name']}\"  provider \"{s['provider']}\"  (service_id {s['id']})")
    for prog, mpid in r["programs"].items():
        if prog == "_pcr_pid":
            continue
        print(f"Program {prog}: PMT on PID 0x{mpid:04X}")
    if "_pcr_pid" in r["programs"]:
        print(f"PCR PID: 0x{r['programs']['_pcr_pid']:04X}")
    for epid, stype in r["streams"]:
        print(f"  elementary stream PID 0x{epid:04X}  type 0x{stype:02X} ({STREAM_TYPES.get(stype,'?')})")
    print(f"PIDs seen: " + ", ".join(f"0x{p:04X}({c})" for p, c in sorted(r["pids"].items())))
    if r.get("text"):
        print("\nEmbedded data-stream text:\n" + "-" * 60)
        print(r["text"])
        print("-" * 60)


if __name__ == "__main__":
    data = open(sys.argv[1], "rb").read()
    report(parse_stream(data))
