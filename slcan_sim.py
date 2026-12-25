#!/usr/bin/env python3
"""Fake SLCAN-over-TCP adapter that streams Holley CAN frames to RealDash, so you can test a
dash layout at your desk with no car.

RealDash connection: Adapters (CAN/LIN) > SLCAN > WIFI/LAN, IP 127.0.0.1, port 35000,
then pick the XML you made with make_realdash_xml.py (use the same serial here).

Usage:
  python slcan_sim.py --serial 123456              idle values
  python slcan_sim.py --serial 123456 --state sweep
The scenario is idle | shift | warn | sweep. With --state-file, the scenario is read from that
file on every loop, so you can change it while RealDash is connected.
"""
import argparse, socket, struct, threading, time

BASE = dict(rpm=850, mph=0, gear=0, afr=14.7, mat=95, clt=185, batt=14.1, oil=45,
            fuelp=58, boost=-10.0, e85=72, fan1=0, fan2=0, fp2=0)
IDX = dict(rpm=1, afr=6, mat=30, clt=31, batt=33, oil=34, fuelp=35, boost=126,
           gear=219, mph=220, e85=298, fan1=44, fan2=45, fp2=46)
STATES = ('idle', 'shift', 'warn', 'sweep')


def values(state, t):
    v = dict(BASE)
    if state == "shift":
        v.update(rpm=6850, mph=78, gear=3, afr=11.4, boost=11.5, oil=72, fp2=1, fan1=1)
    elif state == "warn":
        v.update(rpm=3200, mph=45, gear=3, clt=231, boost=15.2, oil=6, batt=11.1,
                 fan1=1, fan2=1, fp2=1)
    elif state == "sweep":
        ph = (t % 8.0) / 8.0
        v.update(rpm=900 + 6200 * ph, mph=20 + 60 * ph, gear=2, boost=-5 + 16 * ph,
                 fp2=1 if ph > 0.4 else 0)
    return v


def frame(idx, val, serial11):
    cid = 0x1E000000 | (idx << 14) | 0x1000 | serial11
    data = struct.pack(">f", float(val)) + b"\x00\x00\x00\x00"
    return ("T%08X8%s\r" % (cid, data.hex().upper())).encode()


def read_state(args):
    if not args.state_file:
        return args.state
    try:
        with open(args.state_file) as f:
            s = f.read().strip()
            return s if s in STATES else args.state
    except OSError:
        return args.state


def serve(conn, args):
    alive = True
    serial11 = args.serial & 0x7FF

    def rx():
        nonlocal alive
        buf = b""
        while alive:
            try:
                d = conn.recv(256)
            except OSError:
                break
            if not d:
                break
            buf += d
            while b"\r" in buf:
                cmd, buf = buf.split(b"\r", 1)
                if cmd[:1] == b"V":
                    conn.sendall(b"V1013\r")
                elif cmd[:1] == b"N":
                    conn.sendall(b"NA123\r")
                else:
                    conn.sendall(b"\r")
        alive = False
    threading.Thread(target=rx, daemon=True).start()
    t0 = time.time()
    last = None
    while alive:
        st = read_state(args)
        if st != last:
            print("state:", st, flush=True)
            last = st
        v = values(st, time.time() - t0)
        try:
            conn.sendall(b"".join(frame(IDX[k], v[k], serial11) for k in IDX))
        except OSError:
            break
        time.sleep(0.03)
    conn.close()
    print("client gone", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--serial', type=int, required=True, help="the ECU serial your XML was made for")
    ap.add_argument('--state', choices=STATES, default='idle')
    ap.add_argument('--state-file', help='read the scenario from this file while running')
    ap.add_argument('--port', type=int, default=35000)
    args = ap.parse_args()
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", args.port))
    s.listen(1)
    print(f"listening 127.0.0.1:{args.port}", flush=True)
    while True:
        c, a = s.accept()
        print("client", a, flush=True)
        threading.Thread(target=serve, args=(c, args), daemon=True).start()


if __name__ == '__main__':
    main()
